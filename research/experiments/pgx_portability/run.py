"""Fresh paired Arm experiment. Refuses output overwrite and non-Arm hosts."""
from pathlib import Path
import hashlib, json, os, platform, re, statistics, subprocess, sys, time

p = Path(__file__).resolve().parent
validation_only = sys.argv[1:] == ['--validate-only']
if sys.argv[1:] and not validation_only:
    raise SystemExit('Only optional argument: --validate-only (no timings)')
if not validation_only and platform.machine().lower() not in ('aarch64', 'arm64'):
    raise SystemExit('Refusing PGX benchmark on a non-Arm host')
if not validation_only and not os.getenv('SLURM_JOB_ID'):
    raise SystemExit('Run inside a Slurm allocation')
out = p / ('results-local-validation' if validation_only else 'results-' + os.environ['SLURM_JOB_ID'])
out.mkdir(exist_ok=False)
native = p / 'native-r1'
root = p / 'research/experiments'
libs = {'baseline': native, 'hand': root/'r2_rowhit_regions/timing',
        'forward': root/'r2_lookup_forward/timing', 'dominance': root/'r8_streaming/timing',
        'combined': root/'r2_r8_interaction/timing', 'audit': root/'r2_r8_interaction/audit'}
allowed = sorted(os.sched_getaffinity(0))
os.sched_setaffinity(0, {allowed[0]})
def sha(path): return hashlib.sha256(path.read_bytes()).hexdigest()
environment = dict(validation_only=validation_only, platform=platform.platform(), machine=platform.machine(), python=sys.version,
                   hostname=platform.node(), allocated_cpus=allowed, pinned_cpu=allowed[0],
                   slurm={k:os.environ[k] for k in ('SLURM_JOB_ID','SLURM_JOB_NODELIST',
                       'SLURM_JOB_PARTITION','SLURM_CPUS_PER_TASK','SLURM_JOB_CPUS_PER_NODE',
                       'SLURM_NTASKS','SLURM_MEM_PER_NODE','SLURM_SUBMIT_DIR') if k in os.environ},
                   binaries={k:dict(path=str(v/'libramulator.so'), sha256=sha(v/'libramulator.so')) for k,v in libs.items()})
(out/'environment.json').write_text(json.dumps(environment, indent=2))
metadata_commands = [(['lscpu'], 'lscpu')]
if not validation_only:
    metadata_commands.append((['scontrol','show','job',os.environ['SLURM_JOB_ID']], 'allocation'))
for command, name in metadata_commands:
    result = subprocess.run(command, capture_output=True, text=True)
    (out/(name+'.txt')).write_text(result.stdout + result.stderr)

cases = [('read',128), ('mixed',512), ('mixed',32), ('h264',128)]
if validation_only: cases=[('mixed',32)]
modes = ['baseline','hand','forward','dominance','combined']
commands, semantic, samples = [], [], []
references = {}
def normalized(data):
    stats = data['stats']
    stats['memory_system']['controller'].pop('controller_plugin', None)
    return stats

