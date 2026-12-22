#!/bin/bash
# Issue 6535 test set on the login node: for every case folder the first run (once, with the CP2K tree SMEAR_TREE),
# then the restarts (restart_ot, restart_diag) or the single run (projection, check) with the CP2K tree <T>, outputs in <case>/<TAG>/.
# Usage: T=<source tree> TAG=<name> NPAR=4 nohup ./run_cases.sh &   (each run: 2 MPI ranks x 1 thread)
set -o pipefail
module --force purge; module load DefaultModules toolchain/foss/2025b
H=/path/to
GMP=/opt/software/pc2/EB-SW/software/GMP/6.3.0-GCCcore-14.3.0/lib; export LD_LIBRARY_PATH=$GMP:$LD_LIBRARY_PATH
I=${I:-${T}_install}
SMEAR_TREE=${SMEAR_TREE:-$H/cp2k_master}
export OMP_NUM_THREADS=1 OPENBLAS_NUM_THREADS=1
one_case() {
  c=$1; cd $H/issue6535_restart_without_smearing/cases/$c
  if [ ! -f first-RESTART.wfn ]; then
    ( source ${SMEAR_TREE}_install/cp2k_env; CP2K_DATA_DIR=$SMEAR_TREE/data nice -n 10 mpirun --bind-to none -n 2 ${SMEAR_TREE}_install/bin/cp2k.psmp -i first.inp -o first.out > first.stdout 2>&1 )
  fi
  mkdir -p $TAG; cd $TAG
  for m in restart_ot restart_diag projection check; do
    [ -f ../$m.inp ] || continue
    [ -f $m.out ] && continue
    cp ../$m.inp ../first-RESTART.wfn .; [ -f ../first-RESTART.rtpwfn ] && cp ../first-RESTART.rtpwfn .
    ( source $I/cp2k_env; CP2K_DATA_DIR=$T/data nice -n 10 mpirun --bind-to none -n 2 $I/bin/cp2k.psmp -i $m.inp -o $m.out > $m.stdout 2>&1 )
    rm -f first-RESTART.* *-RESTART.wfn* *.rtpwfn*
  done
}
export -f one_case; export H SMEAR_TREE T TAG GMP I
ls $H/issue6535_restart_without_smearing/cases | grep "${ONLY:-.}" | xargs -P ${NPAR:-4} -I{} bash -c "one_case {}"
echo CLAUDE_CASES_DONE $TAG
