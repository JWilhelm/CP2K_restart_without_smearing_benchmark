#!/usr/bin/env python3
"""Table of the restart matrix (cases_restart_matrix/, list of restarts in restart_matrix_cases.tsv).

Usage: ./make_table_restart_matrix.py <tags of the pull-request runs, oldest first, e.g. pull_request_v10
pull_request_final>
Every restart is compared with the same input started from the atomic guess (references/). A restart "gives the
reference" if it ends without abort, its SCF converged, its energy agrees within 1 meV and its number of electrons
(Mulliken population, else density on the grids) is the one of the input.
"""
import collections
import csv
import os
import re
import sys

HARTREE_IN_EV = 27.211386
ENERGY_TOLERANCE_MEV = 1.0
C = "cases_restart_matrix"
VERSIONS = {"current CP2K master": "current_master",
            **{"pull request " + tag.removeprefix("pull_request_"): tag for tag in sys.argv[1:]}}
NEWEST = list(VERSIONS)[-1]
RECALCULATED = "occupation numbers recalculated"


def abort_message(text, length=110):
    words = []
    for line in text.split("[ABORT]")[1].splitlines()[1:]:
        if line.startswith(" ***"):
            break
        words += re.sub(r"^ \*(  \\___/|    \||  O/\|| /\| \|| / \\)?|\*$", "", line).split()
    return " ".join(word for word in words if not re.fullmatch(r"\S+\.F:\d+", word))[:length]


def read(path):
    """dict with state (not run, stops, not converged, ended), message, energy (eV), electrons, electrons of the
    input, SCF steps, warning of the restart reader"""
    if not os.path.exists(path):
        return dict(state="not run", message="not run")
    text = open(path, errors="replace").read()
    plain = " ".join(text.replace("*", " ").split())
    run = dict(state="ended", message="", recalculated=RECALCULATED in plain,
               file_not_read="continues using ATOMIC GUESS" in plain or "returning" in "".join(
                   re.findall(r"READ RESTART : WARNING : DIFFERENT.*", text)))
    steps = re.findall(r"SCF run converged in\s+(\d+) steps", text)
    outer = re.findall(r"outer SCF loop converged in\s+\d+ iterations or\s+(\d+) steps", text)
    run["steps"] = (outer or steps or ["-"])[0]  # first SCF of the run (geometry optimisation: first geometry)
    energies = re.findall(r"ENERGY\| Total FORCE_EVAL \( QS \) energy \[hartree\]\s+(\S+)", text)
    if not energies and "PROGRAM ENDED" in text:  # real-time propagation with PRINT_LEVEL LOW
        energies = re.findall(r"\n  Total energy:\s+(\S+)", text)
    run["energy"] = float(energies[-1]) * HARTREE_IN_EV if energies else None
    of_input = re.findall(r"Number of electrons:\s+(\d+)", text.split("SCF WAVEFUNCTION OPTIMIZATION")[0])
    run["electrons_of_input"] = sum(int(n) for n in of_input) if of_input else None
    mulliken = re.findall(r"# Total charge(?: and spin)?((?:\s+-?\d+\.\d+)+)", text)
    on_grids = re.findall(r"Electronic density on regular grids:\s+(-?\d+\.\d+)", text)
    run["electrons"] = None
    if mulliken:
        numbers = [float(x) for x in mulliken[-1].split()]
        run["electrons"] = numbers[0] if len(numbers) == 2 else numbers[0] + numbers[1]
    elif on_grids:
        run["electrons"] = -float(on_grids[-1])
    if "[ABORT]" in text:
        message = abort_message(text)
        run.update(state="not converged" if "SCF run NOT converged" in message else "stops", message=message)
    elif "PROGRAM ENDED" not in text:
        stdout = path[:-4] + ".stdout"
        stdout = open(stdout, errors="replace").read() if os.path.exists(stdout) else ""
        crash = re.findall(r"Fortran runtime error: (.*)", stdout) or re.findall(r"(Segmentation fault.*)", stdout)
        run.update(state="stops", message=("CRASH without CP2K message: " + crash[0][:80]) if crash else
                   "run time above 30 min" if "exit code 124" in stdout else "ended without message")
    elif "SCF run NOT converged" in text or "outer SCF loop FAILED to converge" in text:  # only a warning
        run.update(state="not converged", message="SCF run NOT converged")
    return run


def electrons_right(run):
    if run["electrons"] is None or run["electrons_of_input"] is None:
        return True  # not printed for this method
    return abs(run["electrons"] - run["electrons_of_input"]) < 1e-3


def cell(run):
    if run["state"] in ("not run", "stops"):
        return "stops: " + run["message"] if run["state"] == "stops" else "not run"
    electrons = f"{run['electrons']:.4f}" if run["electrons"] is not None else "-"
    energy = f"{run['energy']:.4f}" if run["energy"] is not None else "no energy"
    steps = "not converged" if run["state"] == "not converged" else f"{run['steps']} steps"
    return f"{energy}, {electrons} el., {steps}"


