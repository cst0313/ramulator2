# Status — 2026-12-07T03:48:03+01:00

Decision: blocked on cluster access; source handoff prepared and locally validated. No cluster job submitted, no Arm run, no performance claim or branch promotion. User confirmed ETH VPN is required. This execution environment cannot share the laptop VPN and has no SSH identity/agent.

Question: does the retained DDR4 RowHit combination preserve behavior and improve wall-clock runtime on the PGX Arm node? The predicted discriminator and fixed matrix are in README.md. Research parent 2caad404a836f813c35942e92dbd1961ab983292; preparation branch research/pgx-portability-preparation. Native parent snapshot a287ed8c58654c5eb29459be2eb0c2de58af4a74, based on c6c7a5de0cef35935d6fad7369e6271406798865. Clean research/native status and absent local lock reconciled with inactive journal before isolated sparse-worktree mutation; original trees unchanged.

## Actual access attempts

`ssh -o BatchMode=yes -o ConnectTimeout=10 -o ConnectionAttempts=1 -o StrictHostKeyChecking=yes jchang@safari-sparky4.ethz.ch 'hostname; uname -m; command -v sinfo; command -v sbatch'`

Stopped locally: `Bad owner or permissions on /etc/ssh/ssh_config.d/20-systemd-ssh-proxy.conf`.

One materially different retry ignored the unusable system config while preserving strict host checking:

`ssh -F /dev/null -o BatchMode=yes -o ConnectTimeout=10 -o ConnectionAttempts=1 -o StrictHostKeyChecking=yes jchang@safari-sparky4.ethz.ch 'hostname; uname -m; command -v sinfo; command -v sbatch'`

Result: `Could not resolve hostname safari-sparky4.ethz.ch: Temporary failure in name resolution`. No remote command executed; no authentication attempted. No unchanged retries or network-policy changes.

## Local validation only

Commands from /workspace/scratch/6cc2ef96f604:

- `python -m py_compile pgx-prep/experiments/pgx_portability/build.py pgx-prep/experiments/pgx_portability/run.py pgx-prep/experiments/pgx_portability/assemble.py`
- `bash -n pgx-prep/experiments/pgx_portability/job.sbatch`
- `python pgx-prep/experiments/pgx_portability/assemble.py /workspace/scratch/6cc2ef96f604 /workspace/scratch/6cc2ef96f604/ramulator-pgx`
- `CMAKE=/workspace/scratch/6cc2ef96f604/build-tools/bin/cmake PYTHONPATH=/workspace/scratch/6cc2ef96f604/build-tools python ramulator-pgx/build.py`
- `python ramulator-pgx/run.py --validate-only`

Clean native C++20 Release rebuild plus five variant builds passed on x86-64. Six mixed-q32 semantic invocations passed (fresh baseline, instrumented combined, combined timing build, hand region, forwarding, dominance), including 54 existing targeted scheduler comparisons. Full command/address/timestamp bytes, callback digests and normalized statistics matched the fresh baseline. Loaded-library paths checked. Architecture refusal was checked on x86-64: ordinary run exits before benchmark outputs. No timed sample loop executed. Any seconds in semantic JSON are incidental instrumented execution durations, not benchmark evidence. Raw validation/build logs retained in local-validation.tar.gz.

Next action: upload the clean source archive from a VPN-connected terminal, identify the PGX Arm Slurm partition/account/constraint, submit job.sbatch, and return raw outputs. All production source mechanisms are retained unchanged; only packaging/build orchestration and the target-machine measurement harness are new. No remote output or PGX CPU model was observed. Do not attribute a measured speedup to Arm or claim completion until the target job succeeds.
