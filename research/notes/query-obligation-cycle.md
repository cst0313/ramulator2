# Real timing-query obligation: bounded refusal result

8 December 2026, Europe/Zurich. Question: can compiler-resolved effects and dependencies connect `ready_dominates` to useful omission in both real scheduler contexts without policy-name matching or a purity whitelist? Prediction: the value rule is easy; binding, live memory and termination are decisive. **Decision: refuse whole-call omission; no generated candidate and no performance experiment.** The required positive production certificate was not obtained. This is a useful failed obligation, not a completed automatic optimization or a publishable acceleration result by itself.

## Preservation and run provenance

Run entry closed at 06:55 Zurich on 8 December 2026. Question, prediction, parent, actual configurations, evidence, limitations, decision and next action are recorded below.

Started clean on `research/codex-next`, offline parent `5a1c79d`. Live headquarters, ledger and journal were accessible and read. No private Page links are included here. During initial inspection, another publication operation advanced the remote: the attempted atomic push of the offline hashes was rejected without changing refs. Fetch/readback established identical trees for `e3b7ee5`/`b2e8677`, `c179e25`/`059f2a3`, and `5a1c79d`/`6fdced1`. Published strategy then advanced to `c5a7633` with its publication record. Merge `0525697` preserves both histories and resolves the README conflict in favor of the newer publication account. Main is unchanged. The imported handoff bundle is `publication-and-results.bundle`; the older name in historical instructions is superseded.

Complete source bundles, not build directories, were transferred to a unique cluster workspace. Source attempt `066cbf8` ran as Slurm 6662; corrected source `6749a0c` ran as Slurm 6663 in a second fresh checkout after 6662 ended. Both allocations used partition `main`, account `pgx`, one node, two CPUs, 4 GiB, ten-minute limit. These were compiler/semantic jobs, not timing jobs; elapsed allocation time is not a simulation measurement. `squeue` was empty before work and after completion. Existing lock files were present but `lslocks` showed none held. Each attempt acquired only its own workspace `cycle.lock`. Previous builds/results were retained.

GCC 13.3.0, native Arm Linux, C++20, `-O2 -fPIC -fsemantic-interposition`; no `-fno-semantic-interposition`, hidden-symbol rewrite, purity annotation or production source edit. The existing fmt headers were read without modification. Python-header workaround remains `RAMULATOR_PYTHON_INCLUDE_DIR` mapped to CMake `Python_INCLUDE_DIR`; the existing extracted Python 3.12 headers were located and preserved, but this probe needs no Python extension build.

Actual entry commands inside each checkout:

```sh
sbatch research/experiments/query_obligation/job.sbatch
python3 research/experiments/query_obligation/run.py --output evidence-$SLURM_JOB_ID --fmt-include "$VENDOR/fmt/include"
```

The saved `commands.json` contains every compiler, symbol/disassembly and native probe invocation with paths normalized to `${WORKSPACE}` and `${VENDOR}`. Full unmodified paths, dumps, object files and binaries remain in the private raw archive. Job 6662 failed after all five translation units compiled because `nm` exposed both the exported query and GCC's `.localalias`; the exact failure and both symbols are preserved. Selecting globals with `nm -g --defined-only` fixes extraction, not simulator behavior. Job 6663 completed exit 0; all twelve native invocations passed their observation assertions.

## What the actual compiler resolves

The probe compiles the real `frfcfs.cpp`, `frfcfs_rowhit.cpp`, `controller_base.cpp`, `device.cpp` and `node.cpp`. GIMPLE headers carry mangled symbols, declaration IDs and call graph IDs. Saved slices contain the two complete `get_best_request` functions and three timing wrappers/bodies. Source SHA256 values bind the inspected files. This is compiler output from real translation units, not a reconstructed timing function or source-token comparator recognizer.

Both challenger sites call `ControllerBase::check_timing`. Its GIMPLE reads the controller clock and passes the device subobject to `DRAMDevice::check_timing`, which loads the root and calls `DRAMNode::check_timing`. The node's optimized body reads the deadline-vector storage and selected deadline, level, address-vector storage and next-level index, child-vector endpoints, and child pointers. It implements wildcard short-circuit traversal, a tail-recursion loop and a remaining recursive call through GCC's local alias. **The recursive call is locally bound in this build; the device-to-node entry remains public and preemptible.** Do not report all recursive edges as interposable.

