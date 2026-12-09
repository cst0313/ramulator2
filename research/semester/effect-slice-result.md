# When a dead readiness result still requires the query

Decision on 9 December 2026, Europe/Zurich. **Park transparent effect-preserving
slicing of the current public query and retain the whole-call refusal.**
Evolve the research toward an explicit effect boundary only if a new compatibility
test demonstrates that it applies. The [hypothesis and gate](effect-slice-plan.md)
were written before the model. This is a bounded derivation and executable model
check. No production scheduler was rewritten or timed.

## Derivation

Consider the dominated-challenger branch in which the Boolean returned by
readiness is dead. This premise requires stable arrival operands and an already
ready incumbent. Readiness in this model is an ordered conjunction of gates.
A gate returns true or false, may emit observations before returning, or may
throw or fail to return. Its successor executes only after a true return.
The criterion is the ordered effect trace and exit behavior, plus the enclosing
program's winner when the dominance premise holds.

Let `k` be the one-based index of the last potentially observable gate,
counting throw and possible non-return as observable. Set `k = 0` if none exist.
Every gate after `k` must be established to have valid reads, return normally,
leave observable state untouched and have no relevant asynchronous behavior.
Compute only the original short-circuit prefix through `k`, discarding its final
Boolean. If the prefix exits early, both executions produce the same trace and
exit in the same way. If all evaluated gates through `k` return true, the
deleted suffix terminates without an observable effect, so both executions
return normally with the same trace. The suffix's Boolean never reaches an
observer. This also explains why keeping a terminal consumer of the readiness
Boolean changes the slice.

For independent opaque gates, `k` is a tight worst-case bound on gate visits.
Choose all earlier gates to return true and gate `k` to emit. Omitting `k`
loses its observation. For each earlier gate, change only that gate to false.
The effect at `k` now disappears. A decision procedure with access to outcomes
only by evaluating the gates must distinguish the all-true prefix from each
of these alternatives, so it must evaluate each prefix gate on that execution.
If a gate is known true or its outcome is proved redundant by another predicate,
the independence premise fails and this lower bound can be weaker.

For `N` gates this gives baseline worst-case `N` and residual worst-case
`k`. If the first false or abnormal exit is at position `s` (use `N`
when all are true), the removed visits are `max(0, s-k)`. This counts gate
evaluations, excluding loop control, guard evaluation and certification costs.
On the selected path an optimization pays only if the removed work exceeds
the guard and boundary costs, plus the amortized cost of maintaining the
certificate. If the only certified effect is an independent entry operation,
the pure work may be large. With a late effect or no certified pure suffix,
the guaranteed savings can be zero at every queue size.

## Executable discriminator

The [model](check_effect_slice.py) enumerates 37,448 assignments across 62
placements with one to five gates. Each certified pure gate ranges over both
Booleans. Other gates may also emit, throw or abstractly fail to return.
All assignments agree on ordered events and status. Each shorter prefix has a
distinguishing assignment. A two-child conjunction removes at most one visit
when only its first child may have an effect and none when its second child may
have an effect. A false pure predecessor masks both an emitting and a throwing
successor. A terminal observer sees the changed Boolean. A suffix that can
fail to return gives a different status if deleted. An independent effect
before a certified pure suffix remains observable in both evaluations.
[Machine-readable placements and witnesses](effect-slice-evidence.json).

The finite check corroborates the abstract derivation and contains no C++
timings. Its non-return state is a modeled outcome. It never runs an infinite
loop or uses a malformed C++ pointer as a witness.

## Correspondence with Ramulator

| Model premise | What the inspected path establishes | Consequence |
| --- | --- | --- |
| Challenger return can be dead | Both comparison tails implement ready-first, strict arrival order. The existing Lean proof assumes a pure finite scan and stable operands. | Apply the derivation after eligibility, and preserve prerequisite writes, filters and original ties. Opaque mutation can invalidate the premise. |
| Traversal is an ordered conjunction | `DRAMNode::check_timing` short-circuits at the deadline and then recurses down one child or evaluates wildcard children left to right. The wildcard loop may still advance iterators after recursive calls stop. | Model visits count readiness evaluations and never stand for all loop instructions. Wildcards also occur on maintenance routes that do not use this dominance tail. |
| The optimizer can see an effect independently of the traversal | Job6663 resolves recursion locally, but the actual device-to-node entry is still a preemptible call. Replacement code can couple effects, result and control. The observed controller plugins are outside this stock query, so the synthetic effect placements model potential API contracts. | An opaque entry requires the original call even if its return is discarded. The model's independent entry emit is a design control, with no corresponding proven separable effect in this binary. |
| Discarded queries always complete and use valid memory | GCC reports the node as looping pure. Source loads the next address component before testing for a leaf. Live tree topology, address/command bounds, lifetimes and binding remain open. | The investigation established no certificate authorizing deletion of this suffix in the stock traversal. |
| Terminal result has no observer | The dominated comparison may ignore readiness under the stable-operand premise. Filters, extensions and the controller's final winner recheck are separate contexts. | A result-dependent observer, original exception or preemption falls outside the proposed slice. |

Source and evidence are in [the node](../../src/ramulator/dram/node.cpp),
[the device](../../src/ramulator/dram/device.cpp),
[the Lean abstraction](../lean/Rules.lean),
[Job6663's full note](../notes/query-obligation-cycle.md) and
[its compiler and witness records](../results/query-obligation-6663).

## Next discriminating experiment

Test one explicitly split readiness implementation in isolation. Preserve
the existing public path for external callers and any configuration without
the proposed contract. Use an entry observer with an event independent of
readiness on a real supported extension/binding path as the positive case.
Use an observer consuming readiness, an
opaque replacement and a throwing observer as negative cases. Require the
same ordered observations, mutation effects and exit status as the reference.
Inspect actual compiled bodies to show a residual call that keeps the
independent event while removing at least one live-tree traversal under a
real binding/validity/progress certificate. Require the original path for
each negative case. If ordinary supported extension paths always retain the
opaque call, if a positive certificate cannot be established, or if no
material traversal is removed on a representative invocation corpus, park
the design before native timing.

Only after that gate, compare against the unchanged original and retained
combined RowHit candidate. For FRFCFS, include the exact historical R1+direct
candidate if restored. Its bank-summary overlay is missing from this checkout,
so a substitute cannot answer the historical comparison. Include all guard,
fallback and maintenance costs and use independent allocations to address
between-run variation. Count accepted cases and removed visits separately from
profile time and end-to-end time.
