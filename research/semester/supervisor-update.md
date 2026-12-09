# Draft supervisor update

I reproduced the archived Arm analysis and organized the semester report
around work that recurs inside busy scheduling cycles. The retained RowHit
combination's dense whole-process gains are 1.215–1.304× over baseline and
1.038–1.074× over the faster single shortcut in each paired round across DDR5,
HBM3 and HBM4. The figures show the five rounds from one allocation and
distinguish simulation time, process time and audit operation counts.

The new result is a limit on effect-preserving readiness slicing. If a later
effect depends on a short-circuit readiness prefix, every independent Boolean
through the last possible effect is required in the worst case. A certified
pure, terminating suffix can be removed when the final result is dead. The
finite model corroborates this in 37,448 assignments. Job 6663's public-entry
binding and live-tree obligations still prevent a transparent rewrite of the
existing binaries, so I parked that route without a performance run.

The next test is whether one explicitly bound readiness/effect split can keep
independent entry effects while eliminating a real traversal and preserving
fallback for result-dependent, throwing and opaque controls. A source/IR and
semantic gate precedes any timing. The draft, model, plotting code, figures
and claim-to-evidence table are linked from [the report](article.md).
