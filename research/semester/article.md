# Exact acceleration inside busy DRAM scheduling cycles

Semester report draft · 9 December 2026 · Source checkpoint `dcfee51`

## Abstract

A request can spend many cycles waiting in Ramulator's queue. In each scan,
the simulator works out what command the request needs next and whether that
command can issue. Some of those answers cannot change which request wins.
For example, a later arrival cannot beat an already ready, earlier arrival.
The host can sometimes skip a query while simulating the same command order.

On six dense DDR5, HBM3 and HBM4 cases, the existing combined scheduler used
about **18–23% less whole-process time** than the original scheduler and
**4–7% less** than the faster single shortcut in each round. The five paired
rounds per case came from one Arm allocation.

We also studied what happens when the timing query has effects of its own.
Even an unused answer can decide whether a later step logs an event or throws.
In our ordered model, the worst case requires keeping every independent check
through the last possible effect. The inspected C++ build still lacks the
binding and live-tree guarantees needed to apply this result transparently.
The next experiment tests whether an explicit interface can preserve those
effects and remove a real traversal.

[Portrait explainer](figures/semester-poster.pdf) ·
[Explore the paired runs in Plotly](figures/poster-pairs.html)

## Questions and contributions

Dense cycles still admit requests, complete reads, issue commands and run
hooks even when there is little time to skip. This report asks which work
repeats within a busy decision, what observations constrain removal, and
whether opportunity survives the full cost of implementing it.

1. A [source-grounded simulation account](architecture.md) identifies where
   admissions, prerequisite publication, checks, issue and extensions interact.
   It includes the request lifecycle, scheduler decision and hook order.
2. A reproducible analysis recomputes 400 archived native samples, preserves the
   round as the paired block and reports both scoped gains and missing costs.
3. A [derivation and finite check](effect-slice-result.md) establish the prefix
   required to retain ordered effects in an abstract readiness query, with an
   applicability decision tied to the resolved C++ call chain. Previous
   [Lean results](../lean/README.md) establish abstract scan lemmas under their
   assumptions. The model and Lean proofs do not certify the C++ binaries.

## Mechanisms and research priorities

Use `Q` for requests in a scanned queue, `B` for bank count, `K` for
distinct sound timing-equivalence classes and `D` for hierarchy depth on a
single-bank path. A query with wildcard targets can visit more than `D`
nodes. Standard-specific hooks and controller filters can change which
complexity applies.

| Rank and mechanism | Generality and dense savings | Maintenance cost and obligations | Current decision and closest work |
| --- | --- | --- | --- |
| 1. Guarded handler specialization, bank-pointer forwarding and winner dominance | Reuses an address computation and reduces timing checks without waiting for idle cycles. RowHit still clears bank flags and scans the queue in `O(B+Q)` before query costs. Savings depend on recognized handlers and requests that arrive after a ready incumbent. | Invocation guard and scratch state, with no persistent readiness index. Retain live row and deadline reads, ordered filters, prerequisite writes, arrival ties, scope and fallback. | **Promote scoped native result.** Partial evaluation, redundant expression reuse and partial dead-code elimination already cover the basic techniques. |
| 2. Effect-preserving readiness slice | Could transfer to different policies with dead results and explicit effect boundaries. The new bound gives zero guaranteed visit savings when the last gate can affect observations. | Requires real call binding, valid finite traversal, preserved exceptions and effects, stable operands and fallback for unknown code. Compiled coverage and certificate amortization are open. | **Park transparent application.** Evolve an explicit boundary only through the next test. Compare with Bodík–Gupta and interprocedural program slicing. |
| 3. Rebuilt exact representatives and shared timing common prefixes | Under certified equivalence, reduction to `K` timing queries after visiting `Q` requests, versus one query per eligible contender. Useful when `K` is much smaller and pure timing reads are a bottleneck. | Partitioning, reset and reduction cost, stable global encounter order and equal timing behavior under matching snapshots. A maintained index adds insertion, deletion, invalidation and plugin-write costs. | **Retain scoped R1+direct evidence.** Park the maintained-index route and the standalone FRFCFS replacement against the stronger retained comparator. Compare with bankwise command queues and dependency-based incremental computation. |
| 4. Residualizing timing issue and update traversal | Could remove generic dispatch and repeated rule-table interpretation even when every tick issues. Savings depend on affected sibling fan-out and timing-rule mix. | Guards or immutable contracts for spec data, histories, sibling and wildcard behavior, integer semantics and state materialization before hooks. | **Park current guarded approach.** Previous exact guards lost their cost gate. Compare with partial evaluation and discrete-event timing models. |

