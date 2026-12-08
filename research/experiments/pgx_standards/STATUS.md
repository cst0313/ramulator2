> Later 8 December update: user-run Arm job6661 completed and passed the dense gate for DDR5/HBM3/HBM4 on both metrics. See [verified results](../../notes/pgx-standards-result.md). The preparation-only status below is historical. Callback comparisons below mean observation count+64-bit digest equality; command traces are full byte comparisons.

# DDR5 and HBM preparation checkpoint

8 December 2026, Europe/Zurich. Local research branch `research/pgx-ddr5-hbm`,
parent `36bdd953d08661e08aa88df7d5429ca84ac3157c`.

The user authorized this standard-portability check and subsequently requested
GitHub preservation with detailed notes. The original job6660 DDR4 result stays
unchanged. The new comparison is DDR5, HBM3 and HBM4 with their own handlers and
controllers; it is not a configuration-only rerun of the DDR4 helper.

All 15 variant libraries built successfully on the local x86 host. The bounded
semantic run completed 72 native invocations: 60 non-reference command/address/
timestamp/callback comparisons and 162 targeted scheduler checks. All saved
statistics and library mappings pass. Diagnostic counters demonstrate actual
fast-path entry, bank-pointer forwarding and skipped timing calls in all twelve
standard/workload cases. `local-validation-summary.json` contains counts.

Commands actually run:

```sh
python3 build.py --bundle /workspace/scratch/6cc2ef96f604/ramulator-pgx \
  --work /workspace/scratch/6cc2ef96f604/pgx-standards-local
python3 run.py --bundle /workspace/scratch/6cc2ef96f604/ramulator-pgx \
  --work /workspace/scratch/6cc2ef96f604/pgx-standards-local --validate-only
```

No new performance loop ran locally, and no cross-standard Arm job has been
submitted by this agent. The independent watchdog and blocking process wait
passed successful-child, nonzero-exit and timeout/reap checks. This repairs the
50 ms completion-detection granularity found in job6660's outer timer; it does
not retroactively alter job6660 samples.

The 271-input manifest matches the previous bundle. The final build launcher
additionally checks the reused Arm baseline against job6660's recorded hash;
this target-only branch awaits remote execution. Existing sources/build objects
are read-only. Source generation/compilation occurs in a fresh per-job directory.

Decision: **ready for the requested Arm experiment, no cross-standard speedup
claim yet**. Next action is one serial exclusive Slurm job. No broader automatic
research restart, benchmark retuning or discarded negative result. Original
Windows interrupted work and prior parked branches remain unresolved.

Full local validation archive SHA256:
`3b2734553a610800e6b4e0feb082821d39e28d4c070cf8d3861cd19b62a7970f`.
The original research history and private full logs remain in durable checkpoints;
the public GitHub branch carries reproducible current source, timing samples and
curated notes, without account-specific environment logs.
