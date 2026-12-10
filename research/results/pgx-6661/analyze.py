#!/usr/bin/env python3
"""Recompute job6661 evidence from the supplied ZIP, without executing it."""
import argparse
import copy
import hashlib
import json
import math
from pathlib import Path, PurePosixPath
import re
import statistics as st
import zipfile

MODES = ['baseline', 'hand', 'forward', 'dominance', 'combined']
STANDARDS = {
    'DDR5': ('DDR5_16Gb_x8', 'DDR5_4800B', 'GenericDDR'),
    'HBM3': ('HBM3_16Gb_8hi', 'HBM3_6400Mbps', 'HBM34'),
    'HBM4': ('HBM4_32Gb_8Hi', 'HBM4_8000Mbps', 'HBM34'),
}
CASES = [('read', 128), ('mixed', 512), ('mixed', 32), ('h264', 128)]
PREFIX = 'work/results-6661/'

def norm(data):
    s = copy.deepcopy(data['stats'])
    s['memory_system']['controller'].pop('controller_plugin', None)
    return s

def main():
    ap = argparse.ArgumentParser(description=__doc__)
    ap.add_argument('archive', type=Path)
    ap.add_argument('--output', type=Path, required=True)
    ap.add_argument('--source-root', type=Path)
    ap.add_argument('--prior-archive', type=Path)
    args = ap.parse_args()
    out = args.output
    out.mkdir(parents=True, exist_ok=True)
    findings = {'archive_sha256': hashlib.sha256(args.archive.read_bytes()).hexdigest()}
    with zipfile.ZipFile(args.archive) as z:
        assert z.testzip() is None
        assert len(z.namelist()) == len(set(z.namelist()))
        read = lambda p: z.read(p)
        js = lambda p: json.loads(read(p))
        samples = js(PREFIX + 'samples.json')
        semantic = js(PREFIX + 'semantic.json')
        commands = js(PREFIX + 'commands.json')
        summary = js(PREFIX + 'summary.json')
        env = js(PREFIX + 'environment.json')
        assert len(samples) == 300 and len(semantic) == 72 and len(commands) == 372
        assert env['machine'] == 'aarch64' and env['slurm']['SLURM_JOB_ID'] == '6661'
        assert env['pinned_cpu'] in env['allowed_cpus']
        assert env['build'] == js('work/BUILD_COMPLETE.json')
        if args.prior_archive:
            with zipfile.ZipFile(args.prior_archive) as prior:
                names = [n for n in prior.namelist() if n.endswith('environment.json')]
                assert len(names) == 1
                old = json.loads(prior.read(names[0]))
                assert old['binaries']['baseline']['sha256'] == env['build']['baseline_sha256']
                findings['baseline_hash_matches_job6660'] = True
        for s in STANDARDS:
            for m in MODES[1:] + ['audit']:
                assert js(f'work/{s}/{m}/build.json')['sha256'] == env['build']['libraries'][s][m]
        # Prove archived launcher source is the exact prepared code, if available.
        harness_hashes = {}
        for n in z.namelist():
            if n.startswith('harness/'):
                harness_hashes[n] = hashlib.sha256(read(n)).hexdigest()
                if args.source_root:
                    p = args.source_root / 'research/experiments/pgx_standards' / PurePosixPath(n).name
                    assert p.read_bytes() == read(n), ('harness differs', n)
        expected_sem = [(s,t,q,'semantic',m) for s in STANDARDS for t,q in CASES for m in MODES+['audit']]
        expected_timed = [(s,t,q,f'r{r}',MODES[(r+i)%5]) for s in STANDARDS for t,q in CASES for r in range(5) for i in range(5)]
        key = lambda d: (d['standard'], d['traffic'], d['q'], d['tag'], d['mode'])
        assert list(map(key, semantic)) == expected_sem
        assert list(map(key, samples)) == expected_timed
        refs, coverage, trace_counts = {}, {}, {}
        witnesses = 0
        for record, command in zip(semantic + samples, commands):
            s,t,q,tag,m = key(record)
            stem = f'{s}.{t}{q}.{tag}.{m}'
            p = PREFIX + stem + '.json'
            data = js(p)
            assert tuple(data[k] for k in ('org','timing','controller')) == STANDARDS[s]
            assert data['standard'] == s
            assert data['seconds'] == record['simulation_seconds']
            assert math.isfinite(record['process_seconds']) and record['process_seconds'] > data['seconds'] > 0
            cmd = command['args']; ce = command['env']
            assert cmd[3] == s and PurePosixPath(cmd[4]).name == t+'.trace' and cmd[5] == str(q)
            assert PurePosixPath(cmd[6]).name == stem+'.json' and cmd[7] == str(int(tag=='semantic'))
            assert ce['RAMULATOR_R1_DRAIN'] == '1' and ce['OMP_NUM_THREADS'] == '1'
            assert ('RAMULATOR_REGION' in ce) == (m != 'baseline')
            assert ('RAMULATOR_R1_CALLBACK' in ce) == (tag == 'semantic')
            expected_lib = str(PurePosixPath(cmd[2]) if m=='baseline' else PurePosixPath(cmd[6]).parent.parent/s/m)
            assert ce['LD_LIBRARY_PATH'].split(':')[0] == expected_lib
            mapped = {line.split()[-1] for line in read(p+'.maps').decode().splitlines() if 'libramulator.so' in line}
            assert mapped == {expected_lib+'/libramulator.so'}
            log = read(PREFIX+stem+'.log').decode()
            assert 'Loaded 32768 lines.' in log
            ck = (s,t,q)
            if tag == 'semantic' and m == 'baseline':
                refs[ck] = (p, norm(data))
            else:
                assert norm(data) == refs[ck][1], ('stats', key(record))
            if tag == 'semantic':
                trace = read(p+'.commands.ch0')
                callback = read(p+'.callback')
                assert trace.startswith(b'clock,command,') and len(trace.splitlines()) > 1
                obs = list(map(int, callback.split()))
                assert len(obs)==2 and obs[0] == 65536 and 0 <= obs[1] < 2**64
                # Callback files contain count+digest, not full event streams.
                if m != 'baseline':
                    assert trace == read(refs[ck][0]+'.commands.ch0')
                    assert callback == read(refs[ck][0]+'.callback')
                else:
                    trace_counts[f'{s}.{t}{q}'] = len(trace.splitlines()) - 1
                if m == 'audit':
                    assert 'standard_guards matched=1' in log
                    matches = re.findall(r'standard_coverage preq=(\d+) forward=(\d+) skipped=(\d+)', log)
                    assert len(matches)==1
                    counts = dict(zip(('preq','forward','skipped'),map(int,matches[0])))
                    assert counts == record['coverage'] and min(counts.values()) > 0
                    coverage[f'{s}.{t}{q}'] = counts
                    w = re.findall(r'rowhit_witness q=(\d+) kind=(\d+) matched=1',log)
                    assert w == ([(str(n),str(k)) for n in (32,128,512) for k in range(18)] if q==32 else [])
                    witnesses += len(w)
        assert witnesses == 162
        bykey = {key(r):r for r in samples}
        recomputed = []
        for s in STANDARDS:
            for t,q in CASES:
                result = {'standard':s,'traffic':t,'q':q,'metrics':{}}
                for metric in ('simulation_seconds','process_seconds'):
                    raw = {m:[bykey[(s,t,q,f'r{i}',m)][metric] for i in range(5)] for m in MODES}
                    ratios = {m:[raw[m][i]/raw['combined'][i] for i in range(5)] for m in MODES[:-1]}
                    ratios['best_single'] = [min(raw['forward'][i],raw['dominance'][i])/raw['combined'][i] for i in range(5)]
                    result['metrics'][metric] = dict(raw=raw,paired_ratios=ratios,
                        median_ratios={m:st.median(v) for m,v in ratios.items()},
                        wins={m:sum(v>1 for v in vals) for m,vals in ratios.items()})
                recomputed.append(result)
        assert recomputed == summary, 'Original summary differs from independently recomputed raw samples'
        gates = {}
        for s in STANDARDS:
            gates[s] = {metric: all(c['metrics'][metric]['wins'][ref]==5 and
                            c['metrics'][metric]['median_ratios'][ref]>1.03
                            for c in recomputed if c['standard']==s and (c['traffic'],c['q']) in CASES[:2]
                            for ref in ('baseline','best_single'))
                        for metric in ('simulation_seconds','process_seconds')}
        overhead = [r['process_seconds']-r['simulation_seconds'] for r in samples]
        findings.update(semantic_invocations=72, full_command_trace_comparisons=60,
            callback_count_and_digest_comparisons=60, targeted_vector_comparisons=witnesses,
            stats_and_library_mapping_records=372, timed_samples=300,
            paired_order_verified=True, exact_summary_recomputed=True,
            dense_gates=gates, coverage=coverage, baseline_command_counts=trace_counts,
            baseline_binary_sha256=env['build']['baseline_sha256'], harness_sha256=harness_hashes,
            machine=env['machine'],pinned_cpu=env['pinned_cpu'],
            process_minus_simulation_seconds={'min':min(overhead),'median':st.median(overhead),'max':max(overhead)},
            all_forward_beats_dominance=all(bykey[(s,t,q,f'r{i}','forward')][metric] < bykey[(s,t,q,f'r{i}','dominance')][metric]
                for s in STANDARDS for t,q in CASES for i in range(5) for metric in ('simulation_seconds','process_seconds')),
            limitations=['One host/allocation, five paired rounds, finite traces/presets.',
                'Callback equality is a count+64-bit-digest check, not full callback-stream proof.',
                'Shared libraries were omitted by collector; hash records checked, binary bytes cannot be rehashed here.',
                'HBM3/HBM4 share HBM34 controller; this does not certify every maintenance/pairing configuration.',
                'Simulation.run excludes initialization/finalization; process metric includes them and watchdog setup.'])
        for name in ('samples.json','summary.json','semantic.json','COMPLETE'):
            (out/name).write_bytes(read(PREFIX+name))
        (out/'findings.json').write_text(json.dumps(findings,indent=2)+'\n')
    print(json.dumps({k:v for k,v in findings.items() if k not in ('coverage','harness_sha256','baseline_command_counts')},indent=2))

if __name__ == '__main__':
    main()
