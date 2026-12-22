#!/bin/bash
# Lets CP2K parse every input of the restart matrix (cp2k -c), without running them.
# Usage: M=<folder with cases_restart_matrix> ENV=<file> ./check_restart_matrix_syntax.sh
TAG=current_master; export TAG
source $ENV
export OMP_NUM_THREADS=1 MASTER_BIN MASTER_DATA
check() {
  out=$(cd $(dirname $1) && CP2K_DATA_DIR=$MASTER_DATA nice -n 10 $MASTER_BIN -c $(basename $1) 2>&1)
  echo "$out" | grep -q SUCCESS || echo "SYNTAX $1: $(echo "$out" | grep -a -A4 'ABORT\|rror' | tr -s ' *\n' ' ' | cut -c1-260)"
}
export -f check
cd $M/cases_restart_matrix
ls */*.inp references/*/*.inp | xargs -P ${NPAR:-4} -I{} bash -c "check {}"
echo CLAUDE_SYNTAX_CHECK_DONE
