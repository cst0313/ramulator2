from pathlib import Path
import sys,zipfile
from common import HERE
work=Path(sys.argv[1]);job=sys.argv[2]
dest=Path.home()/f'ramulator-standards-results-{job}.zip'
with zipfile.ZipFile(dest,'x',zipfile.ZIP_DEFLATED) as z:
    for name in ('common.py','one.py','run.py','build.py','job.sbatch','collect.py','expected-inputs.json','README.txt'):
        z.write(HERE/name,'harness/'+name)
    log=HERE/f'ramulator-standards-{job}.log'
    if log.exists():z.write(log,log.name)
    if work.exists():
        for p in sorted(work.rglob('*')):
            if p.is_file() and p.suffix not in ('.so','.o','.pyc'):
                z.write(p,'work/'+str(p.relative_to(work)))
print('Results archive:',dest,flush=True)