def ground_state_group(reference_folder, name):
    """Restarts without smearing in the basis set and spin treatment of the system all have the same ground state:
    their reference energy is the lowest converged energy of all these settings from the atomic guess.
    None for restarts with an energy of their own (smearing, other basis set, ...)."""
    own = ("smearing", "basis_", "maximum_overlap", "geometry_optimisation", "roks_", "_from_rks_file",
           "_from_uks_file", "admm_purification", "real_time_propagation")
    if any(word in name for word in own):
        return None
    kpoints = "kpoints_scheme_gamma" if name.startswith("kpoints_scheme_gamma") else "kpoints" if name.startswith(
        "kpoints") else "gamma"
    return reference_folder, kpoints


def outcome(run, reference, first, expected, lowest):
    """(as expected?, cause in one line if not); lowest: lowest converged energy of the ground-state group"""
    if first["state"] != "ended":
        return False, "the first run did not write a converged file: " + first["message"]
    if run["state"] == "not run":
        return False, "not run"
    if expected == "stops":
        # an error message of the restart reader names the MOs of the file
        if run["state"] == "stops" and "MOs" in run["message"]:
            return True, ""
        return False, ("runs on although the file cannot serve this run" if run["state"] != "stops"
                       else "stops, but not with a message about the restart file: " + run["message"])
    if expected == "one step":
        if (run["state"] == "not converged" or run["steps"] == "1") and not run["file_not_read"]:
            return True, ""
        return False, ("STOPS: " + run["message"] if run["state"] == "stops" else
                       "no single SCF step from the file" + (": file not read" if run["file_not_read"] else ""))
    if run["file_not_read"]:
        return False, "CP2K did not read the file and went on from the atomic guess"
    own = reference["energy"] if reference["state"] == "ended" and electrons_right(reference) else None
    if run["state"] == "stops":
        same = reference["state"] == "stops" and run["message"][:60] == reference["message"][:60]
        return False, ("setting not available for this system: the run from the atomic guess stops with the same "
                       "message" if same else "STOPS: " + run["message"])
    if run["state"] == "not converged":
        return False, ("SCF without smearing does not converge, from the file and from the atomic guess"
                       if reference["state"] == "not converged" else
                       "SCF from the file does NOT CONVERGE; from the atomic guess: " + cell(reference)[:60])
    if not electrons_right(run):
        return False, (f"WRONG ELECTRON NUMBER|{run['electrons']:.3f} instead of {run['electrons_of_input']}, "
                       + cell(run).split(",")[2].strip())
    energies = [energy for energy in (own, lowest) if energy is not None]
    if not energies:
        return False, "no reference: no run from the atomic guess converges; the restart converges"
    if any(abs(run["energy"] - energy) * 1000 <= ENERGY_TOLERANCE_MEV for energy in energies):
        return True, ""
    difference = (run["energy"] - min(energies)) * 1000
    return False, ("another SCF solution, " + ("LOWER in energy than every run" if difference < 0 else
                                               "HIGHER in energy than the lowest run")
                   + f" from the atomic guess|{difference:+.0f} meV")


lines = list(csv.DictReader(open("restart_matrix_cases.tsv"), delimiter="\t"))
lowest_energy = {}
for line in lines:
    group = ground_state_group(line["reference folder"], line["restart"])
    reference = read(f"{C}/references/{line['reference folder']}/{line['restart']}.out")
    if group and reference["state"] == "ended" and electrons_right(reference) and reference["energy"] is not None:
        lowest_energy[group] = min(reference["energy"], lowest_energy.get(group, 0.0))

def differs(run, other):
    """True if two runs of the same restart ended differently (state, message, energy by more than the tolerance,
    number of electrons)"""
    if run["state"] != other["state"] or run["message"] != other["message"]:
        return True
    if run["state"] == "not run":
        return False
    energies = [run["energy"], other["energy"]]
    if None in energies:
        return energies[0] != energies[1]
    electrons = [x["electrons"] if x["electrons"] is not None else 0.0 for x in (run, other)]
    return abs(energies[0] - energies[1]) * 1000 > ENERGY_TOLERANCE_MEV or abs(electrons[0] - electrons[1]) > 1e-3


