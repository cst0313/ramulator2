# Codex handoff for the next bounded cycle

Continuation update, 8 December 2026: the imported bundle is `publication-and-results.bundle`. The old bundle name and initial push instructions below are historical. Read `github-publication.md` for the published commit mapping and `query-obligation-cycle.md` for the completed bounded compiler/native refusal cycle. Both offline and published histories are preserved on `research/codex-next`; no generated candidate passed the performance gate.

8 December 2026. Read the current headquarters, ledger and journal before choosing or starting work; they supersede this handoff. This is authorization for the requested bounded continuation, not a restart of the paused recurring task.

Read the current Ramulator Research Headquarters, Ramulator Experiment Ledger and Ramulator Research Run Journal in the user's project. Their private links are intentionally not embedded in this public repository handoff.

## Preserve and publish the existing results first

The published remote branch research/pgx-ddr5-hbm was read at 79a7b90eebd69fb789a60f8f5807aa35dae4b305. Verified result commit e3b7ee5cf2576e630be4d0b1e3f2185aff9de3b6 is its child. This package's research/lean-rules branch adds the Lean proof, roadmap and this handoff on top. Both are currently local checkpoints. GitHub integration uploads and a Contents API fallback returned 403 Resource not accessible by integration even after the user enabled GitHub. No remote write succeeded. Use the user's already-authenticated local Git client; do not ask for a private key or token in chat.

The package includes lean-and-results.bundle, which requires79a7b90 as its prerequisite. In an existing clone of https://github.com/cst0313/ramulator2, read git status and the current remote first. Do not reset user changes, force-push, or push upstream main. Fetch the bundle to a fresh local import branch. If the remote research branch is still79a7b90, push exactly e3b7ee5 to research/pgx-ddr5-hbm, then publish the new proof branch separately as research/lean-rules. If the remote moved, preserve its commits and reconcile in an isolated worktree before a normal fast-forward push. Verify both remote refs after pushing. Do not upload raw archives with private paths or private links; public compact timing data and notes are already in e3b7ee5.

Example commands below assume the working directory is that Git clone and the bundle path is supplied correctly. Check each exit status before the next mutation.

```bash
git status --short
git remote -v
git fetch origin
git bundle verify /absolute/path/to/lean-and-results.bundle
git fetch /absolute/path/to/lean-and-results.bundle research/lean-rules:refs/heads/import/lean-20261208
git log --oneline origin/research/pgx-ddr5-hbm..import/lean-20261208
git diff --stat origin/research/pgx-ddr5-hbm..import/lean-20261208
```

Only after inspection confirms the expected ancestry and no intervening remote changes:

```bash
git push origin e3b7ee5cf2576e630be4d0b1e3f2185aff9de3b6:refs/heads/research/pgx-ddr5-hbm
git push origin refs/heads/import/lean-20261208:refs/heads/research/lean-rules
git ls-remote origin refs/heads/research/pgx-ddr5-hbm refs/heads/research/lean-rules
```

The full historical research checkpoint contains older negative experiments not all present in the public snapshot. Obtain it from the current headquarters before reusing an older candidate. Do not reconstruct a supposedly equivalent comparator by changing its algorithm.

## Next question

Can a compiler-derived certificate connect the proved dominance guard to one real linked readiness-call region, preserving effects and binding, and emit the same optimization for both FRFCFS and FRFCFSRowHit without policy-name matching or a manual purity whitelist?

Prediction: the Boolean/order proof is straightforward (now Lean checked), but a production transformation must either certify the stock wrapper/device/node chain or explicitly refuse it. A custom typed extractor/validator is a materially different proposal from the previously parked token recognizer and stock-compiler visibility experiments. Merely re-running those experiments is not a new cycle.

Use Rules.lean and its checker as the abstract reference. The initial target should be a restricted, explicit memory/effect model for one query slice. Record all translation assumptions. Handle actual bound callees, read footprints, request aliasing, exceptions, defined indexing/arithmetic and recursion termination. Unknown constructs must reject the rewrite. Do not turn an unsupported C++ operation into an unproved axiom. A Lean proof of a hand-written model must not be relabeled a proof of the binary.

