"""Build isolated standard-specific variants against a completed original bundle."""
from common import *
import argparse
import sys,platform

parser=argparse.ArgumentParser()
parser.add_argument('--bundle', type=Path, required=True)
parser.add_argument('--work', type=Path, required=True)
a=parser.parse_args()
bundle=a.bundle.resolve(); work=a.work.resolve()
inputs=check_inputs(bundle)
native=bundle/'native-r1'; build=bundle/'native-r1-build'
assert (native/'libramulator.so').is_file()
assert (build/'compile_commands.json').is_file()
baseline_hash=sha(native/'libramulator.so')
if platform.machine().lower() in ('arm64','aarch64'):
    record=Path(os.getenv('RAMULATOR_BASELINE_RECORD',str(bundle/'results-6660/environment.json')))
    prior=json.loads(record.read_text())
    assert baseline_hash==prior['binaries']['baseline']['sha256'], 'Job6660 baseline changed'
work.mkdir(parents=True,exist_ok=False)
save(work/'source-inputs.json',inputs)
save(work/'configuration.json',dict(standards=STANDARDS,cases=CASES,modes=MODES,
    bundle=str(bundle),baseline_sha256=sha(native/'libramulator.so')))
templates={
 'hand':'r2_rowhit_regions/timing',
 'forward':'r2_lookup_forward/timing',
 'dominance':'r8_streaming/timing',
 'combined':'r2_r8_interaction/timing',
 'audit':'r2_r8_interaction/audit',
}
for standard in STANDARDS:
    for mode,rel in templates.items():
        source=bundle/'research/experiments'/rel
        dest=work/standard/mode;dest.mkdir(parents=True)
        for name in ('region.h','witness.inc'):
            text=(source/name).read_text().replace('DDR4',standard)
            if mode=='audit' and name=='region.h':
                text=text.replace('struct RowHitRegion {','static unsigned long port_preq=0,port_forward=0;\nstruct RowHitRegion {',1)
                text=text.replace('forwarded=b;', 'forwarded=b;++port_preq;')
                text=text.replace('auto* token=forwarded;', 'auto* token=forwarded;if(token)++port_forward;')
            (dest/name).write_text(text)
        script=(source/'build.py').read_text().replace('DDR4',standard)
        old="p=pathlib.Path(__file__).resolve().parent;root=p.parents[2];native=root.parent/'native-r1';build=root.parent/'native-r1-build'"
        assert script.count(old)==1
        script=script.replace(old,"import sys\np=pathlib.Path(__file__).resolve().parent;native=pathlib.Path(sys.argv[1]);build=pathlib.Path(sys.argv[2])")
        if mode=='audit':
            # Generated source changes apply only to diagnostic audit build.
            anchor="(p/'frfcfs_rowhit.cpp').write_text(s);"
            assert script.count(anchor)==1
            diagnostics='''s=s.replace('if(publication) ++skip_count;', '++skip_count;')
s=s.replace('    if(std::getenv("RAMULATOR_REGION_CHECK"))witness();', '''+repr('''    if(std::getenv("RAMULATOR_REGION_CHECK"))witness();
    skip_count=0;port_preq=0;port_forward=0;
    RowHitRegion probe;probe.capture(m_ctrl->m_device);
    if(!(probe.preq[0] && probe.preq[1] && probe.hit[0] && probe.hit[1])) throw std::runtime_error("standard fast-path guard did not match");
    std::fprintf(stderr,"standard_guards matched=1\\n");''')+''')
s=s.replace('  void init() override {', '''+repr('''  ~FRFCFSRowHitScheduler() override {
    std::fprintf(stderr,"standard_coverage preq=%lu forward=%lu skipped=%u\\n",port_preq,port_forward,skip_count);
  }
  void init() override {''')+''')
'''
            script=script.replace(anchor,diagnostics+anchor)
        compile(script,str(dest/'build.py'),'exec')
        (dest/'build.py').write_text(script)
        print('Building',standard,mode,flush=True)
        checked_process([sys.executable,str(dest/'build.py'),str(native),str(build)],
                        dest/'driver.log',timeout=600)
save(work/'BUILD_COMPLETE.json',dict(baseline_sha256=sha(native/'libramulator.so'),
    libraries={s:{m:sha(work/s/m/'libramulator.so') for m in templates} for s in STANDARDS}))
assert sha(native/'libramulator.so')==baseline_hash, 'Original baseline changed during build'
check_inputs(bundle)
print('All standard variants built; no performance samples run.',flush=True)