Idle skipping can complement these mechanisms when safe quiet intervals exist.
Earlier deadline caching lost native cost gates, rebuilt-and-sorted dominance
lost a cost gate, and hoped-for busy replay windows were disrupted by native
arrivals and callbacks. The prior [decision index](../notes/decisions.md) and
[formal roadmap](../notes/lean-and-roadmap.md) document the tested boundaries.

## Experimental design and provenance

Job 6660 uses DDR4 RowHit and provides 100 samples. Job 6661 uses DDR5
`DDR5_16Gb_x8/DDR5_4800B` with GenericDDR, plus HBM3
`HBM3_16Gb_8hi/HBM3_6400Mbps` and HBM4 `HBM4_32Gb_8Hi/HBM4_8000Mbps`
with HBM34. The latter retains separate row/column slots, edges and pairing
filters. The workloads are read-only traffic at queue depth 128, mixed traffic
at depths 512 and 32, and an H264 memory-trace prefix at depth 128. Each contains
32,768 accesses. Requests are retried when the queue is full.
The Job 6661 setup uses one controller, Open row policy, AllBank refresh,
RoBaRaCoCh, equal frontend/memory clock ratios and full callback drain.
The H264 prefix omits CPU instruction gaps and does not establish application IPC.

Five arms compare the original scan, the guarded hand region, forwarding,
dominance and the combination. Each Job 6661 case has five cyclically ordered
rounds with each arm in each position once. Compare two arms only within the
same case and round. The reported speedup is the median of the five paired
ratios. The faster-single comparison uses whichever of forwarding and dominance
finished first in that round. One DDR5 forwarding outlier remains in the raw data.
The predeclared dense gate requires all five rounds to improve and median
speedup above 1.03× against original and faster single. It does not apply to
the q32 or H264 checks.

Job 6661 ran on AArch64 Linux with GCC 13.3, C++20 Release, Python 3.12.3
and exclusive allocation bound to CPU 1. The recorded baseline library
hash agrees with Job 6660. Archive analysis checked mapped library paths
and recorded hashes. The archive excluded the binary bytes. The complete
preparation, source and archive hashes are documented in the
[DDR4 record](../notes/pgx-ddr4-result.md), [DDR5/HBM record](../notes/pgx-standards-result.md),
[Job 6661 findings](../results/pgx-6661/findings.json) and
[pinned source inputs](../experiments/pgx_standards/expected-inputs.json).

## Results and limitations

| Job 6661 dense case | Original / combined simulation | Original / combined process | Faster single / combined process |
| --- | ---: | ---: | ---: |
| DDR5 read q128 | 1.2255× | 1.2149× | 1.0379× |
| DDR5 mixed q512 | 1.2184× | 1.2150× | 1.0562× |
| HBM3 read q128 | 1.3200× | 1.3037× | 1.0680× |
| HBM3 mixed q512 | 1.3028× | 1.2972× | 1.0735× |
| HBM4 read q128 | 1.3065× | 1.2941× | 1.0548× |
| HBM4 mixed q512 | 1.2913× | 1.2871× | 1.0607× |

All six dense cells pass the predeclared rule against both comparators.
Job 6660's DDR4 dense simulation ratios are 1.3213× and 1.2936× against
original for read q128 and mixed q512. Its older process timer can show
roughly 50 ms steps, so the report uses DDR4 simulation ratios. Job 6661's
outer timer uses a blocking wait with an independent watchdog. Job 6661
includes a small added gain over the faster single for DDR5 H264
(1.0274× simulation), below the dense threshold. The frozen runs preserve
all samples. Five same-allocation rounds cannot estimate uncertainty across
machines, nodes, builds or separate allocations. Use the figure's observations,
range and raw median absolute deviation as descriptive summaries.

![Paired dense runtimes](figures/paired-process.svg)

![Ablations across standards and workloads](figures/simulation-ablations.svg)

### Time, operation counts and maintenance

Simulation time includes normal frontend and controller execution, guard
work, queue maintenance, refresh and drain. Process time also includes
startup, finalization, output and watchdog setup. In Job 6661 the difference
is 53.52–55.11 ms, with a median of 54.25 ms. This is the aggregate outside
the simulation interval. Separate scheduler-kernel time, guard cost, bank
flag maintenance, other queue maintenance and refresh cost were **not
measured separately** in this batch. There is no basis for a stacked runtime
breakdown of those components.

Audit-only operation counts from Job 6661 confirm handler recognition,
forwarded lookups and skipped readiness calls in all 12 settings. These
counters cannot allocate host time among mechanisms. The [ablation figure](figures/simulation-ablations.pdf)
reports whole-simulation differences between arms, including maintenance.
The [time-gap figure](figures/process-overhead.pdf) shows the only measured
timing split. The [raw paired export](figures/paired-rounds.csv),
[summaries](figures/paired-summary.csv) and [interactive figure](figures/interactive.html)
give access to individual observations.

