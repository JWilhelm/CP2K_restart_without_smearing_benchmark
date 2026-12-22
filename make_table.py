#!/usr/bin/env python3
"""Table of all test cases: result of the first run and of both restarts with the current CP2K master and with the pull request."""
import os
import re

HARTREE_IN_EV = 27.211386


def result(path, abort_length=50):
    if not os.path.exists(path):
        return "not run"
    text = open(path, errors="replace").read()
    if "ABORT" in text:
        words = []
        for line in text.split("[ABORT]")[1].splitlines()[1:]:
            if line.startswith(" ***"):
                break
            words += re.sub(r"^ \*(  \\___/|    \||  O/\|| /\| \|| / \\)?|\*$", "", line).split()
        return "abort: " + " ".join(word for word in words if not re.fullmatch(r"\S+\.F:\d+", word))[:abort_length]
    energies = re.findall(r"ENERGY\| Total FORCE_EVAL \( QS \) energy \[hartree\]\s+(\S+)", text)
    if not energies and "PROGRAM ENDED" in text:  # real-time propagation with PRINT_LEVEL LOW
        energies = re.findall(r"\n  Total energy:\s+(\S+)", text)
    return f"{float(energies[-1]) * HARTREE_IN_EV:.4f}" if energies else "no energy"


def electrons(path):
    """Electrons of the input and electrons of the last density on the grids; None if the run did not get that far."""
    if not os.path.exists(path):
        return None
    text = open(path, errors="replace").read()
    # printed once per spin before the SCF starts
    of_input = re.findall(r"Number of electrons:\s+(\d+)", text.split("SCF WAVEFUNCTION OPTIMIZATION")[0])
    on_grids = re.findall(r"Electronic density on regular grids:\s+(\S+)", text) or re.findall(
        r"Total electronic density \(r-space\):\s+(\S+)", text)
    return (sum(int(n) for n in of_input), -float(on_grids[-1])) if of_input and on_grids else None


def group(case):
    if case.startswith("check_"):
        return 8
    if case.endswith("_smearing_fewer_added_mos"):
        return 7
    if case.endswith("_uks_anion_to_neutral_smearing"):
        return 6
    if case.endswith("_rks_to_uks") or case in ("H2_uks_T5000_singlet_to_triplet", "H2O_uks_projection_of_cation_on_neutral"):
        return 5
    if re.search(r"_T\d+$", case):
        return 1
    if case == "N2_uks_cation_to_neutral":
        return 4
    return 3 if "_uks_" in case or case == "NO_doublet_to_quartet" else 2


RECALCULATED = "occupation numbers recalculated"
rows = {1: [], 2: [], 3: [], 4: [], 5: [], 6: [], 7: [], 8: []}
electron_checks = {"current_master": [], "pull_request": []}
for case in sorted(os.listdir("cases")):
    for version in electron_checks:
        for mode in ("restart_ot", "restart_diag", "projection", "check"):
            path = f"cases/{case}/{version}/{mode}.out"
            if electrons(path) and not result(path).startswith(("abort", "no", "not")):
                electron_checks[version].append((case, mode) + electrons(path))
    if group(case) in (6, 7):
        cells = [case]
        for path in (f"cases/{case}/reference_atomic_guess.out", f"cases/{case}/current_master/restart_diag.out",
                     f"cases/{case}/pull_request/restart_diag.out"):
            cells += [f"{electrons(path)[1]:.6f}" if electrons(path) else "-", result(path)]
        if group(case) == 7:
            path = f"cases/{case}/pull_request/restart_diag.out"
            text = open(path, errors="replace").read() if os.path.exists(path) else ""
            # the warning is printed in a box of stars over several lines
            cells.append("yes" if RECALCULATED in " ".join(text.replace("*", " ").split()) else "no" if text else "not run")
        rows[group(case)].append(cells)
        continue
    if group(case) == 8:
        cells = [case]
        for version in ("current_master", "pull_request"):
            path = f"cases/{case}/{version}/check.out"
            cells += [result(path, abort_length=200), f"{electrons(path)[1]:.4f} of {electrons(path)[0]}" if electrons(path) else "-"]
        rows[8].append(cells)
        continue
    cells = [case, result(f"cases/{case}/first.out")]
    for version in ("current_master", "pull_request"):
        if os.path.exists(f"cases/{case}/projection.inp"):
            cells += [result(f"cases/{case}/{version}/projection.out"), "(real-time propagation)"]
        else:
            cells += [result(f"cases/{case}/{version}/restart_{mode}.out") for mode in ("ot", "diag")]
    rows[group(case)].append(cells)

