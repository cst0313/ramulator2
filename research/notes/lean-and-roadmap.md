# Making Ramulator faster without changing what it simulates

8 December 2026. Based on baseline c6c7a5d and the published research snapshot 79a7b90, with verified result notes at e3b7ee5. The Lean files accompany this report. No new simulator performance measurements were taken for this analysis.

The central question is how to make a busy simulated cycle cheaper. An event-driven simulator helps when it can move past time in which nothing relevant happens. Dense traffic does not eliminate every quiet interval, but requests, completions, refresh and plugin observations leave fewer intervals that can be skipped safely. A mechanism that still examines much the same queue every busy cycle can therefore lose most of its advantage.

Our current result addresses work inside those busy cycles. On the tested Arm configurations, the retained combination improves dense whole-process runtime by about 1.215–1.304× over the original scan for DDR5/HBM3/HBM4. That result includes the earlier guarded handler specialization as well as bank lookup forwarding and streaming dominance. It is not a measurement of R1 representatives alone. Five paired rounds, specific presets and short saturated traces support a scoped result, not a universal guarantee.

The most promising larger question is whether a compiler can discover these opportunities from the simulator and preserve ordinary extension behavior automatically. The next contribution should be a mechanism for establishing where work is unnecessary, rather than another manually maintained list of DRAM special cases.

## What Lean has actually checked

Lean 4.19.0 successfully checked 16 lemmas and counterexamples. The main result covers an arbitrary finite queue, not a fixed queue size or enumeration. If the current winner is ready and the next eligible request arrived no earlier, asking whether that next request is ready cannot change the winner. A blocked challenger loses to readiness; a ready challenger loses to arrival order. Equal arrival keeps the incumbent, exactly as the strict comparison in the inspected schedulers does.

The proof covers the common comparison tail of FRFCFS and FRFCFSRowHit. It does not say those schedulers have the same eligibility rules. RowHit's prerequisite pass, row-hit protection and filters must remain in place before applying the theorem. The Lean list represents the already-established eligible order; it does not authorize moving effectful filters into a separate pass.

The important counterexample is equally simple. Suppose check_timing increments a counter and then returns false. The request still loses, but skipping the call changes the counter. A throwing check changes control flow. A query that changes an arrival field can invalidate the guard itself. All three distinctions have checked witnesses in the model. They explain why a correct comparison theorem alone cannot justify an automatic C++ rewrite.

| Proposed rule | Checked statement | Remaining implementation obligation |
| --- | --- | --- |
| Skip a dominated readiness query | Winner and cached readiness agree for arbitrary finite pure scans. | Establish actual call effects, termination, binding and stable inputs; preserve command publication/filter order. |
| Choose a representative | An earlier incumbent beats an equal-readiness member; equal-arrival reordering can change identity. | Prove grouping equivalence, global stable encounter order, coverage and maintenance. Bank+command is not a universal certificate. |
| Forward a bank lookup | Equal lookup results may be substituted while reading the later state. | Prove topology, address, identity and pointer lifetime conditions for the actual calls. This small lemma does not prove C++ memory safety. |
| Share timing work | Same-snapshot pure conjunctions admit shared prefixes/maxima. | Preserve wildcard targets, sibling/ancestor deadlines, history effects and observation boundaries. No stale Boolean reuse. |