GCC's actual IPA result is `Function found to be looping pure` and `Declaration updated to be looping pure` for the node query. This is more precise than a generic unknown-callee diagnosis: compiler analysis recognizes read-only behavior while retaining a possible nontermination obligation. The emitted device wrapper still crosses the public node symbol. Source purity and external call binding are separate obligations. We did not implement a general effect analyzer, trusted extractor, termination proof or translation validator; the bounded collector exposes the compiler facts and records the failed gate. Its unconditional REFUSE decision is not evidence that a classifier distinguishes arbitrary safe and unsafe functions.

The added evidence over the parked visibility experiments is the resolved scheduling-query chain, its concrete memory footprint, the **looping-pure** compiler result and local recursion binding, tied to a native counterexample at the real device/node boundary. The interposition witness corroborates an already known boundary; it is not a new algorithm or reason to reopen stock compiler visibility sweeps. No policy-name matcher or purity whitelist is used to authorize a rewrite; no rewrite is authorized at all.

## Failed obligation and complete changed observations

The native executable links the actual unmodified device/node objects into a shared library and constructs a valid one-command leaf with address vector `{0,0}`. A diagnostic comparison uses ready incumbent arrival 1 and challenger arrival 2. It compares original query execution with an explicitly unsafe omission. This small comparison is a witness harness, **not a transformed scheduler**. The other real scheduler/controller translation units are compiled for evidence, not linked into this executable.

| Control | Original query observation | Unsafe omission | Outcome |
| --- | --- | --- | --- |
| Stock | Winner 0, no effect, arrival 1, cookie 0 | Same complete observation | Positive finite semantic control only; certificate still refused |
| Counter | Counter 1 and ordered effect event, winner 0 | Counter 0, event absent | Refuse |
| Exception | Effect event followed by `query exception`; no winner event | Winner event, no exception | Refuse |
| Arrival mutation | Incumbent arrival becomes 3; winner 1 | Arrival 1; winner 0 | Refuse |
| Opaque mutation | Externally called observer sets cookie 41 | Cookie 0 | Refuse |
| Interposition | Preloaded actual node method records effect | Effect disappears | Refuse |

Every run reports `public_identity_equal 1`, including every preloaded control. The bridge's address of the compiler-emitted public symbol and `dlsym(RTLD_DEFAULT, symbol)` resolve to the same replacement. Equality says nothing about correspondence to the analyzed body. This probe uses the GNU/ELF C++ ABI and POSIX dynamic loading; it is not a portable C++ function-pointer theorem. The opaque case is a native external-observer mutation, not a full scheduling-filter mutation test. All five negative controls use preemption at the node entry; they are not independent wrapper/filter integration tests. Full ordered text observations and final touched state are saved, rather than callback digests. No general runtime fallback was generated or tested: production executes its original source unchanged.

## C++ / Lean correspondence still required

1. Bind **every executed edge** to the analyzed body or conservatively retain the original call. A local node recursion alias does not bind the public device entry. Hashes identify inspected input bytes; they do not establish runtime resolution. Public address equality is explicitly insufficient.
2. Establish valid object lifetimes, command and child index bounds, initialized fields, vector storage validity, representable `m_level + 1`, and stable ownership during the query. The source loads `addr_vec[m_level + 1]` before testing whether the node is a leaf. A proposed leaf abstraction must retain this precondition; claiming that a leaf needs no next-level address element would miss a real source obligation.
3. Establish a finite well-founded traversal for all admitted topology states and the relevant exception contract. Constructor intent alone is not a maintained invariant for publicly mutable nodes. We did not execute malformed ownership/cyclic examples and do not use undefined behavior as a counterexample.
4. Establish stable comparison operands over the omitted region, single-threaded/race-free access and absence of unmodeled volatile, atomic, synchronization or asynchronous effects. A const address reference does not prevent mutation through other aliases. No cross-cycle reuse is justified.
5. Validate the actual comparison tail against `ready_dominates`/`omit_if_effect_free`, preserving strict arrival comparison and incumbent ties. Keep prerequisite and `req.command` writes, FRFCFS observation/filter order, RowHit's two-pass publication and preemption checks, and active/priority/RW/plugin sequencing. Do not precompute eligibility across effectful filters. None of these production statements changed in this cycle.

