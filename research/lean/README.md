# What the Lean check establishes

8 December 2026, Europe/Zurich. User-directed formalization from native research parent e3b7ee5cf2576e630be4d0b1e3f2185aff9de3b6, baseline c6c7a5de0cef35935d6fad7369e6271406798865. No simulator code changed and no new performance measurements ran.

Run with the pinned Lean toolchain (stdlib only, no Mathlib):

```bash
cd research/lean
python3 check.py --lean /absolute/path/to/lean-4.19.0/bin/lean
```

If elan is already installed, `python3 check.py` uses this directory's lean-toolchain. The checker requires Lean 4.19.0, runs Rules.lean, and checks the axiom report for all 16 theorems. It refuses any dependency beyond propext, Classical.choice and Quot.sound. No added axiom, sorry or native_decide proof is used. These are Lean's standard logical axioms, not assumptions that Ramulator handlers are pure. Scope assumptions appear as theorem parameters or as explicit model boundaries.

The executed command here was `python3 check.py --lean /workspace/scratch/6cc2ef96f604/toolchains/lean-4.19.0-linux/bin/lean`. Lean reports commit6caaee842e94, x86_64 Release. Official release archive URL: https://github.com/leanprover/lean4/releases/download/v4.19.0/lean-4.19.0-linux.tar.zst. Downloaded archive SHA256: 6fe3ce97a58f44e2b3567d455b994eacec5bfe9ae7774f2a573444480ba813fe. Executable SHA256: 92c3d35b5bfaa5e0fea413a775d504cf46cd95e1345df61c2274f76779e7e023. These hashes record retrieved bytes; they are not a separate publisher signature check.

## Proof inventory

| Theorem | Actual scope |
| --- | --- |
| ready_dominates | A ready incumbent with no-later arrival wins against either challenger readiness value. |
| stable_tie | Equal readiness and equal arrival retain the incumbent. |
| representative_dominates | Local comparison: an earlier/equal incumbent representative beats an equal-readiness member. Not full grouping correctness. |
| step_eq, scan_eq | Guarded step and original step agree; induction extends this to arbitrary finite queues and initial candidate states, for a fixed pure query. |
| eligible_scan_eq | The result also holds after any unchanged eligibility mask. It does not prove that effectful filters may be moved into a separate prepass. |
| omit_if_effect_free | Stateful/exception-aware omission is valid when the query returns normally with exactly the same state, plus the value guard. |
| counter_effect_breaks_omission, exception_breaks_omission | Returning the same winner is insufficient to preserve a counter or an exception. |
| swapped_tie_changes_winner | Reordering equal-arrival representatives can change request identity. |
| unequal_readiness_breaks_representative | Collapsing requests of unequal readiness is unsound. The model deliberately does not assert that bank+command implies equal readiness. |
| arrival_mutation_breaks_guard | A guard computed before a query can become invalid if the query changes a comparison input. |
| lookup_forwarding, old_state_is_not_live_state | Stable lookup permits reusing the address while reading current state; it does not permit reusing old state. This is an elementary substitution lemma, not a proof of C++ pointer safety. |
| max_deadline, shared_prefix | Pure same-snapshot deadline conjunction and Boolean-prefix factoring. No cross-cycle cache or wildcard traversal proof. |

## The unresolved bridge to C++

Rules.lean was written by hand after inspecting the two scheduler comparison tails. It is not extracted from C++, does not model the C++ memory model, and is not a certificate for the compiled shared library. scan_eq assumes a fixed pure query and an already-established eligible sequence; actual mutable request fields, filter calls and req.command publication must retain their ordering. Calling choose with abstract values does not model reference aliasing during the call.

The C++ correspondence needs: defined arithmetic/indexing and valid tree structure; unchanged eligible order; identical published commands and row-hit protection; a total, nonthrowing timing query without observable effects; stable comparison inputs; correct symbol binding including wrappers and transitive callees. Int preserves signed arrival comparison order for representable C++ values, but is not a proof of overflow safety elsewhere. The stateful theorem requires whole modeled-state equality, stronger than some possible observational equivalences. Divergence and asynchronous mutation are outside this model.

The grouping lemma assumes the representative is already the incumbent; a complete R1 proof still needs class coverage, equal readiness/prerequisite behavior, globally stable encounter order, side-effect preservation and maintained-index invariants. No claim of at most two contenders per bank is generalized to DDR5/HBM here.

## Question and decision

Prediction: the value/scan theorem will hold for arbitrary queues, while unconditional call deletion will fail on effects. The final kernel check confirms both. Decision: **promote the abstract dominance lemma; evolve the proof-backed specialization research direction; leave automatic C++ omission unapproved and native performance rankings unchanged.**

The first proof attempt failed on two missing Except decidability instances and use of Lean's reserved word prefix; its log is retained as proof-attempt-1.log. Counterexamples were changed to simplification proofs and the identifier renamed. The final proof.log and verification.json are authoritative. The added arrival-mutation theorem was checked afterward. Initial errors did not indicate a simulator semantic failure.