![Time outside Simulation.run](figures/process-overhead.svg)

### Behavioral evidence and threats

Job 6661 includes 72 semantic invocations, 60 nonreference byte-for-byte
issued-command traces, 60 callback count-plus-64-bit-digest comparisons,
162 full targeted observation comparisons and normalized stats/library
mapping checks for all 372 invocations. Callback digests can collide and
provide less coverage than full event traces. HBM3 and HBM4 share a controller.
One simulated channel per run, one Arm allocation, finite trace prefixes
and a finite extension suite limit scope. Absolute simulation runtimes across
these standard presets do not compare physical DRAM speed. Job 6663 was a
compiler and semantic investigation. It retained looping-pure IR evidence,
five negative controls and the failed Job 6662 attempt. It produced no
performance measurement or automatically certified transformation.

## Prior work and scope of novelty

- **Scheduling and simulation.** Rixner et al. study scheduling policies
  for DRAM bandwidth. Ramulator 2.1 describes composable models and
  validation. DRAMsim3 uses bank/rank command-queue organization. The scoped
  optimization here reduces host work while keeping the modeled arbitration
  policy and configured controller path. [Rixner et al.](https://cs.rice.edu/CS/Architecture/docs/rixner-isca00.pdf)
  [Ramulator 2.1](https://arxiv.org/abs/2606.13844)
  [DRAMsim3](https://par.nsf.gov/servlets/purl/10216399)
- **Conditional elimination and dependence analysis.** Bodík and Gupta
  use path-sensitive slicing for partial DCE. Horwitz, Reps and Binkley
  formalize interprocedural slicing with dependence graphs. Allen and Horwitz
  study correctness when execution may fail to terminate. The readiness
  prefix bound is a domain-specific instance of control and observation
  dependencies. The contribution to pursue would be a reusable,
  simulator-specific contract and validation method with measured acceptance
  under existing extensions. This work has not yet demonstrated either.
  [Bodík and Gupta](https://doi.org/10.1145/258916.258930)
  [Horwitz, Reps and Binkley](https://cs.odu.edu/~cmo/classes/old/cs795fa03/readings/HorwitzRepsBinkley90.pdf)
  [Allen and Horwitz](https://doi.org/10.1145/3434489)
- **Specialization and dynamic dependencies.** Partial evaluation specializes
  a program to known inputs. LLVM already distinguishes memory effects,
  progress and preemption. Self-adjusting computation uses tracked dependencies
  for change propagation. A Ramulator-specific result would need to establish
  how actual query bodies and live topology can justify refinement across
  policy boundaries, and whether the cost dominates simpler exact candidates.
  [Jones, Gomard and Sestoft](https://raspi.itu.dk/people/sestoft/pebook/preface.html)
  [LLVM LangRef](https://llvm.org/docs/LangRef.html)
  [Acar, Blume and Donham](https://arxiv.org/abs/1106.0478)

## Reproduction and remaining questions

From the repository root, use Python 3.14.7 with the locally verified
versions in [requirements](requirements.txt):

```sh
python -m pip install -r research/semester/requirements.txt
python research/semester/check_effect_slice.py research/semester/effect-slice-evidence.json
python research/semester/plot_results.py research/semester/figures
python research/semester/make_poster.py research/semester/figures/semester-poster.pdf --interactive research/semester/figures/poster-pairs.html
python research/semester/verify_evidence.py
python research/results/pgx-6660/recompute.py
```

The plots regenerate from the committed raw samples and check against the
archived paired ratios. The interactive files load Plotly from its CDN.
For the original configurations and isolated Slurm setup, see
the [Job 6660 launcher](../experiments/pgx_portability/README.md) and
[Job 6661 launcher and gate](../experiments/pgx_standards/README.txt).
The Job 6661 report records the archive SHA256 and full reanalysis command.
The compiler evidence and failed attempt are reproduced via the commands
and manifests in [Job 6663](../results/query-obligation-6663) and its
[run note](../notes/query-obligation-cycle.md).

Next, test a single explicit, separately bound readiness/effect boundary
against supported opaque, throwing and result-dependent controls, as specified
in the [cycle result](effect-slice-result.md#next-discriminating-experiment).
If it succeeds, measure accepted coverage on retained dense invocation
corpora, then evaluate full costs against the exact retained comparators on
independent allocations. An article submission would also need full relevant
event observations, tests with extensions outside the initial workload,
a stronger host/build comparison, and a closer comparison of implementation
coverage with conventional compiler slicing. These remain open research goals.

[Claim-to-evidence table](claims.md) · [Verification record](verification.md) · [Portrait poster PDF](figures/semester-poster.pdf) · [Poster guide](poster.md) ·
[Draft supervisor update](supervisor-update.md)
