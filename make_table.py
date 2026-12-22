#!/usr/bin/env python3
"""Table of all test cases: result of the first run and of both restarts with the current CP2K master and with the pull request."""
import os
import re

HARTREE_IN_EV = 27.211386


def result(path):
    if not os.path.exists(path):
        return "not run"
    text = open(path, errors="replace").read()
    if "ABORT" in text:
        words = []
        for line in text.split("[ABORT]")[1].splitlines()[1:]:
            if line.startswith(" ***"):
                break
            words += re.sub(r"^ \*(  \\___/|    \||  O/\|| /\| \|| / \\)?|\*$", "", line).split()
        return "abort: " + " ".join(word for word in words if not re.fullmatch(r"\S+\.F:\d+", word))[:50]
    energies = re.findall(r"ENERGY\| Total FORCE_EVAL \( QS \) energy \[hartree\]\s+(\S+)", text)
    return f"{float(energies[-1]) * HARTREE_IN_EV:.4f}" if energies else "no energy"


def group(case):
    if case.endswith("_rks_to_uks") or case in ("H2_uks_T5000_singlet_to_triplet", "H2O_uks_projection_of_cation_on_neutral"):
        return 5
    if re.search(r"_T\d+$", case):
        return 1
    if case == "N2_uks_cation_to_neutral":
        return 4
    return 3 if "_uks_" in case or case == "NO_doublet_to_quartet" else 2


rows = {1: [], 2: [], 3: [], 4: [], 5: []}
for case in sorted(os.listdir("cases")):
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
          4: "Group 4: the file has fewer MOs than the restart needs (code not changed by the pull request)",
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
