#!/bin/bash
# Four restarts of the test set with the pull request on 1 and 4 MPI ranks (the test set itself uses 2); outputs in <case>/<TAG>/ranks_<n>/.
# Usage: H=<folder with cp2k_pr_6535, its install and issue6535_restart_without_smearing/cases> TAG=<output folder> ./run_mpi_ranks.sh
module --force purge; module load DefaultModules toolchain/foss/2025b
export LD_LIBRARY_PATH=/opt/software/pc2/EB-SW/software/GMP/6.3.0-GCCcore-14.3.0/lib:$LD_LIBRARY_PATH OMP_NUM_THREADS=1 OPENBLAS_NUM_THREADS=1
source $H/cp2k_pr_6535_install/cp2k_env
for pair in H2O_T3000:restart_ot O2_triplet_T3000:restart_diag O2_T3000_uks_smearing_fewer_added_mos:restart_diag H2O_uks_anion_to_neutral_smearing:restart_diag; do
  case=${pair%%:*}; mode=${pair##*:}
  for ranks in 1 4; do
    folder=$H/issue6535_restart_without_smearing/cases/$case/$TAG/ranks_$ranks; mkdir -p $folder; cd $folder
    [ -f $mode.out ] && continue
    cp ../../$mode.inp ../../first-RESTART.wfn .
    CP2K_DATA_DIR=$H/cp2k_pr_6535/data nice -n 10 mpirun --bind-to none -n $ranks $H/cp2k_pr_6535_install/bin/cp2k.psmp -i $mode.inp -o $mode.out > $mode.stdout 2>&1
    rm -f first-RESTART.wfn *-RESTART.wfn*
  done
done
echo CLAUDE_RANKS_DONE
