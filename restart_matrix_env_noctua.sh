# Noctua 2: environment of the restart matrix (see run_restart_matrix.sh)
H=/path/to
module --force purge > /dev/null 2>&1; module load DefaultModules toolchain/foss/2025b > /dev/null 2>&1
export LD_LIBRARY_PATH=/opt/software/pc2/EB-SW/software/GMP/6.3.0-GCCcore-14.3.0/lib:$LD_LIBRARY_PATH
source $H/cp2k_master_install/cp2k_env > /dev/null 2>&1
MASTER_BIN=$H/cp2k_master_install/bin/cp2k.psmp
MASTER_DATA=$H/cp2k_master/data
MASTER_LIB=$H/cp2k_master_install/lib
if [ "$TAG" = current_master ]; then
  BIN=$MASTER_BIN; LIB=$MASTER_LIB
else  # frozen copy of the binary and library of that version of the pull request
  BIN=$M/$TAG/bin/cp2k.psmp; LIB=$M/$TAG/lib
fi
DATA=$MASTER_DATA
LAUNCH=${LAUNCH_IN_JOB:-"mpirun --bind-to none -n 2"}  # login node: mpirun; Slurm job: srun step
