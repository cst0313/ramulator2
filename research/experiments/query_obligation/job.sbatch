#!/usr/bin/env bash
#SBATCH --job-name=query-obligation
#SBATCH --partition=main
#SBATCH --account=pgx
#SBATCH --nodes=1
#SBATCH --ntasks=1
#SBATCH --cpus-per-task=2
#SBATCH --mem=4G
#SBATCH --time=00:10:00
#SBATCH --output=query-obligation-%j.log
set -euo pipefail
cd "${SLURM_SUBMIT_DIR:?}"
exec 9>"$PWD/cycle.lock"
flock -n 9
python3 research/experiments/query_obligation/run.py \
  --output "evidence-$SLURM_JOB_ID" \
  --fmt-include "$HOME/ramulator-pgx-retry-PEsmOB/ramulator-pgx/vendor/fmt/include"
