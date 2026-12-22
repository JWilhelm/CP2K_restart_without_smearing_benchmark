Total energies in eV. OT = orbital transformation, diag = diagonalisation.

### Group 1: first run with Fermi-Dirac smearing, restart without smearing

| case | first run | current master, OT | current master, diag | pull request, OT | pull request, diag |
|---|---|---|---|---|---|
| AlAs_T300 | -908.5854 | -908.5854 | -908.5854 | -908.5854 | -908.5854 |
| AlAs_T3000 | -908.7641 | abort: Wrong ncol value | abort: Wrong ncol value | -908.5854 | -908.5854 |
| Al_fcc_T300 | -218.5679 | abort: Wrong ncol value | abort: Wrong ncol value | -218.0698 | abort: SCF run NOT converged. To continue the calculation |
| Al_fcc_T3000 | -219.4614 | abort: Wrong ncol value | abort: Wrong ncol value | -218.0698 | abort: SCF run NOT converged. To continue the calculation |
| BN_T300 | -1389.2611 | -1389.2611 | -1389.2611 | -1389.2611 | -1389.2611 |
| BN_T3000 | -1389.2620 | abort: Wrong ncol value | abort: Wrong ncol value | -1389.2611 | -1389.2611 |
| CH3_doublet_T300 | -201.4362 | -201.4362 | -201.4362 | -201.4362 | -201.4362 |
| CH3_doublet_T3000 | -201.4380 | abort: Wrong ncol value | abort: Wrong ncol value | -201.4362 | -201.4362 |
| C_diamond_T300 | -1223.2593 | -1223.2593 | -1223.2593 | -1223.2593 | -1223.2593 |
| C_diamond_T3000 | -1223.2597 | abort: Wrong ncol value | abort: Wrong ncol value | -1223.2593 | -1223.2593 |
| Cu_fcc_T300 | -5230.2472 | abort: Wrong ncol value | abort: Wrong ncol value | -5230.1422 | abort: SCF run NOT converged. To continue the calculation |
| Cu_fcc_T3000 | -5231.1424 | abort: Wrong ncol value | abort: Wrong ncol value | -5230.1422 | abort: SCF run NOT converged. To continue the calculation |
| GaAs_T300 | -8798.7337 | abort: Wrong ncol value | abort: Wrong ncol value | -8798.7337 | -8798.7337 |
| GaAs_T3000 | -8799.3813 | abort: Wrong ncol value | abort: Wrong ncol value | -8798.7337 | -8798.7337 |
| GaP_T300 | -8830.4484 | -8830.4484 | -8830.4484 | -8830.4484 | -8830.4484 |
| GaP_T3000 | -8830.6476 | abort: Wrong ncol value | abort: Wrong ncol value | -8830.4484 | -8830.4484 |
| Ge_diamond_T300 | -843.3223 | abort: Wrong ncol value | abort: Wrong ncol value | -843.2953 | -843.2953 |
| Ge_diamond_T3000 | -844.8222 | abort: Wrong ncol value | abort: Wrong ncol value | -843.2953 | -843.2953 |
| H2O_T300 | -468.5675 | -468.5675 | -468.5675 | -468.5675 | -468.5675 |
| H2O_T3000 | -468.5675 | abort: Wrong ncol value | abort: Wrong ncol value | -468.5675 | -468.5675 |
| InSb_T300 | -6725.1853 | abort: Wrong ncol value | abort: Wrong ncol value | -6724.9159 | abort: SCF run NOT converged. To continue the calculation |
| InSb_T3000 | -6726.2315 | abort: Wrong ncol value | abort: Wrong ncol value | -6724.8979 | abort: SCF run NOT converged. To continue the calculation |
| LiF_T300 | -3468.3883 | -3468.3883 | -3468.3883 | -3468.3883 | -3468.3883 |
| LiF_T3000 | -3468.3883 | abort: Wrong ncol value | abort: Wrong ncol value | -3468.3883 | -3468.3883 |
| MgO_T300 | -8640.7233 | -8640.7233 | -8640.7233 | -8640.7233 | -8640.7233 |
| MgO_T3000 | -8640.7237 | abort: Wrong ncol value | abort: Wrong ncol value | -8640.7233 | -8640.7233 |
| N2_T300 | -541.3360 | -541.3360 | -541.3360 | -541.3360 | -541.3360 |
| N2_T3000 | -541.3360 | abort: Wrong ncol value | abort: Wrong ncol value | -541.3360 | -541.3360 |
| NO_doublet_T300 | -704.1268 | abort: Wrong ncol value | abort: Wrong ncol value | -704.1911 | -704.1911 |
| NO_doublet_T3000 | -704.4518 | abort: Wrong ncol value | abort: Wrong ncol value | -704.1899 | -704.1899 |
| NaCl_T300 | -6847.1316 | -6847.1316 | -6847.1316 | -6847.1316 | -6847.1316 |
| NaCl_T3000 | -6847.1317 | abort: Wrong ncol value | abort: Wrong ncol value | -6847.1316 | -6847.1316 |
| O2_triplet_T300 | -868.8024 | -868.8024 | -868.8024 | -868.8024 | -868.8024 |
| O2_triplet_T3000 | -868.8100 | abort: Wrong ncol value | abort: Wrong ncol value | -868.8024 | -868.8024 |
| PbS_T300 | -1519.8405 | -1519.8405 | -1519.8405 | -1519.8405 | -1519.8405 |
| PbS_T3000 | -1519.8405 | abort: Wrong ncol value | abort: Wrong ncol value | -1519.8405 | -1519.8405 |
| SiC_T300 | -1039.1715 | abort: Wrong ncol value | abort: Wrong ncol value | -1039.1715 | -1039.1715 |
| SiC_T3000 | -1039.4979 | abort: Wrong ncol value | abort: Wrong ncol value | -1039.1715 | -1039.1715 |
| Si_diamond_T300 | -846.7135 | abort: Wrong ncol value | abort: Wrong ncol value | -846.7135 | -846.7135 |
| Si_diamond_T3000 | -847.7017 | abort: Wrong ncol value | abort: Wrong ncol value | -846.7135 | -846.7135 |
| Sn_alpha_T300 | -751.5247 | abort: Wrong ncol value | abort: Wrong ncol value | -751.4134 | abort: SCF run NOT converged. To continue the calculation |
| Sn_alpha_T3000 | -752.7728 | abort: Wrong ncol value | abort: Wrong ncol value | -751.4134 | abort: SCF run NOT converged. To continue the calculation |
| ZnS_T300 | -7701.0769 | -7701.0769 | -7701.0769 | -7701.0769 | -7701.0769 |
| ZnS_T3000 | -7701.1148 | abort: Wrong ncol value | abort: Wrong ncol value | -7701.0769 | -7701.0769 |

