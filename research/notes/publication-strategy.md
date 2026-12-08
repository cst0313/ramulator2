# Building a publishable Ramulator result

8 December 2026. This is a publication strategy grounded in a selected set of recent papers, not an acceptance prediction or an exhaustive novelty search. It builds on the verified Arm results and the Lean checkpoint c179e25. No new simulator measurements were run for this review.

The project has a useful empirical result, but the present combination of hand-specialized handlers, lookup forwarding and a simple dominance guard is not yet a convincing general-method paper. The missing contribution is a reproducible way to derive useful work elimination while preserving the extension contract. More DRAM presets and more Lean lemmas alone would not supply that contribution.

A plausible central claim is: **we automatically identify simulator state queries whose answers cannot affect a scheduling decision, and remove them only where their effects and dependencies permit it, reducing work under sustained memory activity without adding extension notifications.** This is a target claim, not a description of a completed implementation.

## What recent architecture papers make significant

I reviewed the following primary papers or official author/conference material. The lesson column is an interpretation for our project. Their speedups use different workloads, baselines and accuracy contracts and must not be compared as a ranking.

| Work | Contribution and evidence | What we should mirror |
| --- | --- | --- |
| [Assassyn, ISCA 2025](https://mcanini.github.io/papers/assassyn.isca25.pdf) | A shared programming abstraction generates simulation and RTL. The evaluation reports matching cycle counts across tested designs and simulator speedups of 2.2× for CPUs and 8.1× for HLS designs against Verilator-generated simulation. | Put the reusable abstraction and semantic relationship first; demonstrate it across meaningfully different designs. The result is more than a faster inner loop. |
| [OmniSim, MICRO 2025](https://arxiv.org/pdf/2508.19299) | Coupled functional/timing simulation supports 11 difficult HLS designs that previous tools could not handle. Reported end-to-end speedups include compilation: 30.7× geometric mean against co-simulation for the difficult designs, and 1.26× against LightningSimV2 on its suite, with a 6.61× maximum. Difficult-design cycle error averages 0.09%. | New capability can matter as much as the mean speedup. Include construction costs and disclose the accuracy contract; its near-RTL accuracy is different from our exact-baseline requirement. |
| [RTeAAL Sim, ASPLOS 2026](https://arxiv.org/html/2601.18140v1) | Reformulates RTL simulation as sparse tensor algebra. Studies seven kernel forms, four host machines, compilation cost and instruction/data-cache tradeoffs. Reports competitive runtime with Verilator, not a universal win over every simulator. | A useful representation with explanatory experiments can be significant without a headline 10× runtime gain. Explain why code size, data layout and host architecture change the result. |
| [Lotus, ISCA 2026](https://people.csail.mit.edu/sanchez/papers/2026.lotus.isca.pdf) | Uses task dataflow on an eight-FPGA prototype. Reports 8× over a 128-core server. Its selective execution skips unchanged inputs; side effects inhibit skipping. The evaluation shows no selective-execution benefit for NTT/MatMult when inputs change each cycle. | Characterize when a mechanism stops helping, and separate work reduction from realized speed. Our prospective opportunity concerns irrelevant answers during changing activity, not merely unchanged inputs. |
| [Concorde, ISCA 2025](https://arxiv.org/html/2503.23076v1) | Compositional analytical/ML CPU modeling reports over five orders of magnitude faster prediction with about 2% average CPI error, and a nearly 150-million-evaluation attribution study. Preprocessing/training are separate costs. | Show an architectural study enabled by the tool, and account for amortization. Approximate prediction is related work, not an exact-runtime comparator. |
| [Cohet and CXLSim, HPCA 2026](https://2026.hpca-conf.org/details/hpca-2026-main-conference/43/Cohet-A-CXL-Driven-Coherent-Heterogeneous-Computing-Framework-with-Hardware-Calibrat) | The official conference abstract reports hardware-calibrated full-system CXL simulation with 3% average error and application case studies. Only that primary abstract was used here. | Distinguish validation of a hardware model from preservation of a simulator's behavior. Our acceleration can be exact relative to Ramulator without proving Ramulator is exact relative to physical DRAM. |

Ramulator 2.1 already contributes Python specifications, two-way code generation, modern controller support and validation infrastructure. We must build on these rather than claim them as ours. Its paper explicitly identifies composed filters and modern DRAM features as part of extensibility: [Ramulator 2.1, June 2026 preprint](https://arxiv.org/pdf/2606.13844).

## The distinction worth testing

A timing query can receive different inputs on every cycle and still be irrelevant to the chosen request. If an incumbent is ready and an eligible challenger arrived no earlier, either readiness answer leaves the incumbent selected. This is a specific example of work that is active but does not influence the current decision.

The distinction from unchanged-input skipping is useful motivation, not a novelty proof. Dead-code elimination, partial evaluation, program slicing, query optimization and guarded specialization already remove irrelevant computation in other settings. A reviewer can reasonably ask why an ordinary compiler cannot perform this transformation and why adding an if statement is insufficient. We need a concrete answer involving the actual callback, alias, binding and policy boundaries, supported by emitted code and measurements.

The strongest direction is a restricted, explicit compiler representation for selection and state-query operations. It should derive when answers matter, check effect/read-write conditions, emit a fast region and retain original execution where it cannot justify the rewrite. Lean can check reusable transformation rules. The extractor or translation validator must connect them to actual code; we must identify the trusted components instead of calling the whole pipeline verified.

This is narrower and more achievable than proving arbitrary C++ or rewriting Ramulator in a new language. It is also stronger than a hand-written whitelist for DDR4/DDR5/HBM. A held-out standard or policy should be accepted or refused by unchanged machinery, without inserting its name into the optimizer.

## Three contributions to aim for

1. **A measured explanation of redundant work under dense traffic.** Relate activity, queue occupancy, eligibility, ready-winner position and effect boundaries to the work that can be omitted. Show why idle skipping and cross-cycle caches leave this work, and where bookkeeping removes the benefit.
2. **An automatic transformation with an explicit correctness contract.** Derive selection-query omission and within-region reuse; preserve command publication, stable ties, filters, issue order and registered observers. Demonstrate a checked rule and a real source/IR connection, plus correct refusal/fallback for unsupported effects.
3. **A practical native implementation and an architectural use case.** Show end-to-end benefit over strong exact alternatives, transparent behavior for supported existing extensions, and one useful design exploration completed with less compute or more coverage under a fixed budget.

These are proposed contributions. At present we have scoped evidence for parts of the first and third, and an abstract proof building block for the second.

## What the current evidence can support

| Area | Current evidence | Missing for the proposed paper |
| --- | --- | --- |
| Native benefit | Job 6661 verifies 300 timing samples; dense process speedups 1.215–1.304× in selected DDR5/HBM3/HBM4 RowHit cases. | Broad representative workloads, longer runs and a controlled comparison to the supervisor's event-driven branch. |
| Mechanism isolation | Original, region-only, forwarding, dominance and combined arms; all maintenance within measured runs. | Automated emitted candidate, coverage/fallback cost and compiler/code-layout explanation. |
| Correctness | Full command traces, targeted vectors, callback count+digest; 16 Lean lemmas/counterexamples. | Actual C++/IR correspondence, full changed-observation records, representative grouping invariants if grouping is claimed, and supported-extension contract. |
| Generality | Manual RowHit variants across several standards; comparison-tail reasoning transfers to FRFCFS. | Untouched generator on held-out features/policies; two policies with the same comparison tail alone provide limited policy diversity. |
| Host portability | Scoped Arm measurements and historical x86 work. | Matched contemporary builds/configurations on Arm and x86. The history is not a controlled ISA or cache comparison. |
| Research utility | Faster benchmark execution. | One meaningful architecture question studied using the tool; quantify additional exact simulations or time saved. |

The five existing timing rounds are preliminary paired evidence. They do not establish a universal speedup, and repeated samples of the same trace do not create independent workload diversity. The old callback digest should not be relabeled a full trace. Preserve these limitations in the paper and artifact.

## Design the evaluation around claims

The following are planned questions and figures, not a request to run a large Cartesian product now.

| Planned result | What it answers | Necessary comparison or control |
| --- | --- | --- |
| Activity versus removable work | Does the mechanism retain opportunities when simulated memory is continuously busy? | Original scan and actual event-driven branch across light, bursty and saturated traffic; record queue occupancy and issue density, not just configured queue capacity. |
| Exactness and refusal matrix | Does the claimed compatibility boundary hold? | Ties, filters, req.command writes, exceptions, metadata mutation, callback feedback, HBM pairing, plus unmodified representative plugins. Compare event sequences/state where behavior changes. |
| End-to-end runtime distribution | Does saved work survive all runtime costs? | Original, supervisor's event-driven implementation, best retained exact same-policy candidate, and generated candidate. Report simulation and whole-process intervals. |
| Mechanism ablation | Which transformation causes each gain? | Region recognition, lookup reuse and omission separately and together; include guard/fallback costs. A guard-free diagnostic is not an extension-compatible contender. |
| Generalization and coverage | Is this an automatic method rather than a collection of ports? | Freeze the generator, then add a policy with different selection structure or a held-out DRAM/controller feature. Measure accepted/refused sites and fraction of runtime covered. |
| Cost and portability | Why does the mechanism win or lose? | Code size, build/proof cost, cycles/instructions/branches/cache counters where supported, and matched Arm/x86 runs. Instrumented characterization is separate from fair timing. |
| Architectural case study | Why should an architect care? | A fixed compute budget for a genuine policy/refresh/controller study; preserve exact outputs and report extra configurations or elapsed time saved. |

Choose workloads by the mechanisms they exercise: streaming bandwidth, row locality/conflicts, mixed reads/writes, irregular accesses, bursty phases and a frontend with feedback. Keep q32 as a cost regression and q128/q512 as dense controls. Include several independent application traces with provenance; the current saturated H264 prefix is one application-derived input, not an application suite or an IPC experiment. Use a representative feature matrix rather than every standard/preset combination.

For extension coverage, distinguish observability from mutation. An existing command counter/trace recorder is one kind; a plugin injecting maintenance is another; a scheduling filter rejecting otherwise ready commands is another. Preserve the existing lifecycle. Arbitrary unsupported binary interposition should either be covered by a binding argument or explicitly excluded from the stated contract, never silently assumed harmless. This does not authorize dropping currently supported behavior to improve performance.

Determine durations and repeats from a separate variance pilot, then freeze them before collecting evaluation results. Use exclusive allocated resources, CPU affinity and paired blocked ordering; retain all raw samples and report uncertainty, per-workload ratios and regressions. Do not retest an unchanged case until it looks favorable. The earlier all-five-win/3% gates are operational research decisions, not a substitute for an uncertainty analysis or a conference acceptance threshold.

## The next cycle should still be small

**Gate 1: novelty and claim.** Compare our proposed automatic transformation directly with the closest compiler/simulator methods. The selected architecture papers motivate the question, but a focused compiler literature review is still needed before claiming a new algorithm. Write a worked example that ordinary compiler optimization fails to remove, with a source/effect explanation.

**Gate 2: one real transformation.** Build one compiler-resolved readiness slice and connect the Lean rule to it. It must emit useful omission in both original scheduler contexts and refuse counter, exception, input-mutation and unresolved-binding controls. No performance job if the bridge is only a hand-written model or an unchecked assertion.

**Gate 3: the small native gate.** Use the prepared Codex handoff's paired comparison against the matched manual implementation and best retained candidate. This tests whether automation retains the gain. Passing is a reason to expand evaluation, not a completed paper. A failure becomes a bounded negative result.

**Gate 4: publication evaluation.** Only after the mechanism survives do we run the representative workload/feature/host study above and the architecture case study. Avoid expanding to packed timing state, parallel channels and replay at the same time; those could become separate papers or follow-up work.

A useful kill condition is that the supposed automatic method requires new hand-written exceptions for each policy or extension, or falls back across nearly all important work. Another is that its proof guards lose to the retained manual candidate even though the abstract operation count improves. We should change the contribution rather than conceal either result.

## Venue and paper structure

My judgment is that a compiler/systems mechanism with strong semantic boundaries and native evaluation could fit ASPLOS. An architecture-simulation contribution with broad architectural impact could fit MICRO or ISCA. These are plausible audiences, not acceptance predictions. A narrower measurement/optimization study may be better scoped for a simulation/performance venue such as ISPASS or a focused short paper; venue fit should follow the finished contribution.

The working paper can be organized around: the dense-activity problem; characterization of answer-irrelevant work; the transformation and its correctness contract; implementation and fallback; end-to-end evaluation; one architecture use case; limitations and related work. The headline should be the general method. Lean belongs in the correctness argument and artifact, not as a novelty claim by itself.

There is no defensible rule that we need an arbitrary 2× or 10× speedup to publish. A modest, robust improvement can matter if it enables a general capability and preserves difficult semantics. Conversely, a large synthetic speedup with manual assumptions and weak baselines may not make a strong paper. Our current 1.2–1.3× dense process result is a promising starting point; the next decisive work is generalization with a real implementation bridge.
