# Poster outline

[Print-ready portrait PDF, 24 × 36 inches](figures/semester-poster.pdf)

**Working title**

Exact acceleration inside busy DRAM scheduling cycles

| Panel | Content | Visual |
| --- | --- | --- |
| Question | Busy ticks still execute controller and extension logic. Where can exact work disappear inside a decision? | [Request lifecycle and plugin observations](architecture.md) |
| Mechanism | Keep the existing policy. Share bank lookup work and use the ready incumbent to avoid dominated timing reads under scoped conditions. | [Scheduling decision](architecture.md#scheduling-decision) with the changed checks marked |
| Native evidence | Show dense DDR5/HBM3/HBM4 pairs and the advantage over the faster individual shortcut. Label five paired rounds and one Arm allocation. | [Paired process runtimes](figures/paired-process.pdf), [ablations](figures/simulation-ablations.pdf) |
| Negative result | A false readiness gate can mask a later effect. Moving the last observable gate reduces or eliminates the removable suffix. | Two-child examples from the [model witnesses](effect-slice-evidence.json) |
| Next test | Compare one explicit effect boundary with the existing path under independent, result-dependent, throwing and opaque behavior. Timing follows the semantic gate. | [Hypothesis and stop conditions](effect-slice-result.md#next-discriminating-experiment) |

Use a short footer for source commit, the claim table, reproducibility commands
and the limits of callback digests and single-allocation inference. The effect
slice is an abstract result with a negative production applicability decision.
