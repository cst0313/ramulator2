import argparse
import hashlib
import json
from pathlib import Path
import re


parser = argparse.ArgumentParser()
parser.add_argument('archive_root', type=Path)
parser.add_argument('output', type=Path)
args = parser.parse_args()
raw = args.archive_root / 'repo-v2/evidence-6663'
args.output.mkdir(parents=True, exist_ok=False)
commands = json.loads((raw / 'commands.json').read_text())
arguments = [argument for command in commands for argument in command['argv']]
source_suffix = '/src/ramulator/dram/node.cpp'
workspace = next(argument[:-len(source_suffix)] for argument in arguments if argument.endswith(source_suffix))
vendor_suffix = '/fmt/include'
vendor = next(argument[2:-len(vendor_suffix)] for argument in arguments
              if argument.startswith('-I') and argument.endswith(vendor_suffix))
selected = [*raw.glob('*.slice.txt'), *raw.glob('*.original.txt'),
            *raw.glob('*.unsafe-omit.txt')]
selected += [raw / name for name in ['compiler.txt', 'parent.txt', 'sources.json',
                                    'commands.json', 'observations.json', 'decision.json',
                                    'node-symbols.txt', 'COMPLETE']]
manifest = {}
for source in selected:
    content = source.read_text()
    content = content.replace(workspace, '${WORKSPACE}')
    content = content.replace(vendor, '${VENDOR}')
    (args.output / source.name).write_text(content)
    manifest[source.name] = hashlib.sha256(source.read_bytes()).hexdigest()
effect_log = (raw / 'node.cpp.086i.pure-const').read_text()
start = effect_log.index(' local analysis of bool Ramulator::DRAMNode::check_timing(')
end = effect_log.find('\n local analysis of ', start + 1)
if end < 0:
    raise RuntimeError('Missing next local analysis boundary')
inference = '\n'.join(line for line in effect_log.splitlines()
                      if 'looping pure:' in line and 'DRAMNode::check_timing' in line)
assert inference
(args.output / 'node-effect-analysis.txt').write_text(effect_log[start:end] + '\n' + inference + '\n')
elf = (raw / 'elf-symbols.txt').read_text()
(args.output / 'query-elf-symbols.txt').write_text('\n'.join(
    line for line in elf.splitlines() if 'check_timing' in line) + '\n')
disassembly = (raw / 'query-disassembly.txt').read_text()
functions = re.split(r'(?=^[0-9a-f]+ <)', disassembly, flags=re.M)
(args.output / 'query-disassembly.txt').write_text('\n'.join(
    block for block in functions if '::check_timing(' in block.splitlines()[0]))
failure = (args.archive_root / 'repo/query-obligation-6662.log').read_text()
failure = re.sub(r'"[^"\n]+/research/experiments/query_obligation/run.py"',
                 '"${ATTEMPT1}/research/experiments/query_obligation/run.py"', failure)
(args.output / 'attempt-6662.log').write_text(failure)
old_symbols = (args.archive_root / 'repo/evidence-6662/node-symbols.txt').read_text()
(args.output / 'attempt-6662-symbols.txt').write_text('\n'.join(
    line for line in old_symbols.splitlines() if 'check_timing' in line) + '\n')
(args.output / 'raw-file-hashes.json').write_text(json.dumps(manifest, indent=2))
for path in args.output.iterdir():
    assert '/home/' not in path.read_text(), path
print(f'Collected {len(list(args.output.iterdir()))} public evidence files')
