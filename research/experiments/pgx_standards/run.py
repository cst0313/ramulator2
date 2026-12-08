from common import *
import argparse,copy,platform,re,statistics,sys

parser=argparse.ArgumentParser()
parser.add_argument('--bundle',type=Path,required=True)
parser.add_argument('--work',type=Path,required=True)
parser.add_argument('--validate-only',action='store_true')
a=parser.parse_args();bundle=a.bundle.resolve();work=a.work.resolve()
if not a.validate_only:
    assert platform.machine().lower() in ('arm64','aarch64'), 'Arm machine required'
    assert os.getenv('SLURM_JOB_ID'), 'Slurm allocation required'
check_inputs(bundle)
build=json.loads((work/'BUILD_COMPLETE.json').read_text())
native=bundle/'native-r1'
assert sha(native/'libramulator.so')==build['baseline_sha256']
for s,libs in build['libraries'].items():
    for m,digest in libs.items(): assert sha(work/s/m/'libramulator.so')==digest
out=work/('validation' if a.validate_only else 'results-'+os.environ['SLURM_JOB_ID'])
out.mkdir(exist_ok=False)
allowed=sorted(os.sched_getaffinity(0));os.sched_setaffinity(0,{allowed[0]})
save(out/'environment.json',dict(platform=platform.platform(),machine=platform.machine(),
    hostname=platform.node(),python=sys.version,allowed_cpus=allowed,pinned_cpu=allowed[0],
    validation_only=a.validate_only,slurm={k:os.getenv(k) for k in
        ('SLURM_JOB_ID','SLURM_JOB_NODELIST','SLURM_JOB_PARTITION','SLURM_CPUS_PER_TASK')},
    build=build,timer='perf_counter around Popen + blocking wait; independent watchdog'))
for args,name in [(['lscpu'],'lscpu'),(['lscpu','-e=CPU,CORE,SOCKET,NODE,MAXMHZ'],'cpu-map'),
                  (['g++','--version'],'compiler')]:
    result=subprocess.run(args,capture_output=True,text=True)
    (out/(name+'.txt')).write_text(result.stdout+result.stderr)
if os.getenv('SLURM_JOB_ID'):
    result=subprocess.run(['scontrol','show','job',os.environ['SLURM_JOB_ID']],capture_output=True,text=True)
    (out/'allocation.txt').write_text(result.stdout+result.stderr)
samples=[];audits=[];commands=[];refs={};summary=[]
def normalized(data):
    stats=copy.deepcopy(data['stats'])
    stats['memory_system']['controller'].pop('controller_plugin',None)
    return stats
def run(standard,mode,traffic,q,tag,audit=False,witness=False):
    dest=out/f'{standard}.{traffic}{q}.{tag}.{mode}.json'
    assert not dest.exists()
    lib=native if mode=='baseline' else work/standard/mode
    env={k:v for k,v in os.environ.items() if not k.startswith('RAMULATOR') and k not in ('ROW_HIT','LD_LIBRARY_PATH','LD_PRELOAD')}
    env.update(RAMULATOR_R1_DRAIN='1',OMP_NUM_THREADS='1',
        LD_LIBRARY_PATH=str(lib)+(':'+os.environ['LD_LIBRARY_PATH'] if os.getenv('LD_LIBRARY_PATH') else ''))
    if mode!='baseline':env['RAMULATOR_REGION']='1'
    if audit:env['RAMULATOR_R1_CALLBACK']=str(dest)+'.callback'
    if witness:env['RAMULATOR_REGION_CHECK']='1'
    args=[sys.executable,str(HERE/'one.py'),str(native),standard,
        str(bundle/'research/experiments/r1_native/inputs'/f'{traffic}.trace'),str(q),str(dest),str(int(audit))]
    commands.append(dict(args=args,env={k:v for k,v in env.items() if k.startswith('RAMULATOR') or k in ('OMP_NUM_THREADS','LD_LIBRARY_PATH')}))
    save(out/'commands.json',commands)
    elapsed=checked_process(args,dest.with_suffix('.log'),env=env,timeout=300)
    data=json.loads(dest.read_text())
    mapped={l.split()[-1] for l in Path(str(dest)+'.maps').read_text().splitlines() if 'libramulator.so' in l}
    assert mapped=={str(lib/'libramulator.so')},mapped
    key=(standard,traffic,q)
    if mode=='baseline' and audit:refs[key]=(dest,normalized(data))
    else:
        ref,stats=refs[key]
        assert normalized(data)==stats,('statistics mismatch',dest)
        if audit:
            for suffix in ('.commands.ch0','.callback'):
                assert Path(str(dest)+suffix).read_bytes()==Path(str(ref)+suffix).read_bytes(),('trace mismatch',dest,suffix)
    log=dest.with_suffix('.log').read_text()
    if witness:assert len(re.findall(r'rowhit_witness q=\d+ kind=\d+ matched=1',log))==54
    record=dict(standard=standard,mode=mode,traffic=traffic,q=q,tag=tag,
                simulation_seconds=data['seconds'],process_seconds=elapsed)
    if mode=='audit':
        assert 'standard_guards matched=1' in log
        matches=re.findall(r'standard_coverage preq=(\d+) forward=(\d+) skipped=(\d+)',log)
        assert len(matches)==1,(dest,matches)
        record['coverage']=dict(zip(('preq','forward','skipped'),map(int,matches[0])))
        assert all(v>0 for v in record['coverage'].values()),record
    (audits if audit else samples).append(record)
    save(out/('semantic.json' if audit else 'samples.json'),audits if audit else samples)
    return record

# Complete every semantic gate across all standards before any performance run.
for standard in STANDARDS:
    for traffic,q in CASES:
        for mode in MODES+['audit']:
            run(standard,mode,traffic,q,'semantic',True,mode=='audit' and q==32)
        print('Semantic pass',standard,traffic,q,flush=True)
if a.validate_only:
    (out/'COMPLETE').write_text('72 native semantic invocations; 162 targeted comparisons. No performance loop.\n')
    print('Local semantic validation complete; no Arm timings.',flush=True)
    raise SystemExit(0)
print('All standard semantic gates passed; starting 300 timed samples.',flush=True)
for standard in STANDARDS:
    for traffic,q in CASES:
        bymode={m:[] for m in MODES}
        for rep in range(5):
            for i in range(5):
                m=MODES[(rep+i)%5]
                bymode[m].append(run(standard,m,traffic,q,f'r{rep}'))
            print(standard,traffic,q,'round',rep+1,flush=True)
        result=dict(standard=standard,traffic=traffic,q=q,metrics={})
        for metric in ('simulation_seconds','process_seconds'):
            raw={m:[r[metric] for r in rows] for m,rows in bymode.items()}
            ratios={m:[x/y for x,y in zip(raw[m],raw['combined'])] for m in MODES[:-1]}
            ratios['best_single']=[min(x,y)/z for x,y,z in zip(raw['forward'],raw['dominance'],raw['combined'])]
            result['metrics'][metric]=dict(raw=raw,paired_ratios=ratios,
                median_ratios={m:statistics.median(v) for m,v in ratios.items()},
                wins={m:sum(x>1 for x in v) for m,v in ratios.items()})
        summary.append(result);save(out/'summary.json',summary)
(out/'COMPLETE').write_text('72 semantic invocations, 162 targeted comparisons and 300 timed samples completed.\n')
print('Complete:',out,flush=True)