def run(mode, typ, q, tag, audit=False, witness=False):
    dest = out/f'{typ}{q}.{tag}.{mode}.json'
    if dest.exists(): raise RuntimeError('Refusing overwrite: '+str(dest))
    env = {k:v for k,v in os.environ.items() if not k.startswith('RAMULATOR') and k not in ('ROW_HIT','LD_PRELOAD','LD_LIBRARY_PATH')}
    # Keep the site's compiler runtime search path, but put the intended arm first.
    env['LD_LIBRARY_PATH'] = str(libs[mode]) + (':' + os.environ['LD_LIBRARY_PATH'] if os.getenv('LD_LIBRARY_PATH') else '')
    env.update(ROW_HIT='1', RAMULATOR_R1_DRAIN='1', OMP_NUM_THREADS='1')
    if mode != 'baseline': env['RAMULATOR_REGION']='1'
    if audit: env['RAMULATOR_R1_CALLBACK']=str(dest)+'.callback'
    if witness: env['RAMULATOR_REGION_CHECK']='1'
    args = [sys.executable, str(root/'r2_shared_policy_helper/one.py'), str(native),
            str(root/'r1_native/inputs'/f'{typ}.trace'), str(q), str(dest), str(int(audit))]
    commands.append(dict(mode=mode, args=args, env={k:v for k,v in env.items() if k.startswith('RAMULATOR') or k in ('ROW_HIT','LD_LIBRARY_PATH')}))
    (out/'commands.json').write_text(json.dumps(commands, indent=2))
    started=time.perf_counter()
    with dest.with_suffix('.log').open('w') as log:
        subprocess.run(args, env=env, stdout=log, stderr=subprocess.STDOUT, check=True, timeout=300)
    process_seconds=time.perf_counter()-started
    mapped={line.split()[-1] for line in Path(str(dest)+'.maps').read_text().splitlines() if 'libramulator.so' in line}
    if mapped != {str(libs[mode]/'libramulator.so')}: raise RuntimeError(('wrong library',mapped))
    data=json.loads(dest.read_text())
    if mode=='baseline' and audit:
        references[(typ,q)]=(dest, normalized(data))
    else:
        ref, stats=references[(typ,q)]
        if normalized(data)!=stats: raise RuntimeError(('statistics mismatch',dest))
        if audit:
            for suffix in ('.commands.ch0','.callback'):
                if Path(str(dest)+suffix).read_bytes()!=Path(str(ref)+suffix).read_bytes():
                    raise RuntimeError(('semantic mismatch',dest,suffix))
    if witness:
        count=len(re.findall(r'rowhit_witness q=\d+ kind=\d+ matched=1',dest.with_suffix('.log').read_text()))
        if count!=54: raise RuntimeError(('witness count',count))
    record=dict(mode=mode,traffic=typ,q=q,tag=tag,simulation_seconds=data['seconds'],process_seconds=process_seconds)
    if audit:
        semantic.append(record)
        (out/'semantic.json').write_text(json.dumps(semantic,indent=2))
    else:
        samples.append(record)
        (out/'samples.json').write_text(json.dumps(samples,indent=2))
    return record

# Fresh target-machine references, then full audits and existing targeted witnesses.
for typ,q in cases: run('baseline',typ,q,'semantic',True)
for typ,q in cases:
    run('audit',typ,q,'semantic',True,typ=='mixed' and q==32)
    run('combined',typ,q,'semantic',True)
for mode in ('hand','forward','dominance'): run(mode,'mixed',32,'semantic',True)
if validation_only:
    (out/'COMPLETE').write_text('Local packaging validation only: six mixed-q32 semantic invocations, including 54 targeted comparisons. No benchmark samples.\n')
    print('Local validation passed. No Arm result or performance samples.',flush=True)
    raise SystemExit(0)
print('All semantic gates passed; beginning timed samples',flush=True)
# No additional warm-up, retries or outlier deletion. Semantic runs precede
# timings; each arm occupies each execution position once over five rounds.
summary=[]
for typ,q in cases:
    case_samples={mode:[] for mode in modes}
    for rep in range(5):
        for i in range(5):
            mode=modes[(rep+i)%5]
            case_samples[mode].append(run(mode,typ,q,f'r{rep}'))
        print(typ,q,'round',rep+1,flush=True)
    result=dict(traffic=typ,q=q,measurements={})
    for metric in ('simulation_seconds','process_seconds'):
        times={m:[r[metric] for r in records] for m,records in case_samples.items()}
        ratios={m:[a/b for a,b in zip(times[m],times['combined'])] for m in modes[:-1]}
        ratios['best_single']=[min(a,b)/c for a,b,c in zip(times['forward'],times['dominance'],times['combined'])]
        result['measurements'][metric]=dict(raw=times,paired_ratios=ratios,
            median_ratios={k:statistics.median(v) for k,v in ratios.items()},
            wins={k:sum(vv>1 for vv in v) for k,v in ratios.items()})
    summary.append(result)
    (out/'summary.json').write_text(json.dumps(summary,indent=2))
(out/'COMPLETE').write_text('15 semantic invocations and 100 timed invocations completed. Interpret scope and variability before promotion.\n')
print('Complete:',out,flush=True)