rows = collections.defaultdict(list)
worse_than_master = []
changed_between_versions = collections.defaultdict(list)
counts = collections.defaultdict(lambda: collections.defaultdict(int))
not_as_expected = collections.defaultdict(list)
for line in lines:
    case, name = line["case folder"], line["restart"]
    lowest = lowest_energy.get(ground_state_group(line["reference folder"], name))
    first = read(f"{C}/{case}/first.out")
    reference = read(f"{C}/references/{line['reference folder']}/{name}.out")
    expected = "stops" if line["expected"].startswith("stops") else "one step" if "one SCF step" in line[
        "expected"] else "reference"
    cells = [case, name, cell(reference)]
    runs, as_expected = {}, {}
    for version, tag in VERSIONS.items():
        run = runs[version] = read(f"{C}/{case}/{tag}/{name}.out")
        good, cause = as_expected[version], _ = outcome(run, reference, first, expected, lowest)
        counts[line["class"]][version] += good
        if not good:
            cause, _, detail = cause.partition("|")
            not_as_expected[version].append((line["class"], case, name + (f" ({detail})" if detail else ""), cause))
        cells.append(cell(run) + (" (occupations recalculated)" if run.get("recalculated") else "")
                     + (" (FILE NOT READ, atomic guess)" if run.get("file_not_read") else ""))
    if as_expected["current CP2K master"] and not as_expected[NEWEST]:
        worse_than_master.append(f"{case} / {name}: {cell(runs['current CP2K master'])} -> {cell(runs[NEWEST])}")
    for older in list(VERSIONS)[1:-1]:
        if differs(runs[older], runs[NEWEST]) or as_expected[older] != as_expected[NEWEST]:
            changed_between_versions[older].append(
                (line["class"], f"{case} / {name}", cell(runs[older]), cell(runs[NEWEST]),
                 f"{'as expected' if as_expected[older] else 'not as expected'} -> "
                 f"{'as expected' if as_expected[NEWEST] else 'not as expected'}"))
    counts[line["class"]]["all"] += 1
    counts[line["class"]]["expected"] = line["expected"]
    rows[line["class"]].append(cells)

with open("table_restart_matrix.md", "w") as f:
    f.write(f"""# Restart matrix: restarts from wavefunction files for many SCF setups

Made by `make_table_restart_matrix.py {" ".join(sys.argv[1:])}` from the runs in `cases_restart_matrix/`. The set of cases was
fixed before the first run (`make_inputs_restart_matrix.py`, list in `restart_matrix_plan.md`); no case was removed.
Every restart was run with the current CP2K master and with the pull request ({", ".join(f"`{tag}`" for tag in sys.argv[1:])};
the last one is the newest code) and is compared with the same input started from the atomic guess. "As expected" means: the run ends, the SCF converges, the number of
electrons is right and the energy agrees within {ENERGY_TOLERANCE_MEV:.0f} meV with the reference. The reference is the
same input from the atomic guess or, for restarts without smearing in the basis set and spin treatment of the system
(they all have the same ground state), the lowest converged energy of all these settings from the atomic guess (many
settings do not converge from the atomic guess, or end in a higher SCF solution). For the classes marked "stops":
CP2K stops with an error message that names the MOs of the restart file. Energies in eV; "el." = number of electrons after the SCF (Mulliken population).

## Counts

| class of restart | expected | restarts | """ + " | ".join(f"as expected, {version}" for version in VERSIONS)
            + " |\n|---|---|---|" + "---|" * len(VERSIONS) + "\n")
    for restart_class, n in counts.items():
        f.write(f"| {restart_class} | {n['expected']} | {n['all']} | "
                + " | ".join(f"{n[version]} of {n['all']}" for version in VERSIONS) + " |\n")
    total = {key: sum(n[key] for n in counts.values()) for key in ("all", *VERSIONS)}
    f.write(f"| all | | {total['all']} | " + " | ".join(f"{total[version]} of {total['all']}" for version in VERSIONS)
            + " |\n")
    f.write(f"\n## Restarts that are as expected with the current CP2K master but not with the {NEWEST}\n\n"
            + ("".join(f"- {entry}\n" for entry in worse_than_master) or "None.\n"))
    for older, changes in changed_between_versions.items():
        f.write(f"\n## Restarts that end differently with the {older} and the {NEWEST}\n\n"
                f"{len(changes)} of {total['all']} restarts (other state, other message, energy by more than "
                f"{ENERGY_TOLERANCE_MEV:.0f} meV or other number of electrons).\n\n"
                f"| class of restart | first run / restart | {older} | {NEWEST} | |\n|---|---|---|---|---|\n")
        for change in changes:
            f.write("| " + " | ".join(change) + " |\n")
    f.write(f"\n## {NEWEST}: number of restarts that are not as expected, by class and cause\n\n"
            "| class of restart | cause | restarts |\n|---|---|---|\n")
    by_class = collections.Counter((restart_class, cause) for restart_class, _, _, cause in
                                   not_as_expected[NEWEST])
    for (restart_class, cause), n in sorted(by_class.items(), key=lambda item: (list(counts).index(item[0][0]),
                                                                               -item[1])):
        f.write(f"| {restart_class} | {cause} | {n} |\n")
    for version in reversed(VERSIONS):
        f.write(f"\n## Restarts that are not as expected with the {version}, by cause\n\n")
        by_cause = collections.defaultdict(list)
        for restart_class, case, name, cause in not_as_expected[version]:
            by_cause[cause].append(f"{case} / {name}")
        for cause, members in sorted(by_cause.items(), key=lambda item: -len(item[1])):
            f.write(f"- **{cause}** ({len(members)}): " + "; ".join(members) + "\n")
    for restart_class, class_rows in rows.items():
        f.write(f"\n## {restart_class}\n\n| first run (case folder) | restart | reference from the atomic guess | "
                + " | ".join(VERSIONS) + " |\n|---|---|---|" + "---|" * len(VERSIONS) + "\n")
        for cells in class_rows:
            f.write("| " + " | ".join(cells) + " |\n")
print({key: f"{value} of {total['all']}" for key, value in total.items() if key != "all"})