The Lean files were read; the previous 16-lemma check was not rerun and is not a proof of these binaries. The stock positive **certificate** and two real generated scheduler functions remain missing, so the 160-run design is not eligible. Exact historical R1+direct was not restored: `r2_native_bank_summary` is absent from this public checkout. No summary-mode2 substitute was built. This matters only after certification succeeds.

## Closest prior art and ranked research table

Conditional computation omission is established prior art. Bodik and Gupta's [PLDI 1997 paper](https://www.cs.ucr.edu/~gupta/research/Publications/Comp/pldi97b.ps), *Partial Dead Code Elimination using Slicing Transformations*, is the closest algorithmic comparison. This cycle could not render that PostScript through the web tool; the earlier live journal records reading it via ps2pdf, and the [author's project page](https://www.cs.ucr.edu/~gupta/research/Projects/embed.html) confirms the path-sensitive work. Do not imply a fresh complete-paper reading or novelty proof.

[Weiser's program slicing](https://userweb.cs.txstate.edu/~rp31/papersSQ/WeiserSlicing.pdf) preserves a selected behavioral criterion; for our use, effects and exceptional/control behavior must be roots alongside the winning request. [Jones, Gomard and Sestoft](https://raspi.itu.dk/people/sestoft/pebook/preface.html) describe residual programs specialized to known inputs, including hardware simulation. The [LLVM Attributor source documentation](https://llvm.org/doxygen/Attributor_8h_source.html) already supplies interprocedural fixpoint attribute deduction. [LLVM's language reference](https://llvm.org/docs/LangRef.html) distinguishes memory effects, progress/return properties and runtime preemption. Our prospective contribution must be a useful simulator-specific correspondence and compatibility mechanism, not these existing ideas. GCC, not LLVM, executed this cycle.

| Rank / mechanism | Closest prior art | Exactness obligation | Bottleneck | Discriminating experiment | Kill condition |
| --- | --- | --- | --- | --- | --- |
| 1. Bound real-query omission (only mechanism investigated) | Partial DCE; attribute inference | Real binding, total read-only query, stable guard, scheduler correspondence | Looping-pure body plus preemptible boundary | This compiler slice + native controls; next requires an actual binding/termination certificate | No stock acceptance without weakening extension behavior; stop before timing (current result) |
| 2. Effect-preserving return-value slicing (not implemented) | Program slicing; partial DCE | Retain all effect/control dependencies, exceptions and divergence | Result-dependent logging and opaque alias effects can retain entire query | On the same slice, show an independent return cone removable while full effect trace remains equal | Full cone stays live or residual cost exceeds saved work |
| 3. Configured query residualization (not investigated) | Partial evaluation | Valid specialization inputs, mutation guards and fallback | Metadata/topology mutation and guard maintenance | Freeze generator, validate one held-out configuration and charge guards | Per-policy manual exceptions or no coverage after guards |

Only rank 1 was explored. Rank 2 is a possible later extension and does not weaken this cycle's whole-call refusal gate. Current native speed rankings remain unchanged. No unchanged DDR5/HBM portability run, broad framework, new Lean theorem or claim of novelty.

## Evidence and next action

Public compiler slices, inference excerpt, symbol/disassembly records, full witness observations, source/command manifests and failed-attempt log are in `research/results/query-obligation-6663/`. `collect.py` reproducibly selects these from the raw archive, normalizing only account-specific paths. Raw archive SHA256: `fd4fb249f110af217b821206f7676f01506a5e0c2bc99961b96f771107a89322`. The ignored local checkpoint directory retains the archive with binaries and full dumps. Complete Git history is bundled separately; no private archive is committed.

The saved job6661 data was also read and independently recomputed: 300 samples, 60 complete five-arm blocks; dense process medians DDR5 1.214911/1.214982, HBM3 1.303685/1.297240, HBM4 1.294078/1.287129 for read128/mixed512. These are old measurements, not new speedups; prior uncertainty and callback-digest limitations stand.

Next action: design one explicit certificate for the **public entry binding and well-founded live tree**, then test unchanged extension semantics before attempting a scheduler rewrite. If that contract cannot be established without unsupported assumptions or costly per-query validation, retire whole-call omission as the automatic contribution and evaluate rank 2 separately. Do not rerun this probe or submit the 160 timings unchanged. Recurring research remains paused.