Require a real transformed function from each policy, preserving its different eligibility/prerequisite logic and stable ties. Include stock positive control and negative controls: wrapper counter, query exception, arrival mutation, opaque filter/handler mutation, and symbol interposition. Native full observations must show that refused cases execute the original calls. A pointer equality against an interposable public symbol alone is not an identity certificate. Do not disable semantic interposition or remove lifecycle hooks merely to pass.

**Stop gate:** if one real slice cannot be certified, checkpoint the minimal failed obligation and counterexample. Do not submit performance jobs or expand into a broad compiler framework to fill the cycle. A clean refusal is useful evidence.

## Conditional Arm experiment

Only if the certificate and generated implementation above exist and pass targeted semantic checks should a new performance job run. Reconcile squeue and the journal/local lock first. One exclusive Slurm allocation, serial timed programs, pinned CPU, raw paired samples, predeclared rounds. Preserve the build manifest, source/commit hashes, complete argv/config, compiler flags, actual host/CPU, loaded library paths and hashes, affinity, wall times and observations. Never benchmark on the login session outside an allocation.

Cluster access requires ETH VPN. User's local SSH command is ssh -i "$env:USERPROFILE\.ssh\safari_sparky4.normalized" -o IdentitiesOnly=yes jchang@safari-sparky4.ethz.ch from PowerShell. Use SSH auth locally; do not transfer the key. Slurm main/account pgx. Existing source clone was ~/ramulator-standards-20261208; inspect its status before use. Do not modify the completed bundle at /home/jchang/ramulator-pgx-retry-PEsmOB/ramulator-pgx, whose compile_commands contain absolute paths. Check current node/allocation state rather than assuming job 6661 is still active.

Proposed predeclared comparison, after the semantic gate:

- FRFCFSRowHit on DDR5: original; retained forwarding-only arm; retained manual forwarding+dominance combination; same forwarding context with compiler-generated dominance. These isolate generated omission against the matching manual implementation and retained lead.
- FRFCFS on DDR4: original; prior manual streaming variant; retained R1+direct; compiler-generated streaming. Restore the exact R1+direct comparator from historical experiments/r2_native_bank_summary with RAMULATOR_R1_MODE=1 and RAMULATOR_BANK_MODE=1. Summary mode2 is not the retained lead.
- For each policy: read q128, mixed q512, mixed q32, H264 q128, with the existing 32768-request input hashes and full drain. Five predetermined rounds with cyclic arm order: 2 policies × 4 arms × 4 workloads × 5 rounds = 160 timed invocations. Five rounds for four arms are only approximately position-balanced; retain ordering and report that limitation. Do not append rounds based on the answer.
- Use both native Simulation.run time and the repaired whole-process timer from job 6661. Include recognition, proof guards, fallback, maintenance and frontend/controller/drain work. Proof construction at build time should be reported separately, never hidden in a runtime claim.
- Compare full command/time records and full event records for changed observation behavior, not just callback digests. Preserve first-pass req.command writes, filter invocation order, exceptions and active/priority/RW sequencing. HBM is not needed for this first two-policy mechanism test; test HBM once a new mechanism actually warrants it.

Predeclare the decision: no semantic mismatch is acceptable. Generated/manual median time within 3% is an engineering tolerance for retaining the manual gain, not a significance claim. Promote a performance replacement only if both dense cases beat the best retained same-policy exact candidate by median>1.03× with all 5 pairs winning; otherwise report ambiguity or retain only the automatic-generalization result. Report q32/H264 regressions separately. It is acceptable for proof-backed generation to match the manual implementation without becoming a faster FRFCFS replacement.

The current native evidence remains job 6661's72 semantic invocations,162 targeted comparisons and300 timed samples. Lean adds16 abstract lemmas/counterexamples, not a new speed result. Save all failed controls and raw timings, commit or preserve an immutable patch, save a portable checkpoint, update the three Pages with fresh guarded edits and Zurich time, then clear only this run's lock/status. No messages to others, paid compute, force push or new publication beyond the user-authorized research fork.
