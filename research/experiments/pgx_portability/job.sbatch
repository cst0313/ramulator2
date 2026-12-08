#!/usr/bin/env bash
#SBATCH --job-name=ramulator-arm
#SBATCH --nodes=1
#SBATCH --ntasks=1
#SBATCH --cpus-per-task=4
#SBATCH --mem=8G
#SBATCH --time=01:00:00
#SBATCH --exclusive
#SBATCH --output=ramulator-arm-%j.log
set -euo pipefail
cd "${SLURM_SUBMIT_DIR:?}"
test "$(uname -m)" = aarch64 || { echo 'Expected an Arm compute node'; exit 2; }
exec 9>.benchmark.lock
flock -n 9 || { echo 'Another job holds this bundle lock'; exit 3; }
export OMP_NUM_THREADS=1
"${PYTHON:-python3}" -c 'import yaml; import sys; assert sys.version_info >= (3,10)'
"${PYTHON:-python3}" build.py
"${PYTHON:-python3}" run.py
