import argparse
import hashlib
import json
import os
from pathlib import Path
import re
import subprocess


parser = argparse.ArgumentParser()
parser.add_argument('--output', type=Path, required=True)
parser.add_argument('--fmt-include', type=Path, required=True)
args = parser.parse_args()
if not os.environ.get('SLURM_JOB_ID'):
    raise SystemExit('Run compiler and native controls inside a Slurm allocation')
root = Path(__file__).resolve().parents[3]
here = Path(__file__).resolve().parent
output = args.output.resolve()
output.mkdir(parents=True, exist_ok=False)
commands = []


def run(argv, name, env=None):
    commands.append({'argv': list(map(str, argv)), 'environment_delta': env or {}})
    (output / 'commands.json').write_text(json.dumps(commands, indent=2))
    result = subprocess.run(list(map(str, argv)), cwd=output, text=True,
                            stdout=subprocess.PIPE, stderr=subprocess.STDOUT,
                            env={**os.environ, **(env or {})})
    (output / name).write_text(result.stdout)
    if result.returncode:
        raise RuntimeError(f'{name}: exit {result.returncode}: {result.stdout[-3000:]}')
    return result.stdout


run(['g++', '--version'], 'compiler.txt')
run(['git', '-C', root, 'rev-parse', 'HEAD'], 'parent.txt')
flags = ['g++', '-std=c++20', '-O2', '-fPIC', '-fsemantic-interposition',
         '-I' + str(root / 'src'), '-I' + str(args.fmt_include)]
sources = [
    'src/ramulator/dram/node.cpp',
    'src/ramulator/dram/device.cpp',
    'src/ramulator/controller/controller_base.cpp',
    'src/ramulator/controller/scheduler/impl/frfcfs.cpp',
    'src/ramulator/controller/scheduler/impl/frfcfs_rowhit.cpp',
]
manifest = {}
for source in sources:
    path = root / source
    manifest[source] = hashlib.sha256(path.read_bytes()).hexdigest()
    run([*flags, '-fdump-tree-optimized', '-fdump-ipa-pure-const',
         '-fdump-ipa-cgraph', '-c', path, '-o', path.stem + '.o'], path.stem + '.build.log')
(output / 'sources.json').write_text(json.dumps(manifest, indent=2))
symbols = run(['nm', '-g', '--defined-only', 'node.o'], 'node-symbols.txt')
symbol_matches = re.findall(r'\b(_ZN9Ramulator8DRAMNode12check_timing\S+)', symbols)
if len(symbol_matches) != 1:
    raise RuntimeError('Expected one compiler-emitted node query symbol')
symbol = symbol_matches[0]
bridge = output / 'bridge.cpp'
bridge.write_text(f'extern "C" void query_symbol() asm("{symbol}");\n'
                  'extern "C" void* public_query_address() { return reinterpret_cast<void*>(&query_symbol); }\n'
                  f'extern "C" const char* public_query_name() {{ return "{symbol}"; }}\n')
run([*flags, '-shared', '-Wl,--no-undefined', 'node.o', 'device.o', bridge,
     '-o', 'libquery.so'], 'query-link.log')
run([*flags, '-shared', here / 'interpose.cpp', '-ldl', '-o', 'libinterpose.so'], 'interpose-link.log')
run([*flags, here / 'probe.cpp', '-L.', '-lquery', '-ldl', '-rdynamic',
     '-Wl,-rpath,$ORIGIN', '-o', 'probe'], 'probe-link.log')
run(['readelf', '-Ws', 'libquery.so'], 'elf-symbols.txt')
run(['objdump', '-drC', 'libquery.so'], 'query-disassembly.txt')
slices = {}
for path in sorted(output.glob('*.optimized')):
    blocks = re.split(r'(?=^;; Function )', path.read_text(), flags=re.M)
    selected = [block for block in blocks if block.startswith(';; Function ') and
                ('::check_timing (' in block.splitlines()[0] or
                 '::get_best_request (' in block.splitlines()[0])]
    slices[path.name] = '\n'.join(selected)
    (output / (path.name + '.slice.txt')).write_text(slices[path.name])
if sum('::check_timing (' in text for text in slices.values()) < 3:
    raise RuntimeError('Missing compiler-resolved wrapper/device/node slices')
observations = {}
for mode in ['stock', 'counter', 'exception', 'arrival', 'opaque', 'interposition']:
    env = {} if mode == 'stock' else {'LD_PRELOAD': str(output / 'libinterpose.so'), 'QUERY_EFFECT': mode}
    original = run([output / 'probe'], mode + '.original.txt', env)
    omitted = run([output / 'probe', 'unsafe-omit'], mode + '.unsafe-omit.txt', env)
    assert 'public_identity_equal 1' in original
    assert (original == omitted) == (mode == 'stock'), mode
    observations[mode] = {'original': original, 'unsafe_omit': omitted,
                          'same_full_observation': original == omitted,
                          'production_decision': 'REFUSE',
                          'reason': 'No nonpreemptible transitive binding and termination certificate'}
(output / 'observations.json').write_text(json.dumps(observations, indent=2))
(output / 'decision.json').write_text(json.dumps({
    'status': 'REFUSE', 'generated_candidate': False,
    'stock_positive_semantic_control': True, 'stock_positive_certificate': False,
    'binding': 'Public query definitions require transitive runtime binding evidence',
    'remaining': ['runtime binding of the complete chain', 'valid live memory and indices',
                  'well-founded recursive topology', 'scheduler-to-Lean translation'],
    'performance_gate': 'NOT ENTERED',
}, indent=2))
(output / 'COMPLETE').write_text('Actual-source compiler slices and six native controls completed; no certified omission.\n')
print('REFUSE: six controls completed; no performance candidate')