titles = {1: "Group 1: first run with Fermi-Dirac smearing, restart without smearing",
          2: "Group 2: restart between a spin-restricted and a spin-unrestricted run (refused by CP2K on purpose)",
          3: "Group 3: both runs spin-unrestricted, restart with another multiplicity or charge",
          4: "Group 4: the file has fewer MOs than the restart occupies",
          5: "Group 5: spin-restricted file written with smearing for a spin-unrestricted restart, a spin without "
             "electrons, and the MO projection of real-time propagation"}
with open("table_all_cases.md", "w") as f:
    f.write("Total energies in eV. OT = orbital transformation, diag = diagonalisation.\n")
    for g in (1, 2, 3, 4, 5):
        f.write(f"\n### {titles[g]}\n\n| case | first run | current master, OT | current master, diag | "
                "pull request, OT | pull request, diag |\n|---|---|---|---|---|---|\n")
        for cells in rows[g]:
            f.write("| " + " | ".join(cells) + " |\n")
        for label, columns in (("current master", (2, 3)), ("pull request", (4, 5))):
            runs = [cells[i] for cells in rows[g] for i in columns if not cells[i].startswith("(")]
            f.write(f"\n{label}: {sum('Wrong ncol' in r for r in runs)} of {len(runs)} restarts abort with "
                    f"\"Wrong ncol value\", {sum(not r.startswith(('abort', 'no', 'not')) for r in runs)} of {len(runs)} "
                    "end with a total energy.\n")
    f.write("\n### Group 6: spin-unrestricted restart with smearing from the file of an anion; only the first spin of the file "
            "has more occupied MOs than the restart has MOs\n\nElectrons = electronic density on the grids at the end of the "
            "run. Restart with diagonalisation.\n\n| case | atomic guess: electrons | atomic guess: energy | "
            "current master: electrons | current master: energy | pull request: electrons | pull request: energy |\n"
            + "|---" * 7 + "|\n")
    for cells in rows[6]:
        f.write("| " + " | ".join(cells) + " |\n")
    f.write("\n### Group 7: restart with smearing (3000 K, 2 added MOs) from a file written with smearing (3000 K, 20 added "
            "MOs), same charge and multiplicity\n\nrks = spin-restricted, uks = spin-unrestricted, rks_to_uks = spin-restricted "
            "file for a spin-unrestricted restart. Last column: the pull request recalculated the occupation numbers (the file "
            "has more occupied MOs than the restart has MOs).\n\n| case | atomic guess: electrons | atomic guess: energy | "
            "current master: electrons | current master: energy | pull request: electrons | pull request: energy | "
            "recalculated |\n" + "|---" * 8 + "|\n")
    for cells in rows[7]:
        f.write("| " + " | ".join(cells) + " |\n")
    f.write("\n### Group 8: single runs of other code that reads a wavefunction file with the same routine\n\n"
            "Total energy at the end of the run or the abort message; electrons = electronic density on the grids at the end "
            "of the run, of the electron number of the input.\n\n| case | current master | electrons | pull request | electrons |\n"
            + "|---" * 5 + "|\n")
    for cells in rows[8]:
        f.write("| " + " | ".join(cells) + " |\n")
    f.write("\n### The pull request with 1, 2 and 4 MPI ranks\n\nTotal energies in eV.\n\n| case | restart | 1 rank | 2 ranks | "
            "4 ranks |\n|---|---|---|---|---|\n")
    for case, mode in (("H2O_T3000", "restart_ot"), ("O2_triplet_T3000", "restart_diag"),
                       ("O2_T3000_uks_smearing_fewer_added_mos", "restart_diag"), ("H2O_uks_anion_to_neutral_smearing", "restart_diag")):
        f.write(f"| {case} | {mode} | " + " | ".join(result(f"cases/{case}/pull_request/{folder}{mode}.out")
                                                    for folder in ("ranks_1/", "", "ranks_4/")) + " |\n")
    f.write("\n### Electron number of all restarts that end with a total energy (all groups)\n\n")
    for version, checks in electron_checks.items():
        wrong = [f"{case} {mode} ({on_grids:.2f} instead of {of_input})" for case, mode, of_input, on_grids in checks
                 if abs(on_grids - of_input) > 0.01]
        f.write(f"{version.replace('_', ' ')}: in {len(checks) - len(wrong)} of {len(checks)} runs the electronic density "
                f"on the grids integrates to the electron number of the input" + (": not in " + ", ".join(wrong) if wrong else "")
                + ".\n\n")