No added axiom or unfinished proof is used. The checker audits every theorem's dependencies; only Lean's standard logical axioms appear. The file is a hand-written abstraction, however. It is not a verified translation of the simulator, and it proves neither the whole C++ program nor arbitrary plugins. Lean checks the formal statement we supply; the connection between that statement and compiled code is itself a research obligation. See the [Lean kernel documentation](https://lean-lang.org/doc/reference/latest/Elaboration-and-Compilation/) and [axiom auditing documentation](https://lean-lang.org/doc/reference/latest/Axioms/).

## Following one simulation from start to finish

The following is the complete control path for the examined trace-driven GenericDDR/HBM34 configurations, with the CPU-driven alternative called out. Other controller implementations and external integrations have their own entry points; this is not a claim that every plugin in the repository has been analyzed.

### Configuration and construction

The Python DRAM descriptions define organizations, commands, timings and handlers. Code generation emits C++ implementations; the build links them with controllers and the Python binding. At runtime, Python component objects become configuration dictionaries. The C++ factory constructs the frontend, memory system, controllers, schedulers, row policies, refresh managers and optional plugins, then connects them.

A DRAMDevice builds the node hierarchy and a flat bank-pointer array. Each node allocates per-command deadlines and history windows. Controllers allocate queues, active-bank bookkeeping and component instances. This is a natural place to specialize facts that can actually be proved invariant. It is not enough to assume that configuration objects remain unchanged forever: extensions can alter public metadata later.

### Frontend and clock coordination

Simulation.run advances the frontend and memory system according to their clock ratios. In the inspected loop, the frontend ticks first when due, its finished condition is checked, and then the memory system ticks when due. Reordering that sequence can change admission or the final simulated cycle.

LoadStoreTrace attempts an access and retries it after rejection. The research frontend enables full drain by counting outstanding requests and installing completion callbacks. Without that option, its termination condition differs. For SimpleO3, the frontend instead advances the LLC and each core; completions return through the LLC and can unblock future instructions. The H264 benchmark used a saturated memory-access prefix, so it does not measure this CPU feedback path or application IPC.

### Admission and queue state

The memory system validates transaction size, maps the channel and calls its controller. The controller maps the intra-channel address and selects the final command. A read can be forwarded from a buffered write; duplicate writes can be coalesced, with a callback inside send. Otherwise the request enters a bounded read/write queue, or admission fails. Arrivals, retries and synchronous callbacks are part of the semantics.

This is why replaying the same bank/row command pattern is insufficient. Different full addresses can produce different forwarding or coalescing behavior, which changes queue membership and later work.

### A controller tick

The controller advances its clock, accounts for queue occupancy and serves due read completions. Refresh then gets its opportunity to inject maintenance. The row policy and plugins run pre_schedule. GenericDDR considers active requests first, then priority requests, then read/write traffic. A nonempty priority queue can block ordinary traffic even when its head is not ready; replacing this with a global best-request search changes behavior. Write-mode transitions occur at the existing point in the read/write path.

For FRFCFSRowHit, pass one publishes every request's prerequisite command and records bank row hits. Pass two runs eligibility and row-hit preemption checks, then compares readiness and arrival. The winning request is checked for readiness again by ControllerBase. That repeated query is a possible local factoring site only if its intervening operations and called functions meet a proof of equivalence; it is not permission to remove it blindly.

### HBM adds sequential issue opportunities

HBM34 is not a DDR controller with more banks. On a rising edge it may issue a column command, then tries a row command. Falling-edge row opportunities have PRE and pairing restrictions. Pseudo-channel and bank identities, and the remembered rising-edge command, affect eligibility. The column issue can change timing/state before the row-slot search. A readiness snapshot made before both searches is therefore not generally valid for both. Optimizations should first stay inside one scheduler invocation.

### Prerequisites, readiness and issue

Prerequisite handlers inspect live state to decide whether the next step is, for example, activation, precharge or the final read/write. The timing query descends the hierarchy and checks deadlines; wildcard targets require the relevant descendant conjunction. Bank state is only one input to overall readiness. Rank, bank-group and sibling timing constraints still matter.

When a command issues, the device updates timing before applying its state action. Timing updates maintain command histories and shared windows, apply max-based deadline updates, update siblings where required, and recurse through the affected hierarchy. Some constraints use a previous command window, not simply the most recent issue time. A compact timing representation must preserve these distinctions.

The controller then invokes row-policy and plugin on_issue hooks. A terminal request retires; an opening command may move its request to the active queue. Reads get a future completion time; writes invoke their callback at the existing retirement point. Finally, post_schedule hooks run. A plugin can observe or change state at these points, so they are real boundaries for reuse.

### Completion and final output

Pending reads invoke callbacks when their depart time is reached. Those callbacks can modify queues or future input, rather than merely accumulate statistics. The frontend's finished condition determines when the run loop stops. Finalization and statistics collection happen outside the measured Simulation.run interval; whole-process timing includes additional setup/output work.

The current audits compare full command traces and targeted observation vectors. Callback coverage is a count plus a 64-bit digest, not a full event-stream equality proof. This corrects earlier stronger wording. Future transformations that alter callback handling need explicit event records at the affected boundaries.

## Where work could be removed

| Stage | Candidate saving | Condition that prevents an incorrect shortcut |
| --- | --- | --- |
| Construction/code generation | Residualize a configured generic simulator into smaller specialized code. | Revalidate or fall back when mutable metadata or handler identities change. |
| Trace ingestion | Predecode addresses and replay immutable input records. | Preserve request order, retry behavior, sizes and mapping configuration; measure setup separately. |
| Admission | More compact queue/index representation. | Preserve duplicate addresses, callback order and stable iterators; charge maintenance. |
| Candidate selection | Eliminate queries whose answers cannot change selection. | Preserve eligibility effects and establish query effects automatically. |
| Prerequisite/row-hit path | Share address resolution and direct dispatch within a safe interval. | Use live state; prove aliasing, binding and handler effects. |
| Timing reads | Batch or share pure reads across a request group. | Same snapshot and exact targets; no command issue or unknown callback inside the batch. |
| Timing updates | Compile a whole sparse update traversal or pack deadline operations. | Preserve histories, siblings, integer behavior and public state at observations. |
| Hooks/completions | Optimize known internals between observations. | Never silently defer unknown callbacks or require plugins to send new notifications. |
| Multiple channels | Parallel evaluation of demonstrably independent work. | Preserve callback/frontend order and shared state; account for synchronization. |
| Termination/reporting | Reduce formatting and repeated setup across separate runs. | Separate throughput improvement from acceleration of the simulated controller. |

These are opportunity sites, not new measured wins. Optimizing a stage that occupies only a small fraction of runtime cannot produce a large overall gain. Dense occupancy alone also does not prove that scheduler work dominates after the existing improvements.

## The research directions I would pursue

### 1 A proof backed compiler for busy scheduler work

The goal is to derive a small specialized region from ordinary scheduler and handler code, together with a checkable explanation of what was removed. The first transformation is the Lean-proved dominance rule; the second is paired lookup reuse. Existing plugin entry points remain unchanged. Known code can be analyzed transitively; unknown dispatch, mutation, exception or binding uncertainty ends the specialized interval and retains original execution.

The hard part is connecting the proof to real memory and calls, and making recognition cheaper than the work removed. A policy name, standard name, public function-pointer comparison or hand-written purity list is not enough. Earlier experiments already found wrapper effects and symbol interposition pitfalls. Another source-text recognizer would not resolve them.

A bounded first result would be one compiler-resolved readiness slice, applied to both original policies, that accepts the stock implementation and refuses counter, exception, input-mutation and interposition controls. Only after an actual certified rewrite exists should we spend cluster time. The payoff would be generalization of an already useful dense-traffic optimization without asking extension authors to maintain notifications.

Translation validation provides relevant foundations, not an off-the-shelf solution. [Alive2](https://github.com/AliveToolkit/alive2) validates LLVM transformations but explicitly does not support interprocedural transformations. The September 2026 [Trivet preprint](https://cs.uwaterloo.ca/~cnsun/public/preprint/trivet/trivet.pdf) combines Lean with structured proof generation; its current scope covers integer transformations and restricted loops, leaving memory operations to future work. That limitation is directly relevant to our pointer-rich scheduler. No claim of first-ever proof-guided optimization is justified here.

### 2 Jointly choose what to compute and how to represent it

Representatives, demand-driven timing and contiguous batched queries should be considered together. Reducing the number of contenders can make a wide vectorized scan unnecessary; packing every request may cost more than querying a few representatives. Conversely, a very dense queue spread over many banks might favor a compact array of candidates and a stable reduction.

A possible contribution is an optimizer that chooses among exact query plans using the actual policy, topology and effect region. It would preserve global encounter order and group only requests with certified equal query behavior. Reconstruction, grouping and packing costs must be included. The existing R1+direct candidate is the comparator for FRFCFS; beating the original scan alone is insufficient.

[Equality saturation](https://arxiv.org/pdf/2004.03082) is one possible search framework: represent equivalent pure expressions and select an inexpensive form. Applying it across mutable calls requires effect boundaries, and a low operation count is not a reliable hardware cost model. A useful first experiment is a single dense invocation corpus comparing scalar retained code with a materially different packed plan, including construction costs. Stop if packing already loses before integration. This remains an unimplemented hypothesis, not a reopened R1 tuning campaign.

### 3 Compile the entire timing path only if it exposes new savings

The timing engine interprets hierarchy and rule tables on each issue. A larger residual program might combine routing, shared-history reads and sparse deadline writes, rather than generate just the arithmetic inside one rule loop. Any packed representation must materialize observable state before a plugin can inspect it, and detect supported writes automatically or fall back. Public pointer/size identity is not a valid content guard.

This direction has a strong negative prior. The previous generated target-loop experiment lost with exact guards on every tested pair; even its guard-free ablation had limited and inconsistent headroom. Repeating that experiment or adding a version counter without intercepting all writes is not progress. Reopen only with a concrete whole-path transformation that removes additional traversal or representation work and a credible compatibility argument. Then use a focused timing-engine cost gate before a full controller run.

### 4 Exact parallelism at the right boundary

Different simulated channels offer a clearer independence opportunity than different banks, which share timing and arbitration. A future design could compute independent channel transitions in parallel and commit observations in the original deterministic order. But a callback from an earlier channel may affect a later one or the frontend, so independence must be established, not inferred from addresses alone. Unknown effects require sequential execution.

This direction serves multi-channel simulations; it cannot accelerate the current single-channel benchmark through channel parallelism. Thread/barrier overhead may overwhelm short ticks. First inspect or measure the fraction of useful work in independent channel regions on a genuinely multi-channel workload. Do not submit a large scaling sweep before there is enough parallel work to amortize synchronization. Running independent simulations in parallel is easier and useful for research throughput, but is a different claim from making one simulation faster.

## What I would not run next

I would not immediately repeat DDR5/HBM presets, revive deadline caches, rerun the guarded target-loop generator, or build another periodic replay engine. Those directions already have relevant evidence. Busy-block replay was disrupted by real arrivals, membership changes and callbacks; delaying a callback that injects PRE changed its command time from 40 to 128 in a retained native witness. A safe new replay scheme needs a composed transition including those effects, not just repeated command patterns.

The next bounded cycle should connect the checked dominance theorem to a real compiler-resolved call region. If it cannot establish the effect/binding conditions, the useful result is a precise refusal and counterexample. If it can, compare the emitted program against the original, a matched manual implementation and the best retained exact candidate. This would answer a research question that more portability measurements cannot.

## Source anchors and evidence

All implementation descriptions above were checked against the named source snapshot. Relevant files, relative to the repository root:

- `python/ramulator/dram/spec.py`, `python/ramulator/codegen.py`, `python/ramulator/__init__.py`: descriptions, generation, configuration wrapper.
- `src/ramulator/python/bindings.cpp`: factory construction, tick ratios, stopping and finalization.
- `src/ramulator/frontend/impl/memory_trace/loadstore_trace.cpp`, `frontend/impl/processor/simpleO3/simpleO3.cpp`: input, drain option and CPU feedback.
- `src/ramulator/memory_system/impl/generic_dram_system.cpp`: channel mapping and controller iteration.
- `src/ramulator/controller/controller_base.cpp`, `controller/impl/generic_ddr_controller.cpp`: admission, queue lifecycle, priority and hook order.
- `src/ramulator/controller/impl/hbm_controller_base.cpp`, `hbm34_controller.cpp`: issue slots and edge/pairing restrictions.
- `src/ramulator/controller/scheduler/impl/frfcfs.cpp`, `frfcfs_rowhit.cpp`: policy comparison and eligibility. The reference FRFCFS tail is read from the pinned baseline, not its opt-in R1 replacement.
- `src/ramulator/dram/device.cpp`, `dram/node.cpp`: routing, prerequisites, timing, histories and action order.
- `research/experiments/r2_r8_interaction/timing/region.h` and `build.py`, `research/experiments/pgx_standards/build.py`: actual retained transformation and standard-specific instantiation.
- `research/results/pgx-6661/` and `research/notes/pgx-standards-result.md`: verified native evidence and its scope.

Historical negative findings were read from the full research checkpoint: r2_generated_effects_cost, r2_binding_boundary, r2_compiler_forward, r2_effect_closure, r8_comparator_derivation, r8_frfcfs_transfer, r9_generated_cost and r10_callback_effects. These remain separate from this cycle's 16 Lean results. The candidate ideas above are proposed applications; a complete novelty review and implementation are still needed.
