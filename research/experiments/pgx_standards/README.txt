DDR5 and HBM portability experiment — 8 December 2026, Europe/Zurich

This is a small overlay for the completed Ramulator-PGX-Benchmark bundle used
by job6660. It reads that bundle's sources, generated wrappers, build objects
and input traces; it never rebuilds or edits them. Do not delete/move the old
native-r1-build directory: its recorded compiler commands use absolute paths.
No Python-header reinstall or full simulator rebuild is needed.

Question: does the retained DDR4 RowHit combination remain exact and useful
when instantiated with DDR5/HBM handlers under each standard's own controller?
Prediction: semantic portability need not imply a runtime gain. Accept scoped
simulation-time evidence only if full audits pass, every dense paired sample
wins and the median exceeds 1.03 against BOTH the own-standard original and
the faster single shortcut on read128/mixed512. Record q32/H264 separately;
never promote ambiguity or tune based on the first returned measurements.

Default standards (not an all-standard certification):
DDR5: DDR5_16Gb_x8 / DDR5_4800B / GenericDDR.
HBM3: HBM3_16Gb_8hi / HBM3_6400Mbps / HBM34.
HBM4: HBM4_32Gb_8Hi / HBM4_8000Mbps / HBM34.
HBM34 retains its separate row/column buses, pseudo-channels, edge and pairing
filters. GenericDDR is deliberately not substituted for HBM34. All use the
existing FRFCFSRowHit scheduler, Open row policy, AllBank refresh, RoBaRaCoCh,
one simulated controller/channel, frontend/memory clock ratio1 and full drain.
Synthetic read q128, mixed q512, mixed q32 and H264 prefix q128 retain the
32,768 input requests used in the original package. Each standard gets its own
fresh baseline. Absolute runtimes across standards are not hardware comparisons.

Mechanism
1. Retained invocation-local region: recognize exact native RD/WR handlers and
   Single routing once per scheduler invocation, then use direct native calls.
   Unknown prerequisite or row-hit handlers invalidate recognition before
   original dispatch. This retains old specialization and guards in measured code.
2. Lookup forwarding: reuse the bank pointer from a known prerequisite handler
   for the immediately following row-hit query. Bank state is still read live;
   it is not a bank-readiness cache or a certificate about sibling-bank timing.
3. Streaming dominance: after the original eligibility/filter/row-hit checks,
   an arrival no earlier than an already-ready winner cannot replace it.
   Skip only that request's pure timing read, retaining command publication,
   filter calls, ready priority and stable arrival ties.
This is a standard-specific instantiation of the existing manual mechanism,
not a new automatic compiler transformation or arbitrary-plugin proof.
Do not attribute all baseline gain to the last two shortcuts: prior region
specialization also contributes. No event skipping/manual timing notifications.

Comparators and semantic gates
Five timed modes: original baseline, retained hand region, forwarding alone,
dominance on the hand region, and combination. A separate combined audit build
records publication/filter observations in 54 existing targeted scheduler cases
per standard (ties, queue sizes, command/address effects, mutation/throw/fallback).
All six builds are audited on all four workloads: 72 native invocations, 60
non-reference full command/address/clock and callback comparisons, 162 targeted
comparisons. Normalized stats and loaded-library maps are also compared. These
gates cover the tested configuration, not every DDR5 maintenance feature or all
HBM pairing-table cases. Existing controllers and timing rules are unchanged.
Audit-only counters must demonstrate recognized direct handlers, actual forwarded
bank pointers, and skipped timing calls in each standard/workload. Failure stops
before any performance samples across all standards. Timed builds omit these
coverage counters and publication probes.

Measurement
300 serial native invocations: 3 standards x 4 cases x 5 modes x 5 cyclic rounds.
Each mode occupies each position once per case. Retain every raw sample; no
outlier exclusion, retries or extra benchmark tuning. Semantic runs precede
timings. Process is pinned to the first allowed logical CPU; retain lscpu and
per-CPU max-frequency mapping. Exclusive Slurm allocation and bundle/shared
locks prevent overlapping jobs that use these launchers.
Primary metric: perf_counter around native Simulation.run, including controller,
frontend, refresh, bookkeeping and drain, excluding initialization/finalization.
Secondary metric: perf_counter around Popen + blocking waitpid, including child
startup/finalization and file output. An independent watchdog kills a child
after300 seconds. The old timeout-polling wait is not used for timing. Watchdog
thread setup is included in the outer metric; cleanup/join is after its endpoint.
Never compare this corrected process metric directly with job6660's quantized
process timer as if the measurement method were unchanged.

Run on the cluster, after upload/unzip into a fresh directory:
export RAMULATOR_BUNDLE="$HOME/ramulator-pgx-retry-PEsmOB/ramulator-pgx"
sbatch --export=ALL --partition=main --nodelist=safari-sparky4 job.sbatch

All outputs go under work-JOBID; existing directories are refused. At exit
(including ordinary failures) collect.py creates ~/ramulator-standards-results-JOBID.zip,
with raw results, generated variant source, compilation commands/logs, source
hashes and exact harness. Large .so/.o files are omitted; their hashes are retained.
If Slurm forcibly terminates before the EXIT trap runs, preserve work-JOBID and
run python3 collect.py "$PWD/work-JOBID" JOBID after the job has ended.
No remote result is claimed until the user returns that archive.

Local verification
Local x86 build and semantic results are recorded in the preparation checkpoint.
They are not Arm speedups. The executable build templates are ported by replacing
their DDR4 type with the selected standard, while retaining all original guards
and fallback. Source/input manifest covers271 unchanged inputs from the old
bundle; on Arm its baseline library must also match job6660's recorded hash.
