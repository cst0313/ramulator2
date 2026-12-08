# The gains carry over to DDR5 and HBM

8 December 2026, Europe/Zurich. Verified user-run Slurm job6661 on safari-sparky4.

The retained RowHit combination now has native Arm evidence beyond DDR4. In
this batch it beats the original scan and both individual shortcuts in all
five paired rounds of every tested case, on both Simulation.run elapsed time
and whole-process elapsed time. All three standards pass the predeclared dense
acceptance rule. This is evidence for a transferable implementation pattern;
it does not establish an automatic transformation across arbitrary policies.

## What was measured

DDR5 used DDR5_16Gb_x8 / DDR5_4800B with GenericDDR. HBM3 used HBM3_16Gb_8hi /
HBM3_6400Mbps; HBM4 used HBM4_32Gb_8Hi / HBM4_8000Mbps. Both HBM standards used
the original HBM34 controller, preserving its row/column buses, clock-edge and
pairing filters. The comparison uses FRFCFSRowHit, Open row policy, AllBank
refresh, one simulated controller/channel, full drain and clock ratio1.
The read q128, mixed q512, mixed q32 and H264 q128 traces each contain32768
memory accesses. H264 is a saturated memory-trace prefix without non-memory
instruction gaps; it is not a full application performance measurement.

The five timed arms were original, guarded hand region, bank-pointer forwarding,
streaming dominance, and their combination. Five cyclic rounds put every arm
in every ordering position once per workload. There are300 timed invocations,
preceded by72 separate semantic invocations. No raw sample was discarded,
rerun or adjusted. Analysis here executed no new simulations.

The host ran aarch64 Linux, GCC13.3/C++20 Release and Python3.12.3. Slurm records
an exclusive allocation, pinned CPU1. The archived mapping reports its maximum
frequency as2808MHz; this is not a measured operating frequency or a basis for
attributing a gain to a particular core/cache. No Arm-versus-x86 claim is made.
The baseline library hash matches job6660. Archived harness files match the
prepared source at79a7b90. Binary files are omitted by the collector, so their
recorded hashes and library mappings are verified here, not independently
rehashing the absent executables.

## Native simulation time

Seconds are per-arm medians. Speedups are medians of same-round ratios, which
need not equal ratios of the medians. Faster single is chosen separately in
each round as min(forwarding, dominance), a conservative comparator.

| Standard | Workload | Original seconds | Combined seconds | Original / combined | Faster single / combined |
| --- | --- | ---: | ---: | ---: | ---: |
| DDR5 | read q128 | 1.282305 | 1.043785 | 1.2255× | 1.0396× |
| DDR5 | mixed q512 | 4.091593 | 3.356589 | 1.2184× | 1.0571× |
| DDR5 | mixed q32 | 0.442520 | 0.376106 | 1.1738× | 1.0311× |
| DDR5 | h264 q128 | 1.085942 | 0.892508 | 1.2167× | 1.0274× |
| HBM3 | read q128 | 1.294056 | 0.980085 | 1.3200× | 1.0714× |
| HBM3 | mixed q512 | 3.765014 | 2.889561 | 1.3028× | 1.0750× |
| HBM3 | mixed q32 | 0.403968 | 0.333919 | 1.2107× | 1.0540× |
| HBM3 | h264 q128 | 0.568067 | 0.451562 | 1.2583× | 1.0440× |
| HBM4 | read q128 | 1.653351 | 1.266305 | 1.3065× | 1.0569× |
| HBM4 | mixed q512 | 4.803807 | 3.722295 | 1.2913× | 1.0616× |
| HBM4 | mixed q32 | 0.494527 | 0.408107 | 1.2109× | 1.0433× |
| HBM4 | h264 q128 | 0.676631 | 0.537028 | 1.2600× | 1.0347× |

Simulation.run includes controller/frontend execution, refresh, scheduling
bookkeeping and drain. Initialization and finalization are outside this metric.
The dense cases show1.218–1.320× speedup over original and1.040–1.075× over the
faster single. Every dense comparison has5/5 wins and median>1.03, satisfying
the rule fixed before this run. q32 improves too. DDR5 H264's added benefit over
the faster single is only1.0274×; preserve that smaller result rather than
claiming every case clears3%. The >3% acceptance threshold was for the two
dense cases, not for every regression/trace case.

## Whole-process elapsed time

The repaired timer uses blocking child.wait() with an independent watchdog.
It measures Popen through process completion, including startup, finalization,
result-file output and watchdog setup. Unlike job6660, it does not poll a
POSIX timeout wait. Do not retroactively rescale the older process samples.

| Standard | Workload | Original seconds | Combined seconds | Original / combined | Faster single / combined |
| --- | --- | ---: | ---: | ---: | ---: |
| DDR5 | read q128 | 1.336458 | 1.097472 | 1.2149× | 1.0379× |
| DDR5 | mixed q512 | 4.146379 | 3.411258 | 1.2150× | 1.0562× |
| DDR5 | mixed q32 | 0.496902 | 0.429920 | 1.1524× | 1.0265× |
| DDR5 | h264 q128 | 1.139982 | 0.946696 | 1.2042× | 1.0263× |
| HBM3 | read q128 | 1.348092 | 1.034063 | 1.3037× | 1.0680× |
| HBM3 | mixed q512 | 3.819662 | 2.944091 | 1.2972× | 1.0735× |
| HBM3 | mixed q32 | 0.458271 | 0.388409 | 1.1824× | 1.0454× |
| HBM3 | h264 q128 | 0.622608 | 0.505479 | 1.2312× | 1.0389× |
| HBM4 | read q128 | 1.707736 | 1.320577 | 1.2941× | 1.0548× |
| HBM4 | mixed q512 | 4.858541 | 3.776855 | 1.2871× | 1.0607× |
| HBM4 | mixed q32 | 0.549143 | 0.462534 | 1.1871× | 1.0380× |
| HBM4 | h264 q128 | 0.730994 | 0.590998 | 1.2372× | 1.0316× |

