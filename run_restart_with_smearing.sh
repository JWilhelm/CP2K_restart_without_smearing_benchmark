#!/bin/bash
# Groups 6 and 7 of the test set on the login node: first run and atomic-guess reference with the current CP2K master,
# then the restart with smearing with the current CP2K master and with the pull request.
# Usage: H=<folder with the source trees cp2k_master, cp2k_pr_6535, their installs and cases/> TAG=<output folder> NPAR=2 ./run_restart_with_smearing.sh
# 2 MPI ranks per run, NPAR cases at a time.
module --force purge; module load DefaultModules toolchain/foss/2025b
export LD_LIBRARY_PATH=/opt/software/pc2/EB-SW/software/GMP/6.3.0-GCCcore-14.3.0/lib:$LD_LIBRARY_PATH OMP_NUM_THREADS=1 OPENBLAS_NUM_THREADS=1
run() { ( source $H/$1_install/cp2k_env; CP2K_DATA_DIR=$H/$1/data nice -n 10 mpirun --bind-to none -n 2 $H/$1_install/bin/cp2k.psmp -i $2.inp -o $2.out > $2.stdout 2>&1 ); }
one_case() {
  cd $H/issue6535_restart_without_smearing/cases/$1
  [ -f first.out ] || run cp2k_master first
  [ -f reference_atomic_guess.out ] || run cp2k_master reference_atomic_guess
  for pair in cp2k_master:current_master cp2k_pr_6535:$TAG; do
    tree=${pair%%:*}; folder=${pair##*:}; mkdir -p $folder
    [ -f $folder/restart_diag.out ] && continue
    [ $tree = cp2k_pr_6535 ] && [ -n "$ONLY_MASTER" ] && continue
    cp restart_diag.inp first-RESTART.wfn $folder/; ( cd $folder; run $tree restart_diag; rm -f first-RESTART.wfn *-RESTART.wfn* )
  done
}
export -f run one_case; export H TAG ONLY_MASTER
ls -d $H/issue6535_restart_without_smearing/cases/*_uks_anion_to_neutral_smearing $H/issue6535_restart_without_smearing/cases/*_smearing_fewer_added_mos | xargs -n1 basename | xargs -P ${NPAR:-2} -I{} bash -c "one_case {}"
echo CLAUDE_SMEARING_RESTARTS_DONE $TAG
