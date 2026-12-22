#!/bin/bash
# Runs the restart matrix (cases_restart_matrix/, made by make_inputs_restart_matrix.py). Can be started again at any
# time and several times at once (login node and Slurm job): a run that has started or finished is skipped.
#   1. first runs                     cases_restart_matrix/<case>/first.out            (binary of the current CP2K master)
#   2. references from atomic guess   cases_restart_matrix/references/<system>/<restart>.out      (same binary)
#   3. restarts                       cases_restart_matrix/<case>/<TAG>/<restart>.out  (binary BIN of the version TAG)
# Usage: M=<folder with cases_restart_matrix> ENV=<file> TAG=current_master|pull_request_<version> NPAR=<runs at once>
#        [STAGES="first references restarts"] ./run_restart_matrix.sh
# ENV is a shell file that loads the modules and sets MASTER_BIN, MASTER_DATA, MASTER_LIB, BIN, DATA, LIB (binary,
# data folder and folder of libcp2k.so of the version TAG) and LAUNCH (e.g. "mpirun --bind-to none -n 2").
source $ENV
export OMP_NUM_THREADS=1 OPENBLAS_NUM_THREADS=1
C=$M/cases_restart_matrix
LIMIT=${LIMIT:-1800}  # seconds per run

run_cp2k() {  # binary, data folder, library folder, input name without .inp; in the current folder
  mkdir $4.lock 2>/dev/null || return 0
  [ -f $4.out ] && return 0
  LD_LIBRARY_PATH=$3:$LD_LIBRARY_PATH CP2K_DATA_DIR=$2 timeout $LIMIT nice -n 10 $LAUNCH $1 -i $4.inp -o $4.out > $4.stdout 2>&1
  echo "exit code $?" >> $4.stdout
  # files the run wrote besides its output; the restart files of the first run stay, the restarts read them
  [ $4 = first ] || rm -f $4-RESTART.*
  rm -f $4-1.restart* $4-1.ener $4-pos-1.xyz $4-1_*.rtpwfn* core.*
}
first_run() {
  cd $C/$1 && run_cp2k $MASTER_BIN $MASTER_DATA $MASTER_LIB first
}
reference() {  # system/restart
  cd $C/references/${1%/*} && run_cp2k $MASTER_BIN $MASTER_DATA $MASTER_LIB ${1#*/}
}
restart() {  # case/restart
  local case=${1%/*} name=${1#*/}
  grep -q "PROGRAM ENDED" $C/$case/first.out 2>/dev/null || return 0  # first run not finished yet: next call
  ls $C/$case/first-RESTART.* > /dev/null 2>&1 || return 0  # no file to restart from
  mkdir -p $C/$case/$TAG && cd $C/$case/$TAG || return 0
  [ -f $name.out ] && return 0
  for f in ../first-RESTART.*; do [ -e $f ] && ln -sf $f .; done
  cp ../$name.inp .
  run_cp2k $BIN $DATA $LIB $name
}
export -f run_cp2k first_run reference restart
export C TAG LIMIT LAUNCH MASTER_BIN MASTER_DATA MASTER_LIB BIN DATA LIB

cd $C
for stage in ${STAGES:-first references restarts}; do
  case $stage in
    first) ls | grep -v '^references$' | xargs -P ${NPAR:-2} -I{} bash -c "first_run {}" ;;
    references) (cd references && ls */*.inp | sed 's/\.inp$//') | xargs -P ${NPAR:-2} -I{} bash -c "reference {}" ;;
    restarts) ls */*.inp | grep -v '^references/' | grep -v '/first\.inp$' | sed 's/\.inp$//' \
                | xargs -P ${NPAR:-2} -I{} bash -c "restart {}" ;;
  esac
  echo "CLAUDE_STAGE_DONE $stage $TAG $(date '+%F %T')"
done
