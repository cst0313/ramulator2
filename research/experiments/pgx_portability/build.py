"""Build frozen sources on the allocated node; no network downloads."""
from pathlib import Path
import hashlib, json, os, subprocess, sys

p = Path(__file__).resolve().parent
manifest = json.loads((p / 'manifest.json').read_text())
for name, digest in manifest['files'].items():
    if hashlib.sha256((p / name).read_bytes()).hexdigest() != digest:
        raise SystemExit('Input checksum mismatch: ' + name)
native = p / 'native-r1'
build = p / 'native-r1-build'
build.mkdir(exist_ok=False)
# Ship already-generated source and Python wrappers. Do not regenerate or
# reformat them with a different tool version on the target machine.
cmake = native / 'CMakeLists.txt'
s = cmake.read_text()
for dependency in ['codegen_format', 'codegen']:
    s = s.replace('add_dependencies(ramulator ' + dependency + ')',
                  '# Frozen generated source; codegen intentionally disconnected')
cmake.write_text(s)
commands = []
def run(args, name):
    commands.append(args)
    (p / 'build-commands.json').write_text(json.dumps(commands, indent=2))
    with (p / (name + '.log')).open('w') as log:
        subprocess.run(args, cwd=p, stdout=log, stderr=subprocess.STDOUT, check=True)

args = [os.environ.get('CMAKE', 'cmake'), '-G', 'Unix Makefiles', '-S', str(native),
        '-B', str(build), '-DCMAKE_BUILD_TYPE=Release',
        '-DPython_EXECUTABLE=' + sys.executable, '-DFETCHCONTENT_FULLY_DISCONNECTED=ON']
if os.environ.get('RAMULATOR_PYTHON_INCLUDE_DIR'):
    args.append('-DPython_INCLUDE_DIR=' + os.environ['RAMULATOR_PYTHON_INCLUDE_DIR'])
for dependency in ['yaml-cpp', 'fmt', 'nanobind']:
    args += ['-DFETCHCONTENT_SOURCE_DIR_' + dependency.upper() + '=' + str(p / 'vendor' / dependency)]
run(args, 'configure')
run([args[0], '--build', str(build), '-j', os.environ.get('SLURM_CPUS_PER_TASK', '4')], 'build')
for directory in ['r2_rowhit_regions/timing', 'r2_lookup_forward/timing',
                  'r8_streaming/timing', 'r2_r8_interaction/timing', 'r2_r8_interaction/audit']:
    run([sys.executable, str(p / 'research/experiments' / directory / 'build.py')], directory.replace('/', '-'))
print('Build complete. No performance measurements have run.', flush=True)
