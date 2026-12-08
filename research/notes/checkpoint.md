> Later 8 December correction: Jeffrey pushed the research branch successfully, and its harness was read back from GitHub. The integration permission failure below is historical; it did not prevent the user from publishing. New job6661 result notes are committed separately and their publication is pending.

# Git checkpoint — 8 December 2026

The publishable snapshot is committed on `research/pgx-ddr5-hbm-public`.
The intended remote destination is the existing `cst0313/ramulator2` fork,
on the separate branch `research/pgx-ddr5-hbm`; main remains unchanged.

Publication is currently blocked. The GitHub integration reads this repository
but rejects Git object creation with HTTP403, “Resource not accessible by
integration.” The user has repository write permissions, but that does not
give the integration equivalent access. The available Git CLI and cloud browser
are not signed in. No branch or commit has been uploaded in this session.

The portable bundle preserves the actual baseline commit and all descendant
snapshot commits. The native checkout is shallow at baseline
`c6c7a5de0cef35935d6fad7369e6271406798865`: it contains the complete source tree,
but not earlier upstream history. A plain standalone bundle clone fails because
Git does not carry the shallow-boundary file in a bundle. The supplied
`restore_git_bundle.py` restores it offline into a new directory and verifies
Git object consistency. Alternatively, clone the existing GitHub fork first,
then fetch the bundle into that clone, which already has upstream history.

The separate private research-history checkpoint retains the research branches
and earlier negative experiments. It is not the public snapshot and should not
be pushed wholesale merely to publish this experiment. The complete new local
semantic logs are preserved separately. No new Arm timing result is claimed.
