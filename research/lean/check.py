"""Run the pinned Lean checker and audit every exported theorem's axioms."""
import argparse
import hashlib
import json
from pathlib import Path
import re
import subprocess
import sys

p = argparse.ArgumentParser()
p.add_argument('--lean', default='lean')
a = p.parse_args()
root = Path(__file__).resolve().parent
version = subprocess.check_output([a.lean, '--version'], text=True).strip()
if 'version 4.19.0,' not in version:
    sys.exit('Use Lean 4.19.0 for this checkpoint.')
r = subprocess.run([a.lean, 'Rules.lean'], cwd=root, text=True,
                   stdout=subprocess.PIPE, stderr=subprocess.STDOUT)
(root / 'proof.log').write_text(r.stdout)
print(r.stdout, end='')
if r.returncode:
    sys.exit(r.returncode)
names = re.findall(r'^theorem (\w+)', (root / 'Rules.lean').read_text(), re.M)
allowed = {'propext', 'Classical.choice', 'Quot.sound'}
axioms = {}
for name in names:
    line = next((x for x in r.stdout.splitlines()
                 if x.startswith("'Ramulator." + name + "' ")), None)
    if line is None:
        sys.exit('Missing axiom report for ' + name)
    deps = re.search(r'depends on axioms: \[(.*)\]', line)
    values = [] if deps is None else [x.strip() for x in deps[1].split(',') if x.strip()]
    if deps is None and 'does not depend on any axioms' not in line:
        sys.exit('Unrecognized axiom report: ' + line)
    if not set(values) <= allowed:
        sys.exit('Unexpected axiom: ' + line)
    axioms[name] = values
result = dict(lean=version, theorem_count=len(names), axioms=axioms,
              source_sha256=hashlib.sha256((root / 'Rules.lean').read_bytes()).hexdigest(),
              exit_code=r.returncode, scope='Abstract rules; C++ refinement not proved')
(root / 'verification.json').write_text(json.dumps(result, indent=2) + '\n')
print(f'PASS: {len(names)} theorems; only standard Lean axioms.')