current master: 62 of 88 restarts abort with "Wrong ncol value", 26 of 88 end with a total energy.

pull request: 0 of 88 restarts abort with "Wrong ncol value", 80 of 88 end with a total energy.

### Group 2: restart between a spin-restricted and a spin-unrestricted run (refused by CP2K on purpose)

| case | first run | current master, OT | current master, diag | pull request, OT | pull request, diag |
|---|---|---|---|---|---|
| CH2_singlet_to_triplet | -181.8331 | abort: Restarting an LSD calculation from an LDA wfn only | abort: Restarting an LSD calculation from an LDA wfn only | abort: Restarting an LSD calculation from an LDA wfn only | abort: Restarting an LSD calculation from an LDA wfn only |
| H2O_neutral_to_cation | -468.5675 | abort: Restarting an LSD calculation from an LDA wfn only | abort: Restarting an LSD calculation from an LDA wfn only | abort: Restarting an LSD calculation from an LDA wfn only | abort: Restarting an LSD calculation from an LDA wfn only |
| N2_neutral_to_cation | -541.3360 | abort: Restarting an LSD calculation from an LDA wfn only | abort: Restarting an LSD calculation from an LDA wfn only | abort: Restarting an LSD calculation from an LDA wfn only | abort: Restarting an LSD calculation from an LDA wfn only |
| NO_doublet_to_cation | -704.1911 | abort: Reducing nspin is not possible. | abort: Reducing nspin is not possible. | abort: Reducing nspin is not possible. | abort: Reducing nspin is not possible. |
| O2_singlet_to_triplet | -867.0696 | abort: Restarting an LSD calculation from an LDA wfn only | abort: Restarting an LSD calculation from an LDA wfn only | abort: Restarting an LSD calculation from an LDA wfn only | abort: Restarting an LSD calculation from an LDA wfn only |
| O2_triplet_to_singlet | -868.8024 | abort: Reducing nspin is not possible. | abort: Reducing nspin is not possible. | abort: Reducing nspin is not possible. | abort: Reducing nspin is not possible. |
| Si_diamond_singlet_to_triplet | -846.7135 | abort: Restarting an LSD calculation from an LDA wfn only | abort: Restarting an LSD calculation from an LDA wfn only | abort: Restarting an LSD calculation from an LDA wfn only | abort: Restarting an LSD calculation from an LDA wfn only |

current master: 0 of 14 restarts abort with "Wrong ncol value", 0 of 14 end with a total energy.

pull request: 0 of 14 restarts abort with "Wrong ncol value", 0 of 14 end with a total energy.

### Group 3: both runs spin-unrestricted, restart with another multiplicity or charge

