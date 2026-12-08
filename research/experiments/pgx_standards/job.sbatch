#!/usr/bin/env bash
#SBATCH --job-name=ramulator-standards
#SBATCH --nodes=1
#SBATCH --ntasks=1
#SBATCH --cpus-per-task=4
#SBATCH --mem=8G
#SBATCH --time=01:00:00
#SBATCH --exclusive
#SBATCH --output=ramulator-standards-%j.log
set -euo pipefail
cd "${SLURM_SUBMIT_DIR:?}"
test "$(uname -m)" = aarch64
: "${RAMULATOR_BUNDLE:?Set RAMULATOR_BUNDLE to the completed job6660 bundle}"
exec 9>"$HOME/.ramulator-standards.lock"
flock -n 9 || { echo 'Another standards run holds the lock'; exit 1; }
exec 8>"$RAMULATOR_BUNDLE/.benchmark.lock"
flock -n 8 || { echo 'Original bundle is in use'; exit 1; }
export OMP_NUM_THREADS=1
work="$PWD/work-$SLURM_JOB_ID"
trap 'python3 collect.py "$work" "$SLURM_JOB_ID" || true' EXIT
python3 build.py --bundle "$RAMULATOR_BUNDLE" --work "$work"
python3 run.py --bundle "$RAMULATOR_BUNDLE" --work "$work"
