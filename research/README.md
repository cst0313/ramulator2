# Exact acceleration research for Ramulator

The [semester report draft](semester/article.md) brings the simulation
walkthrough, paired Arm results, compiler refusal, and new effect-slicing
boundary into one record. See the [claim-to-evidence table](semester/claims.md),
[portrait explainer](semester/poster.md), [verification record](semester/verification.md),
and [Zurich-time run log](semester/run.tsv).
The notes below preserve the original preparation and portability checkpoints.

This branch preserves the current experimental source and evidence for Jeffrey
Chang's semester project. It starts from upstream-compatible baseline
`c6c7a5de0cef35935d6fad7369e6271406798865`; it does not replace the repository's
main branch. The original research checkout has its own longer history. Its
retained native snapshot is `a287ed8c58654c5eb29459be2eb0c2de58af4a74` and the
cross-standard preparation is `bdffc60` on parent `36bdd953`, followed by
`a7b129b` for an explicit baseline-record override.

The goal is exact acceleration when requests are pending nearly every cycle,
while preserving controller order and the existing extension lifecycle. Idle
cycle skipping alone does not address that workload; manually maintained timing
notifications make extensions fragile. These experiments instead remove work
inside a normal scheduling invocation.

## Latest: published results, Lean rules and research plan

GitHub write access was restored on 8 December 2026. See the
[publication record](notes/github-publication.md) for remote/local commit mapping
and the correction to older blocked-upload instructions. Start the next cycle
with the [publication strategy](notes/publication-strategy.md),
[simulator walkthrough](notes/lean-and-roadmap.md) and
[bounded research handoff](notes/codex-next-cycle.md). The handoff's initial
publish-existing-results step is now complete; do not push the old local hashes
over the published branches.

## Verified DDR5 and HBM Arm result

Job6661 passed all semantic gates and completed300 timings. The combination wins
all five pairs in every tested case on both native simulation and corrected
whole-process time. All three standards pass the fixed dense gate; see the
[verified cross-standard result](notes/pgx-standards-result.md) for full tables,
validation limits and the callback count+digest wording correction. The earlier
preparation-only paragraphs below are superseded by this result.

## Start here

- [Mechanism and boundaries](notes/mechanism.md): what is reused, what is skipped,
  and what must still be observed.
- [Verified Arm DDR4 result](notes/pgx-ddr4-result.md): all five arms, paired
  measurements, semantic evidence and the process-timer limitation.
- [DDR5 and HBM experiment](experiments/pgx_standards/README.txt): exact presets,
  controller choices, gates, metrics and launch commands.
- [Current validation status](experiments/pgx_standards/STATUS.md): 72 native
  semantic invocations, 162 targeted checks and completed job6661 Arm results.
- [Decision history](notes/decisions.md): retained, negative and parked directions.
- [Raw DDR4 timing samples](results/pgx-6660/samples.json) and
  [paired summary](results/pgx-6660/summary.json).

## Current result

The DDR4 RowHit combination has measured benefit on the tested Arm allocation:
1.21–1.32× native simulation speedup over original scan, and 1.06–1.08× over the
better of the two individual shortcuts. All five paired rounds win in all four
cases. This is native elapsed time including frontend/controller/drain, not a
reduced-model operation count. It excludes initialization and finalization.

The same manual mechanism has now been tested on DDR5, HBM3 and HBM4 in
job6661. Each uses its own standard-specific functions and controller. HBM34's
row/column buses, clock edges and pairing filters remain in use. The returned
archive establishes scoped native simulation and process gains; automatic
generation and the C++/IR correctness bridge remain research questions.

## Run the prepared standards experiment on the existing cluster setup

Clone this branch into a fresh directory. In `research/experiments/pgx_standards`:

```bash
export RAMULATOR_BUNDLE="$HOME/ramulator-pgx-retry-PEsmOB/ramulator-pgx"
sbatch --export=ALL --partition=main --nodelist=safari-sparky4 job.sbatch
```

This reuses the successfully built job6660 bundle as read-only input. It writes
variants and results into a new per-job directory. Do not move the old build:
its compiler database contains absolute paths. No new header installation is
needed. The job refuses a modified source manifest or changed baseline library.
The output is `~/ramulator-standards-results-JOBID.zip`, including failure logs.

The job runs semantic gates first, then 300 serial timed invocations. Do not run
the benchmark directly on a login node. Do not overlap experiments or resubmit
an unchanged failed run. The fixed acceptance rule is in the experiment README.

## Restore without the old workspace

The full simulator snapshot is this branch's root source. The research directory
contains all five helper templates, input traces and their provenance, build/run
scripts, and the tested header override. [bootstrap.py](bootstrap.py) materializes
a standalone source/vendor bundle from a clean clone, fetching only pinned
dependency revisions. It does not start a build or benchmark. Alternatively,
the original portable source checkpoint remains available privately to the owner.

```bash
python3 research/bootstrap.py --output /absolute/new/bundle
```

Build inside an appropriate allocation using the resulting `build.py` and rerun
the original baseline experiment to establish fresh machine-specific provenance.
The standards launcher intentionally checks job6660 by default; for a new host,
point `RAMULATOR_BASELINE_RECORD` to the fresh baseline run's `environment.json`.
Python development headers, a C++20 compiler, CMake and PyYAML are prerequisites.
Generated source is frozen for these experiments; do not regenerate it silently.

## Preservation and evidence

The branch includes current simulator changes, experiment source, input traces,
native measurement samples, local validation summaries and detailed notes.
The larger historical research Git bundle and complete environment/command logs
remain in the owner's durable checkpoints; this branch is not a claim that every
historical scratch file has been published. Full raw archive hashes are recorded
in the notes. Public samples omit account-specific environment records.

Source changes at the root include the prior opt-in FRFCFS representative route,
frontend drain/callback instrumentation and frozen generated DRAM definitions.
The RowHit candidate libraries are separate build products created by the
experiment builders. Selecting this Git branch alone does not enable every
optimization in the default simulator. Mainline plugin/controller behaviour is
not changed by simply importing the experiment scripts.

No blanket exactness, all-standard performance, arbitrary C++ effect analysis,
automatic-policy transformation or novelty claim is made. Keep negative and
ambiguous results visible. Preserve raw samples before revising any conclusion.