| case | first run | current master, OT | current master, diag | pull request, OT | pull request, diag |
|---|---|---|---|---|---|
| CH2_uks_singlet_to_triplet | -181.8331 | abort: Wrong ncol value | abort: Wrong ncol value | abort: The restart file has 3 MOs for spin 1, but this ru | abort: The restart file has 3 MOs for spin 1, but this ru |
| H2O_uks_neutral_to_cation | -468.5675 | abort: Wrong ncol value | abort: Wrong ncol value | -457.9593 | -457.9593 |
| N2_uks_neutral_to_cation | -541.3360 | abort: Wrong ncol value | abort: Wrong ncol value | -528.1525 | -528.1525 |
| NO_doublet_to_quartet | -704.1911 | abort: Wrong ncol value | abort: Wrong ncol value | abort: The restart file has 6 MOs for spin 1, but this ru | abort: The restart file has 6 MOs for spin 1, but this ru |
| NO_uks_doublet_to_cation | -704.1911 | abort: Wrong ncol value | abort: Wrong ncol value | -696.3529 | -696.3529 |
| O2_uks_singlet_to_triplet | -867.0696 | abort: Wrong ncol value | abort: Wrong ncol value | abort: The restart file has 6 MOs for spin 1, but this ru | abort: The restart file has 6 MOs for spin 1, but this ru |
| O2_uks_triplet_to_singlet | -868.8024 | abort: Wrong ncol value | abort: Wrong ncol value | abort: The restart file has 5 MOs for spin 2, but this ru | abort: The restart file has 5 MOs for spin 2, but this ru |
| Si_diamond_uks_singlet_to_triplet | -846.7135 | abort: Wrong ncol value | abort: Wrong ncol value | abort: The restart file has 16 MOs for spin 1, but this r | abort: The restart file has 16 MOs for spin 1, but this r |

current master: 16 of 16 restarts abort with "Wrong ncol value", 0 of 16 end with a total energy.

pull request: 0 of 16 restarts abort with "Wrong ncol value", 6 of 16 end with a total energy.

### Group 4: the file has fewer MOs than the restart occupies

| case | first run | current master, OT | current master, diag | pull request, OT | pull request, diag |
|---|---|---|---|---|---|
| N2_uks_cation_to_neutral | -528.1525 | abort: Cholesky decomposition failed. Matrix ill-conditio | -541.3360 | abort: The restart file has 4 MOs for spin 2, but this ru | abort: The restart file has 4 MOs for spin 2, but this ru |

current master: 0 of 2 restarts abort with "Wrong ncol value", 1 of 2 end with a total energy.

pull request: 0 of 2 restarts abort with "Wrong ncol value", 0 of 2 end with a total energy.

### Group 5: spin-restricted file written with smearing for a spin-unrestricted restart, a spin without electrons, and the MO projection of real-time propagation

| case | first run | current master, OT | current master, diag | pull request, OT | pull request, diag |
|---|---|---|---|---|---|
| H2O_T3000_rks_to_uks | -468.5675 | abort: Wrong ncol value | abort: Wrong ncol value | -468.5675 | -468.5675 |
| H2O_uks_projection_of_cation_on_neutral | -468.5675 | -457.9593 | (real-time propagation) | -457.9593 | (real-time propagation) |
| H2_uks_T5000_singlet_to_triplet | -31.6085 | -20.7397 | abort: Wrong ncol value | -20.7397 | -20.7397 |
| MgO_T3000_rks_to_uks | -8640.7237 | abort: Wrong ncol value | abort: Wrong ncol value | -8640.7233 | -8640.7233 |
| Si_diamond_T3000_rks_to_uks | -847.7017 | abort: Wrong ncol value | abort: Wrong ncol value | -846.7135 | -846.7135 |

current master: 7 of 9 restarts abort with "Wrong ncol value", 2 of 9 end with a total energy.

pull request: 0 of 9 restarts abort with "Wrong ncol value", 9 of 9 end with a total energy.

### Group 6: spin-unrestricted restart with smearing from the file of an anion; only the first spin of the file has more occupied MOs than the restart has MOs

Electrons = electronic density on the grids at the end of the run. Restart with diagonalisation.

| case | atomic guess: electrons | atomic guess: energy | current master: electrons | current master: energy | pull request: electrons | pull request: energy |
|---|---|---|---|---|---|---|
| CH3_uks_anion_to_neutral_smearing | 7.000000 | -201.4362 | 7.000000 | -201.4362 | 7.000000 | -201.4362 |
| H2O_uks_anion_to_neutral_smearing | 8.000000 | -468.5675 | 8.000000 | -468.5675 | 8.000000 | -468.5675 |
| N2_uks_anion_to_neutral_smearing | 10.000000 | -541.3360 | 10.000000 | -541.3360 | 10.000000 | -541.3360 |
| NO_uks_anion_to_neutral_smearing | 11.000000 | -704.1268 | 11.000000 | -704.1268 | 11.000000 | -704.1268 |
| O2_uks_anion_to_neutral_smearing | 12.000000 | -868.8024 | 12.000000 | -868.8024 | 12.000000 | -868.8024 |
| Si_uks_anion_to_neutral_smearing | 32.000000 | -846.7135 | 32.000000 | -846.7135 | 32.000000 | -846.7135 |

