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
- **pull request**: the current CP2K master of 22 Dec 2026, commit `5295e4b7a`, with the change of the pull request in
  `src/qs_mo_io.F` (`read_mos_restart_low`) and `src/emd/rt_projection_mo_utils.F`. The 12 commits between the two
  master commits do not touch these files, `src/qs_initial_guess.F`, `src/qs_mo_occupation.F` or `src/qs_mo_methods.F`.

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

The 22 systems of group 1: the 8-atom cubic cells of C, Si, Ge, α-Sn, SiC, BN, GaAs, GaP, AlAs, InSb, ZnS (diamond and
zinc-blende structure) and of MgO, NaCl, LiF, PbS (rock-salt structure), the 4-atom cubic cells of Al and Cu, and the
molecules H<sub>2</sub>O, N<sub>2</sub>, O<sub>2</sub> (triplet), NO (doublet), CH<sub>3</sub> (doublet) in a cubic cell
of 10 Å.

Group 2 is in the set for completeness: CP2K refuses a restart between a spin-restricted and a spin-unrestricted run
with its own messages ("Restarting an LSD calculation from an LDA wfn only works for multiplicity=1 (singlet)" and
"Reducing nspin is not possible"), with and without the pull request, so these 7 cases never reach the changed code.
Group 3 repeats them with both runs spin-unrestricted (plus NO doublet → quartet).
Group 4 is a restart where the file has fewer MOs than the new run needs; the pull request does not change this path.

Group 5 was added on 22 Dec 2026, after a review of the pull request, for three places that the recalculation of the
occupation numbers reaches:
- Si, H<sub>2</sub>O, MgO: spin-restricted first run with smearing at 3000 K, spin-unrestricted restart (multiplicity 1)
  without smearing. The occupation numbers of the file are halved for each spin.
- H<sub>2</sub>: spin-unrestricted singlet with smearing at 5000 K and 4 added MOs, restart as triplet. The second spin
  of the triplet has no electron; the diagonalisation restart gives it one MO (`ADDED_MOS 1`).
- H<sub>2</sub>O<sup>+</sup>: real-time propagation (2 steps) with projection of the propagated MOs on the MOs of neutral
  H<sub>2</sub>O (`projection.inp`). The reference file is read by the same routine and has 4 occupied MOs of the second
  spin, the cation 3.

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
| 3 | 16 | 16 | 0 | 11 |
| 4 | 2 | 0 | 0 | 1 |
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

Group 3 with the pull request: 5 OT restarts stop with "Cholesky decomposition failed" (CH2, O2 and Si singlet →
triplet, O2 triplet → singlet, NO doublet → quartet). In these cases the file has fewer MOs of one spin than the new
run needs, the missing MOs are zero, and OT cannot start from them. This is not caused by the pull request: the case of
group 4, where no MO set is truncated, stops in the same way with the current master. The diagonalisation restarts of
the same cases converge.

Group 5 with the pull request: the three restarts from a spin-restricted file give the total energy of the run without
smearing (Si: −846.7135 eV, as in group 1), with OT and with diagonalisation. Both restarts of the H<sub>2</sub> triplet
give −20.7397 eV. The real-time propagation runs with both binaries, and the three projection files
`projection-PROJ_MO-1-REF-*.dat` are identical.

The table of all test cases with the total energies and the abort messages is in
[`table_all_cases.md`](table_all_cases.md); it is written by `make_table.py` from the outputs in `cases/`.

## Files

- `make_inputs.py`: writes the inputs of all cases (`first.inp`, `restart_ot.inp`, `restart_diag.inp`)
- `run_cases.sh`, `run_both.sh`: run the first run once and both restarts with each of the two binaries
- `make_table.py`: writes `table_all_cases.md`
- `cases/<case>/first.inp`, `first.out`: first run
- `cases/<case>/current_master/`, `cases/<case>/pull_request/`: inputs and outputs of the two restarts
