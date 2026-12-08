"""Recompute public paired ratios without running a simulator."""
from pathlib import Path
import json,statistics
p=Path(__file__).resolve().parent
samples=json.loads((p/'samples.json').read_text())
summary=json.loads((p/'summary.json').read_text())
assert len(samples)==100
for case in summary:
    rows=[r for r in samples if (r['traffic'],r['q'])==(case['traffic'],case['q'])]
    for metric in ('simulation_seconds','process_seconds'):
        raw={m:[next(r[metric] for r in rows if r['mode']==m and r['tag']==f'r{i}') for i in range(5)] for m in ('baseline','hand','forward','dominance','combined')}
        ratios={m:[a/b for a,b in zip(raw[m],raw['combined'])] for m in ('baseline','hand','forward','dominance')}
        ratios['best_single']=[min(a,b)/c for a,b,c in zip(raw['forward'],raw['dominance'],raw['combined'])]
        assert raw==case['measurements'][metric]['raw']
        assert ratios==case['measurements'][metric]['paired_ratios']
        print(case['traffic'],case['q'],metric,{m:round(statistics.median(v),6) for m,v in ratios.items()})
print('Verified. Process metric retains the documented timeout-polling caveat.')
