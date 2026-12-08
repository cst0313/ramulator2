"""Materialize a portable bundle from this Git branch; no simulator execution."""
import argparse,hashlib,io,json,shutil,subprocess,tarfile
from pathlib import Path

p=argparse.ArgumentParser()
p.add_argument('--output',type=Path,required=True)
p.add_argument('--vendor-root',type=Path,help='Optional existing pinned vendor directory, for offline restore')
a=p.parse_args()
repo=Path(__file__).resolve().parents[1];out=a.output.resolve()
out.mkdir(parents=True,exist_ok=False)
rev=subprocess.check_output(['git','-C',str(repo),'rev-parse','HEAD'],text=True).strip()
archive=subprocess.check_output(['git','-C',str(repo),'archive','--format=tar',rev])
native=out/'native-r1';native.mkdir()
with tarfile.open(fileobj=io.BytesIO(archive)) as t:
    members=[m for m in t.getmembers() if m.name!='research' and not m.name.startswith('research/')]
    t.extractall(native,members=members,filter='data')
for directory in ['r2_rowhit_regions/timing','r2_lookup_forward/timing','r8_streaming/timing',
                  'r2_r8_interaction/timing','r2_r8_interaction/audit','r2_shared_policy_helper','r1_native/inputs']:
    src=repo/'research/experiments'/directory;dst=out/'research/experiments'/directory
    shutil.copytree(src,dst,ignore=shutil.ignore_patterns('__pycache__','*.pyc'))
for name in ['build.py','run.py','job.sbatch']:
    shutil.copyfile(repo/'research/experiments/pgx_portability'/name,out/name)
dependencies={
 'fmt':('https://github.com/fmtlib/fmt.git','e69e5f977d458f2650bb346dadf2ad30c5320281'),
 'yaml-cpp':('https://github.com/jbeder/yaml-cpp.git','56e3bb550c91fd7005566f19c079cb7a503223cf'),
 'nanobind':('https://github.com/wjakob/nanobind.git','0f9ce749b257fdfe701edb3cf6f7027ba029434a'),
}
for name,(url,commit) in dependencies.items():
    dst=out/'vendor'/name;dst.parent.mkdir(exist_ok=True)
    if a.vendor_root:
        shutil.copytree(a.vendor_root/name,dst,ignore=shutil.ignore_patterns('.git','__pycache__','*.pyc'))
    else:
        subprocess.run(['git','clone','--no-checkout',url,str(dst)],check=True)
        subprocess.run(['git','-C',str(dst),'checkout','--detach',commit],check=True)
        subprocess.run(['git','-C',str(dst),'submodule','update','--init','--recursive'],check=True)
        # VCS metadata is not a runtime input and may contain local paths.
        for marker in sorted(dst.rglob('.git'),key=lambda x:len(x.parts),reverse=True):
            if marker.is_dir():shutil.rmtree(marker)
            else:marker.unlink()
files={str(f.relative_to(out)):hashlib.sha256(f.read_bytes()).hexdigest()
       for f in sorted(out.rglob('*')) if f.is_file()}
(out/'manifest.json').write_text(json.dumps(dict(commits={'public_source':rev},dependencies=dependencies,
    vendor_source='supplied offline directory (content hashes recorded)' if a.vendor_root else 'pinned Git revisions',
    files=files),indent=2)+'\n')
print('Source bundle created:',out)
print('No build or performance run. Build inside an allocation; establish a fresh baseline record.')