The dense process speedups are1.215–1.304× versus original and1.038–1.074×
versus the faster single. Process time exceeds Simulation.run time by
53.52–55.11ms (median54.25ms), incorporating all work outside that interval.
The measured process benefit therefore survives startup/finalization overhead.
There is no observed q32 regression:5/5 wins against every comparator for each
standard. This does not resolve the old DDR4 q32 process ranking, whose timer
was different and remains coarse.

Forwarding is the stronger individual shortcut by median in all12 cases. One
DDR5 read q128 forwarding sample is1.399606s compared with its1.085471s median;
dominance wins that particular pair. The sample is retained, and the conservative
per-round faster-single comparison still favors the combination. No cause for
that excursion is inferred from the available logs. Five pairs on one allocation
are useful bounded evidence, not a broad confidence interval across machines.

## What supports the semantic claim

Independent archive reanalysis verified:

- 60 non-reference full command traces match their standard/workload reference
  byte for byte, including command, timestamp and decoded address fields.
- 60 callback observation files match their reference count and64-bit digest;
  each records65536 observations (accepted requests plus completions).
- 162 targeted comparisons match full observation vectors and exception strings
  across arrival ties, command/filter publication, mutation and fallback cases.
- All372 invocations match normalized reference statistics and the intended
  loaded library path; all300 timings agree with their per-invocation JSON.
- Audit counters show real recognized direct handlers, pointer forwarding and
  skipped timing reads in all12 cases; this is not just baseline fallback.
- Recomputed paired ratios and win counts exactly match the supplied summary;
  execution order matches the prescribed cyclic rotation.

**Correction to earlier wording:** callback files are count+digest records,
not full callback streams. Earlier references to full callback byte/stream
comparison overstated the retained evidence. Command traces are fully retained;
callback equality is a compact check with possible hash collisions. The digest
covers observation kind, frontend tick, address, type, arrival and departure.
This correction also applies to the same frontend instrumentation in job6660
and the local preparation audits. It changes the description of validation,
not the measured performance samples. The finite tests do not prove equivalence
for every plugin, DDR5 maintenance feature or HBM pairing-table combination.

## What this tells us about the mechanism

The useful work removed is inside ordinary busy-cycle scheduling: repeated
handler recognition and indirect dispatch, a duplicate bank lookup, and pure
timing reads for contenders that cannot beat a ready winner. The implementation
still advances normal ticks, reads relevant live state, publishes request
commands and invokes existing filters/plugins in their original order.
It does not add a readiness buffer or a manual timing-notification protocol.

This batch weakens the concern that the observed benefit was only a DDR4
artifact. The benefit survives DDR5 handlers and HBM's actual controller in
these configurations. HBM3 and HBM4 share a controller, and each helper was
instantiated for a known standard. Automatic effect/binding certification and
automatic policy factoring are still unsolved. Prior R0 cache losses, R1 index
cost questions and other parked results remain unchanged.

Decision: **promote scoped DDR5/HBM3/HBM4 Arm evidence for the retained
combination**. No further unchanged benchmark run is needed. The next research
question is whether useful guarded reuse can be generated from real handler
and policy semantics, with justified fallback for unknown effects. That requires
a new discriminating implementation, not more tuning of these measurements.

## Reproduce and preserve

Source parent:79a7b90eebd69fb789a60f8f5807aa35dae4b305, based on simulator
baseline c6c7a5de0cef35935d6fad7369e6271406798865. The user pushed the research
branch successfully; its published harness was read back from GitHub. The
integration write blocker from the previous preparation does not imply that
the user's branch is unpublished anymore. This result-note commit is separate
and must also be pushed before claiming the new notes are on GitHub.

Original cluster submission, issued by the user:

```bash
cd "$HOME/ramulator-standards-20261208/research/experiments/pgx_standards"
RAMULATOR_BUNDLE="$HOME/ramulator-pgx-retry-PEsmOB/ramulator-pgx"   sbatch --export=ALL --partition=main --nodelist=safari-sparky4 job.sbatch
```

Read-only analysis, using the original result archives:

```bash
python3 research/results/pgx-6661/analyze.py /path/to/ramulator-standards-results-6661.zip   --output research/results/pgx-6661 --source-root .   --prior-archive /path/to/ramulator-results-6660.zip
```

The result directory preserves the supplied samples/summary/semantic JSON
unchanged, plus executable analysis and independently computed findings. Full
private command/environment logs remain in the uploaded raw archive.

Archive SHA256:
`eff08fdbb8251624051ce8f5f8dff58a0b02ea35e9ad11fdb8539910b9a65c74`.
Baseline binary SHA256:
`2afce63dd189b215b5dc1cb53909a0a8e8dd7e5559c16f65ad319f21cbcd5ae1`.
