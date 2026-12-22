#!/bin/bash
# Noctua 2: the whole restart matrix on one node, 60 runs with 2 MPI ranks each at the same time.
# Submit: TAGS="current_master pull_request_<version>" sbatch --export=ALL restart_matrix_farm_noctua.sbatch
#SBATCH -N 1
#SBATCH --exclusive
#SBATCH --ntasks-per-node=128
#SBATCH --cpus-per-task=1
#SBATCH -p normal
#SBATCH -t 03:00:00
#SBATCH -J restart_matrix
#SBATCH -o restart_matrix_farm_%j.log
export M=/path/to/restart_matrix
export ENV=$M/restart_matrix_env_noctua.sh
export LAUNCH_IN_JOB="srun --exact -N 1 -n 2 -c 1 --mem-per-cpu=1875M"
cd $M
TAG=current_master NPAR=60 STAGES="first references" ./run_restart_matrix.sh
for tag in $TAGS; do
  TAG=$tag NPAR=$((60 / $(echo $TAGS | wc -w))) STAGES=restarts ./run_restart_matrix.sh &
done
wait
# restarts whose first run was still running in another process when the stage above passed them
for tag in $TAGS; do
  TAG=$tag NPAR=30 STAGES=restarts ./run_restart_matrix.sh
done
echo "CLAUDE_FARM_DONE $(date '+%F %T')"
