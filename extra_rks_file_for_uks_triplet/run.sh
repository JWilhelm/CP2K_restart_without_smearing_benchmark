#!/bin/bash
# H2O: spin-restricted file written with smearing, read by a spin-unrestricted triplet run; one run per binary
M=$(dirname $PWD); export M
for TAG in current_master pull_request_v10 pull_request_final; do
  mkdir -p $TAG; cd $TAG
  ln -sf ../../cases_restart_matrix/H2O__fermi_dirac_3000K__BROYDEN_MIXING__added_mos_20/first-RESTART.wfn .
  cp ../uks_triplet_ot_diis_full_all_from_rks_file.inp .
  ( export TAG; source $M/restart_matrix_env_noctua.sh; export LD_LIBRARY_PATH=$LIB:$LD_LIBRARY_PATH CP2K_DATA_DIR=$DATA OMP_NUM_THREADS=1 OPENBLAS_NUM_THREADS=1
    timeout 600 nice -n 10 mpirun --bind-to none -n 2 $BIN -i uks_triplet_ot_diis_full_all_from_rks_file.inp -o uks_triplet_ot_diis_full_all_from_rks_file.out > uks_triplet_ot_diis_full_all_from_rks_file.stdout 2>&1; echo "exit code $?" >> uks_triplet_ot_diis_full_all_from_rks_file.stdout )
  rm -f uks_triplet*-RESTART.wfn* ; cd ..
done
echo CLAUDE_EXTRA_DONE
