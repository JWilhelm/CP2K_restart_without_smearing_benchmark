# CP2K: restart without smearing from a wavefunction file written with smearing

Benchmark for the fix of [CP2K issue 6535](https://github.com/cp2k/cp2k/issues/6535).

## The error

A run with Fermi-Dirac smearing and added MOs writes a wavefunction file in which more MOs are occupied than
a run without smearing has. A restart without smearing from this file stops with

```
Wrong ncol value
```

since [#5345](https://github.com/cp2k/cp2k/pull/5345) (in CP2K since version 2026.2). The same happens when the file
was written with another multiplicity or charge and has more occupied MOs of one spin than the new run.

## What is compared

- **current master**: the current CP2K master, commit `b7eaf01ad5` (21 Dec 2026)
- **pull request**: the current CP2K master of 22 Dec 2026, commit `28f6aee48`, with the change of the pull request in
  `src/qs_mo_io.F` (`read_mos_restart_low`), `src/emd/rt_projection_mo_utils.F`, `src/emd/rt_propagation_utils.F` and
  `src/optbas_fenv_manipulation.F`. The 39 commits between the two master commits do not touch these files,
  `src/qs_initial_guess.F`, `src/qs_mo_occupation.F` or `src/qs_mo_methods.F`.

What the pull request does when it reads a wavefunction file:
- The file has more occupied MOs than the new run has MOs (the case of the issue): the first MOs of the file are taken,
  a warning is printed, and the occupation numbers of all spins are set for the new run.
- The file has fewer MOs for a spin than the new run occupies in that spin (e.g. the file of a cation for the neutral
  molecule): this is an input error and CP2K stops with
  `The restart file has 4 MOs for spin 2, but this run occupies 5. Write the file with more MOs (ADDED_MOS) or do not restart from it.`
  The current master goes on with zero vectors in this case: OT stops with "Cholesky decomposition failed", a
  diagonalisation replaces the zero vectors in its first step.
- Real-time propagation and basis optimisation use the MOs of the file without an SCF. For a file with more occupied MOs
  than the run has MOs they stop with
  `The restart file has more occupied MOs than this run has MOs, and no SCF follows.`
  (real-time propagation stops there with "CPASSERT failed" with the current master; basis optimisation is not in the
  test set).
- The MO projection of real-time propagation rejects a negative `REF_ADD_LUMO`.

Both were built with GCC 14.3, OpenMPI and the CP2K toolchain (`native-gnu-x86_64`) and run with 2 MPI ranks.

## Test set

The set was fixed in `make_inputs.py` before the first run; no case was removed afterwards. PBE, GTH pseudopotentials,
DZVP-MOLOPT-SR-GTH, Γ point only. Every case has a first run that writes `first-RESTART.wfn` and two restarts from that
file: one with the orbital transformation (OT) and one with diagonalisation (Broyden mixing, no added MOs).

| group | cases | first run | restart |
|---|---|---|---|
| 1 | 22 systems × 2 electronic temperatures (300 K, 3000 K) = 44 | diagonalisation, Fermi-Dirac smearing, 20 added MOs | no smearing |
| 2 | 7 | no smearing, spin-restricted or spin-unrestricted as the multiplicity asks | another multiplicity or charge |
| 3 | 8 | no smearing, spin-unrestricted | another multiplicity or charge, spin-unrestricted |
| 4 | 1 | N<sub>2</sub><sup>+</sup>, spin-unrestricted | neutral N<sub>2</sub>, spin-unrestricted |
| 5 | 5 | see below | see below |
| 6 | 6 | anion, spin-unrestricted, no smearing, 2 added MOs | neutral, spin-unrestricted, with smearing (diagonalisation only) |
| 7 | 7 | smearing at 3000 K, 20 added MOs | smearing at 3000 K, 2 added MOs (diagonalisation only) |
| 8 | 6 single runs | see below | see below |

The 22 systems of group 1: the 8-atom cubic cells of C, Si, Ge, α-Sn, SiC, BN, GaAs, GaP, AlAs, InSb, ZnS (diamond and
zinc-blende structure) and of MgO, NaCl, LiF, PbS (rock-salt structure), the 4-atom cubic cells of Al and Cu, and the
molecules H<sub>2</sub>O, N<sub>2</sub>, O<sub>2</sub> (triplet), NO (doublet), CH<sub>3</sub> (doublet) in a cubic cell
of 10 Å.

Group 2 is in the set for completeness: CP2K refuses a restart between a spin-restricted and a spin-unrestricted run
with its own messages ("Restarting an LSD calculation from an LDA wfn only works for multiplicity=1 (singlet)" and
"Reducing nspin is not possible"), with and without the pull request; with the pull request three of the 7 cases
stop earlier with the message for a file with too few MOs (see below).
Group 3 repeats them with both runs spin-unrestricted (plus NO doublet → quartet).
Group 4 is a restart where the file has fewer MOs than the new run occupies and no MO set is truncated.

Group 5 was added on 22 Dec 2026, after a review of the pull request, for three places that the recalculation of the
occupation numbers reaches:
- Si, H<sub>2</sub>O, MgO: spin-restricted first run with smearing at 3000 K, spin-unrestricted restart (multiplicity 1)
  without smearing. The occupation numbers of the file are halved for each spin.
- H<sub>2</sub>: spin-unrestricted singlet with smearing at 5000 K and 4 added MOs, restart as triplet. The second spin
  of the triplet has no electron; the diagonalisation restart gives it one MO (`ADDED_MOS 1`).
- H<sub>2</sub>O<sup>+</sup>: real-time propagation (2 steps) with projection of the propagated MOs on the MOs of neutral
  H<sub>2</sub>O (`projection.inp`). The reference file is read by the same routine and has 4 occupied MOs of the second
  spin, the cation 3.

Groups 6, 7 and 8 were added on 22 Dec 2026 after two further reviews:
- Group 6 (CH<sub>3</sub>, H<sub>2</sub>O, N<sub>2</sub>, NO, O<sub>2</sub>, Si): only the first spin of the anion file
  has more occupied MOs than the restart has MOs. A spin-unrestricted run with smearing takes its electron number from
  the sum of the occupation numbers of both spins, so both spins must get the occupation numbers of the new run. Each
  case also has the same run from an atomic guess (`reference_atomic_guess.inp`).
- Group 7 (Al, NO, O<sub>2</sub>, Si spin-unrestricted; H<sub>2</sub>O, Si spin-restricted; H<sub>2</sub>O
  spin-restricted file for a spin-unrestricted restart): the restart keeps the smearing and has fewer added MOs.
- Group 8, each with `first.inp` and `check.inp`: real-time propagation that starts from the wavefunction file of a run
  with smearing; real-time propagation of the CH<sub>2</sub> triplet from the file of the singlet; real-time propagation
  that restarts from its own restart file written with more occupied MOs; MO projection with `REF_ADD_LUMO -1`; restart
  with smearing and `FIXED_MAGNETIC_MOMENT`; GFN1-xTB restart without smearing from a file with smearing.

## Result

Total energies of one case of group 1 (Si, 8 atoms, first run with smearing at 300 K) in eV:

| | restart with OT | restart with diagonalisation |
|---|---|---|
| current master | abort: Wrong ncol value | abort: Wrong ncol value |
| pull request | −846.7135 | −846.7135 |

The first run with smearing gives −846.7135 eV, and so does the same run without smearing from an atomic guess
(`cases/Si_diamond_singlet_to_triplet/first.out`).

| group | restarts | current master: "Wrong ncol value" | pull request: "Wrong ncol value" | pull request: total energy |
|---|---|---|---|---|
| 1 | 88 | 62 | 0 | 80 |
| 2 | 14 | 0 | 0 | 0 (refused by CP2K, see above) |
| 3 | 16 | 16 | 0 | 6; the other 10 stop with the message for a file with too few MOs |
| 4 | 2 | 0 | 0 | 0; both stop with the message for a file with too few MOs |
| 5 | 8 restarts + 1 real-time propagation | 7 | 0 | 8 of 8 restarts, and the real-time propagation runs |

Group 1 with the current master: all 44 restarts of the 3000 K files abort, and 18 of the 44 restarts of the 300 K
files (Si, Ge, α-Sn, SiC, GaAs, InSb, Al, Cu, NO; in the other 13 systems no MO above the highest occupied one of the
run without smearing is occupied at 300 K). The 26 restarts that run with the current master give the same total
energy with the pull request (difference below 0.2 meV).

Group 1 with the pull request: no restart aborts while reading the file. Where both restarts of a case end with a
total energy, OT and diagonalisation agree within 0.5 meV. 8 restarts do not end with a total energy: the
diagonalisation restarts of Al, Cu, InSb and α-Sn (300 K and 3000 K files). These systems have no gap at the Γ point,
and diagonalisation without smearing does not converge for them in 200 SCF steps ("SCF run NOT converged"); the OT
restarts of the same cases converge.

Groups 3 and 4 with the pull request: in 5 cases of group 3 (CH<sub>2</sub>, O<sub>2</sub> and Si singlet → triplet,
O<sub>2</sub> triplet → singlet, NO doublet → quartet) and in the case of group 4 (N<sub>2</sub><sup>+</sup> file for
N<sub>2</sub>) the file has fewer MOs for one spin than the new run occupies. Both restarts of these 6 cases stop with
"The restart file has ... MOs for spin ..., but this run occupies ...". With the current master the restarts of group 3
abort with "Wrong ncol value"; in group 4 the OT restart stops with "Cholesky decomposition failed" and the
diagonalisation restart converges (−541.3360 eV), because the first diagonalisation replaces the zero vectors. The pull
request stops this restart on purpose: the file does not have the MOs of the new run. The other 3 cases of group 3
(neutral file for the cation: H<sub>2</sub>O, N<sub>2</sub>, NO) have all MOs and give the total energy with OT and with
diagonalisation. Group 2 is unchanged: CP2K refuses these
restarts with its own messages, with and without the pull request.

Group 5 with the pull request: the three restarts from a spin-restricted file give the total energy of the run without
smearing (Si: −846.7135 eV, as in group 1), with OT and with diagonalisation. Both restarts of the H<sub>2</sub> triplet
give −20.7397 eV. The real-time propagation runs with both binaries, and the three projection files
`projection-PROJ_MO-1-REF-*.dat` are identical.

Group 6: with the pull request and with the current master all 6 restarts end with the electron number of the input
and the total energy of the run from an atomic guess. (A version of the pull request that set the occupation numbers
spin by spin gave one electron less here, e.g. 7 instead of 8 for H<sub>2</sub>O; this is why the group and the regtest
`H2O-uks-smear-wfn-restart.inp` exist.)

Group 7: in the 5 cases that converge (Al, H<sub>2</sub>O twice, NO, O<sub>2</sub>) the current master, the pull request
and the run from an atomic guess give the same electron number and total energy. The two Si cases do not converge in
200 SCF steps with 2 added MOs at 3000 K, also not from an atomic guess; at the end of the spin-unrestricted Si restart
the density integrates to 30.93 electrons with the current master and to 32.00 with the pull request.

Group 8:

| run | current master | pull request |
|---|---|---|
| real-time propagation from the file of a run with smearing | abort: CPASSERT failed | abort: The restart file has more occupied MOs than this run has MOs, and no SCF follows. |
| real-time propagation restarted from its own restart file with more occupied MOs | abort: CPASSERT failed | the same new message |
| real-time propagation of the CH<sub>2</sub> triplet from the file of the singlet | abort: CPASSERT failed | abort: The restart file has 3 MOs for spin 1, but this run occupies 4. ... |
| MO projection with `REF_ADD_LUMO -1` | abort: Number of occupied MOs on restart unit larger than allocated MOs. | abort: REF_ADD_LUMO must not be negative. |
| restart with smearing and `FIXED_MAGNETIC_MOMENT` (O<sub>2</sub>) | −868.8024 eV, 12 electrons | −868.8024 eV, 12 electrons |
| GFN1-xTB, Si, restart without smearing | abort: Wrong ncol value | −391.1839 eV |

A real-time propagation that starts from the file of a run with smearing is therefore still not possible; it stops
with a message that says why.

MPI ranks: four restarts were repeated with the pull request on 1 and 4 MPI ranks (the test set uses 2); the total
energies agree (last table of `table_all_cases.md`).

Electron number: in all restarts of the pull request that end with a total energy and have a density on the grids
(107 of 107, all groups; the GFN1-xTB run has none) the density integrates to the electron number of the input.

The table of all test cases with the total energies and the abort messages is in
[`table_all_cases.md`](table_all_cases.md); it is written by `make_table.py` from the outputs in `cases/`.

## Restart matrix with many SCF setups

A second, broader set: 432 restarts from 103 first runs, fixed before the first run, no restart removed. It covers molecules
and crystals (H<sub>2</sub>O, O<sub>2</sub>, NO, Si, MgO, Al, Cu, graphene; also all-electron GAPW, PBE0 with ADMM, GFN1-xTB, PM6, SCC-DFTB),
six smearing methods, seven mixing methods, OT and diagonalisation, k-points, other basis sets, spin treatments and charges.
"As expected" means that the restart gives the energy (within 1 meV) and the electron number of the same input from the
atomic guess or, for the classes that must stop, that it stops with a message about the MOs.

| | as expected | "Wrong ncol value" |
|---|---|---|
| current master | 141 of 432 | 168 of 432 |
| pull request | 267 of 432 | 0 of 432 |

The other 165 restarts with the pull request count as not reached: 55 could not be run because the first run wrote no converged file;
the causes of the rest (mostly an SCF without smearing that does not converge from the atomic guess either, or a setting
that does not exist for the method) are counted in `table_restart_matrix.md`, which lists every restart by name.

Two restarts that converge with the current master stop with the pull request, on purpose: diagonalisation from a file with
fewer MOs than the run occupies (H<sub>2</sub>O cation → neutral, Si<sub>8</sub> +2 → neutral).

Not changed by the pull request: a spin-unrestricted restart with smearing from a file of another charge with the same number of MOs keeps the
electron number of the file, without a message (4 of 4, for example 7 instead of 8 electrons for H<sub>2</sub>O from the file of the cation).

Files: `cases_restart_matrix/`, `restart_matrix_plan.md`, `make_inputs_restart_matrix.py`, `run_restart_matrix.sh`,
`make_table_restart_matrix.py`. Cluster paths, user and node names in all files of this repository are replaced by placeholders.

## Files

- `make_inputs.py`: writes the inputs of all cases (`first.inp`, `restart_ot.inp`, `restart_diag.inp`, `projection.inp`,
  `check.inp`, `reference_atomic_guess.inp`)
- `run_cases.sh`, `run_both.sh`: run the first run once and the restarts with each of the two binaries
- `run_restart_with_smearing.sh`: first run, run from an atomic guess and restart of groups 6 and 7
- `run_mpi_ranks.sh`: four restarts with the pull request on 1 and 4 MPI ranks
- `make_table.py`: writes `table_all_cases.md`
- `cases/<case>/first.inp`, `first.out`: first run
- `cases/<case>/current_master/`, `cases/<case>/pull_request/`: inputs and outputs of the two restarts
