# GitHub publication record

8 December 2026, Europe/Zurich. Installing the ChatGPT Codex Connector restored repository write access. The earlier 403 blocker in dated notes and the initial publishing step in codex-next-cycle.md are superseded by this record.

The GitHub API created new commit identities because commit metadata and parent identities differ from the offline history. Complete Git tree hashes were checked for equality; source, proof and result contents at the three mapped snapshots are identical. Original commits and bundles remain preserved. No simulator source changes or new benchmarks accompanied publication.

| Snapshot | Offline commit | Published commit | Verified identical tree |
| --- | --- | --- | --- |
| Job6661 verified results | e3b7ee5cf2576e630be4d0b1e3f2185aff9de3b6 | b2e86771c036c68bc99578f8780d59ec95a16ce5 | d848e2a9d78a52eb926768f207c383a6a38ba19c |
| Lean rules and walkthrough | c179e256944facb8abb0c004ba2187c88d43b464 | 059f2a37681babe468c842e1e706e2e469ece7ed | 70417352bb640935f71f56df3d23541d3a5f7aaa |
| Publication strategy | 5a1c79dfc5769e088025641e61da66c995233adf | 6fdced1810e115b7bfe2974f107291ff9f3c5e10 | ca2871af6e68139ece1357cd40d5b047315b20f8 |

Published branches: research/pgx-ddr5-hbm, research/lean-rules and research/publication-strategy. The publication branch additionally contains this record and a corrected research README. Main was not changed. The existing results branch advanced normally from79a7b90; no force update was used.

## Continue from GitHub

Use a fresh directory:

```bash
git clone --branch research/publication-strategy https://github.com/cst0313/ramulator2.git ramulator-next
cd ramulator-next
codex --search
```

Read this record before research/notes/codex-next-cycle.md. Its old push commands used offline commit identities. They are historical, not instructions to overwrite current refs. If continuing an existing bundle-based checkout, preserve it and use a new worktree or clone based on the published branch; do not force-push the old history.

Next question remains one real compiler-resolved query transformation with positive and refusal controls before conditional Arm performance measurements. The 16 Lean results concern an abstract model; no C++ or binary equivalence is established. Existing job6661 results remain scoped; the publication target is not an established novelty claim.