### Group 7: restart with smearing (3000 K, 2 added MOs) from a file written with smearing (3000 K, 20 added MOs), same charge and multiplicity

rks = spin-restricted, uks = spin-unrestricted, rks_to_uks = spin-restricted file for a spin-unrestricted restart. Last column: the pull request recalculated the occupation numbers (the file has more occupied MOs than the restart has MOs).

| case | atomic guess: electrons | atomic guess: energy | current master: electrons | current master: energy | pull request: electrons | pull request: energy | recalculated |
|---|---|---|---|---|---|---|---|
| Al_fcc_T3000_uks_smearing_fewer_added_mos | 12.000000 | -219.4614 | 12.000000 | -219.4614 | 12.000000 | -219.4614 | no |
| H2O_T3000_rks_smearing_fewer_added_mos | 8.000000 | -468.5675 | 8.000000 | -468.5675 | 8.000000 | -468.5675 | no |
| H2O_T3000_rks_to_uks_smearing_fewer_added_mos | 8.000000 | -468.5675 | 8.000000 | -468.5675 | 8.000000 | -468.5675 | no |
| NO_T3000_uks_smearing_fewer_added_mos | 11.000000 | -704.4518 | 11.000000 | -704.4518 | 11.000000 | -704.4518 | no |
| O2_T3000_uks_smearing_fewer_added_mos | 12.000000 | -868.8100 | 12.000000 | -868.8100 | 12.000000 | -868.8100 | no |
| Si_diamond_T3000_rks_smearing_fewer_added_mos | 32.000000 | abort: SCF run NOT converged. To continue the calculation | 32.000000 | abort: SCF run NOT converged. To continue the calculation | 32.000000 | abort: SCF run NOT converged. To continue the calculation | yes |
| Si_diamond_T3000_uks_smearing_fewer_added_mos | 32.000000 | abort: SCF run NOT converged. To continue the calculation | 30.925696 | abort: SCF run NOT converged. To continue the calculation | 32.000000 | abort: SCF run NOT converged. To continue the calculation | yes |

### Group 8: single runs of other code that reads a wavefunction file with the same routine

Total energy at the end of the run or the abort message; electrons = electronic density on the grids at the end of the run, of the electron number of the input.

| case | current master | electrons | pull request | electrons |
|---|---|---|---|---|
| check_CH2_uks_singlet_to_triplet_propagation_from_file | abort: CPASSERT failed | - | abort: The restart file has 3 MOs for spin 1, but this run occupies 4. Write the file with more MOs (ADDED_MOS) or do not restart from it. | - |
| check_H2O_T3000_propagation_from_file | abort: CPASSERT failed | - | abort: The restart file has more occupied MOs than this run has MOs, and no SCF follows. | - |
| check_H2O_T3000_propagation_restart | abort: CPASSERT failed | - | abort: The restart file has more occupied MOs than this run has MOs, and no SCF follows. | - |
| check_H2O_uks_projection_negative_ref_add_lumo | abort: Number of occupied MOs on restart unit larger than allocated MOs. | 7.0000 of 7 | abort: REF_ADD_LUMO must not be negative. | 7.0000 of 7 |
| check_O2_T3000_uks_smearing_fixed_magnetic_moment | -868.8024 | 12.0000 of 12 | -868.8024 | 12.0000 of 12 |
| check_Si_diamond_T3000_xtb | abort: Wrong ncol value | - | -391.1839 | - |

### The pull request with 1, 2 and 4 MPI ranks

Total energies in eV.

| case | restart | 1 rank | 2 ranks | 4 ranks |
|---|---|---|---|---|
| H2O_T3000 | restart_ot | -468.5675 | -468.5675 | -468.5675 |
| O2_triplet_T3000 | restart_diag | -868.8024 | -868.8024 | -868.8024 |
| O2_T3000_uks_smearing_fewer_added_mos | restart_diag | -868.8100 | -868.8100 | -868.8100 |
| H2O_uks_anion_to_neutral_smearing | restart_diag | -468.5675 | -468.5675 | -468.5675 |

### Electron number of all restarts that end with a total energy (all groups)

current master: in 41 of 41 runs the electronic density on the grids integrates to the electron number of the input.

pull request: in 107 of 107 runs the electronic density on the grids integrates to the electron number of the input.

