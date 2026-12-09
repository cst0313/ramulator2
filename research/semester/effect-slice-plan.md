# Predeclared effect-preserving slice test

9 December 2026, Europe/Zurich. Source parent `dcfee51`. The fork refs and
the headquarters, ledger and journal were reconciled before this checkpoint.

**Question.** When a ready incumbent makes the challenger Boolean dead,
can a slice of Ramulator's ordered short-circuit readiness query retain
observable effects and still remove a part of the traversal?

**Hypothesis.** In an inlined, finite wildcard region with explicit opaque
effects and a certified terminating, valid-memory, pure suffix, only the
prefix through the last potentially observable operation must be evaluated.
Earlier Boolean results may control whether later effects occur. An
opaque public entry, an effect after the traversal that consumes its result,
or unproved validity or progress can prevent the saving.

**Prediction.** With the outer return ignored, deleting a pure prefix changes
the observation when it masks a later emit or exception. Retaining the
ordered prefix and dropping a certified pure suffix preserves the full
ordered observation and exit status. For a two-child wildcard, moving the
last possible effect from child one to child two changes worst-case removable
child visits from one to zero. A result-dependent terminal observer can
distinguish the original returns. A possible non-return in a skipped suffix
changes exit status.

**Discriminator.** Derive the minimal worst-case prefix for independent
opaque child gates and check it in a deterministic finite model. Exhaustively
vary Boolean, emit, throw and abstract non-return outcomes, and place the
observable child at different positions. Keep explicit counterexamples.
Map every model premise to the resolved compiler chain and the C++ source.

**Rejection and decision.** Reject the rule if a scoped case differs in
ordered observations or exit status, or if the worst-case lower bound fails.
Even with a valid rule, park transparent application to these unmodified
binaries if the source/IR offers no certified separation between observable
work and dispensable traversal under the existing public-binding, lifetime,
and termination contract. Treat a separate explicit effect boundary as a
prospective design. Compare it with partial dead-code elimination and slicing
before making a novelty claim.

**Execution order.** Reconcile and record this plan, derive and check the
model, analyze archived measurements, then validate and checkpoint the
report and figures. This cycle changes no simulator source, makes no cluster
submission and runs no performance benchmark.
