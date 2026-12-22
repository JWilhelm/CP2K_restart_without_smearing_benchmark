#!/usr/bin/env python3
"""Inputs for CP2K issue 6535: restart from a wavefunction file whose occupied orbitals do not fit the new run.

Three inputs per case folder:
  first.inp        writes first-RESTART.wfn
  restart_ot.inp   restart from that file with the orbital transformation
  restart_diag.inp restart from that file with diagonalisation, no added MOs
Group 1, <system>_T<temperature>: first run with Fermi-Dirac smearing and ADDED_MOS, restart without smearing.
Group 2, <system>_<state of the first run>_to_<state of the restart>: first run without smearing, restart with
another multiplicity or charge. Closed-shell states are run spin-restricted here; CP2K refuses a restart between a
spin-restricted and a spin-unrestricted run with its own message, so only NO_doublet_to_quartet reaches the code of
issue 6535.
Group 3, <system>_uks_<state of the first run>_to_<state of the restart>: as group 2 with both runs spin-unrestricted.
Group 4, N2_uks_cation_to_neutral: the file has fewer MOs than the restart needs (nothing is truncated).
Group 5: three further cases that reach other lines of the restart reader (see below).
Group 6, <system>_uks_anion_to_neutral_smearing: spin-unrestricted restart WITH smearing from the file of the anion with
three more unpaired electrons; only the first spin of the file has more occupied MOs than the restart has MOs.
reference_atomic_guess.inp is the restart input with an atomic guess.
Group 7, <system>_T3000_<rks or uks>_smearing_fewer_added_mos: restart WITH smearing (3000 K, ADDED_MOS 2) from a file
written with smearing (3000 K, ADDED_MOS 20), same charge and multiplicity; rks = spin-restricted, uks = spin-unrestricted,
rks_to_uks = spin-restricted file for a spin-unrestricted restart.
Group 8, check_<name>: single runs (check.inp) of other code that reads a wavefunction file with the same routine.
The first runs of groups 2 to 4 only write a start guess and stop at EPS_SCF 1.0E-6; everything else uses 1.0E-8.
The set of cases is fixed here, before any run.
"""
import os

DIAMOND = [(0, 0, 0), (0, .5, .5), (.5, 0, .5), (.5, .5, 0),
           (.25, .25, .25), (.25, .75, .75), (.75, .25, .75), (.75, .75, .25)]
ROCKSALT = [(0, 0, 0), (0, .5, .5), (.5, 0, .5), (.5, .5, 0),
            (.5, .5, .5), (.5, 0, 0), (0, .5, 0), (0, 0, .5)]
FCC = [(0, 0, 0), (0, .5, .5), (.5, 0, .5), (.5, .5, 0)]


def crystal(sites, elements, a):
    return a, [(elements[i * len(elements) // len(sites)], x * a, y * a, z * a) for i, (x, y, z) in enumerate(sites)]


BOX = 10.0  # edge of the cubic cell of the molecules in Angstrom
# name: (cell edge in Angstrom, atoms, multiplicity)
SYSTEMS = {}
for name, el, a in [("C_diamond", ["C"], 3.567), ("Si_diamond", ["Si"], 5.431), ("Ge_diamond", ["Ge"], 5.658),
                    ("Sn_alpha", ["Sn"], 6.489), ("SiC", ["Si", "C"], 4.360), ("BN", ["B", "N"], 3.615),
                    ("GaAs", ["Ga", "As"], 5.653), ("GaP", ["Ga", "P"], 5.451), ("AlAs", ["Al", "As"], 5.661),
                    ("InSb", ["In", "Sb"], 6.479), ("ZnS", ["Zn", "S"], 5.410)]:
    SYSTEMS[name] = crystal(DIAMOND, el, a) + (1,)
for name, el, a in [("MgO", ["Mg", "O"], 4.212), ("NaCl", ["Na", "Cl"], 5.640), ("LiF", ["Li", "F"], 4.030),
                    ("PbS", ["Pb", "S"], 5.936)]:
    SYSTEMS[name] = crystal(ROCKSALT, el, a) + (1,)
for name, el, a in [("Al_fcc", ["Al"], 4.050), ("Cu_fcc", ["Cu"], 3.610)]:
    SYSTEMS[name] = crystal(FCC, el, a) + (1,)
SYSTEMS["H2O"] = (BOX, [("O", 0, 0, 0.1173), ("H", 0, 0.7572, -0.4692), ("H", 0, -0.7572, -0.4692)], 1)
SYSTEMS["N2"] = (BOX, [("N", 0, 0, 0), ("N", 0, 0, 1.098)], 1)
SYSTEMS["O2_triplet"] = (BOX, [("O", 0, 0, 0), ("O", 0, 0, 1.208)], 3)
SYSTEMS["NO_doublet"] = (BOX, [("N", 0, 0, 0), ("O", 0, 0, 1.151)], 2)
SYSTEMS["CH3_doublet"] = (BOX, [("C", 0, 0, 0), ("H", 1.079, 0, 0), ("H", -0.5395, 0.9344, 0),
                                ("H", -0.5395, -0.9344, 0)], 2)

TEMPERATURES = [300, 3000]  # K; 300 K is the CP2K default of ELECTRONIC_TEMPERATURE

CH2 = [("C", 0, 0, 0), ("H", 0, 0.8620, 0.6790), ("H", 0, -0.8620, 0.6790)]
# name: (cell edge, atoms, (multiplicity, charge) of the first run, (multiplicity, charge) of the restart)
STATE_CHANGES = {
    "O2_singlet_to_triplet": (BOX, SYSTEMS["O2_triplet"][1], (1, 0), (3, 0)),
    "O2_triplet_to_singlet": (BOX, SYSTEMS["O2_triplet"][1], (3, 0), (1, 0)),
    "CH2_singlet_to_triplet": (BOX, CH2, (1, 0), (3, 0)),
    "H2O_neutral_to_cation": (BOX, SYSTEMS["H2O"][1], (1, 0), (2, 1)),
    "N2_neutral_to_cation": (BOX, SYSTEMS["N2"][1], (1, 0), (2, 1)),
    "NO_doublet_to_cation": (BOX, SYSTEMS["NO_doublet"][1], (2, 0), (1, 1)),
    "NO_doublet_to_quartet": (BOX, SYSTEMS["NO_doublet"][1], (2, 0), (4, 0)),
    "Si_diamond_singlet_to_triplet": SYSTEMS["Si_diamond"][:2] + ((1, 0), (3, 0)),
}
FEWER_MOS_ON_FILE = {"N2_uks_cation_to_neutral": (BOX, SYSTEMS["N2"][1], (2, 1), (1, 0))}


def scf_section(mode, temperature):
    if mode == "first" and temperature is None:
        return """      SCF_GUESS ATOMIC
      &OT ON
        MINIMIZER DIIS
        PRECONDITIONER FULL_ALL
      &END OT
      &OUTER_SCF
        EPS_SCF 1.0E-6
        MAX_SCF 20
      &END OUTER_SCF"""
    if mode == "first":
        return f"""      SCF_GUESS ATOMIC
      ADDED_MOS 20
      &DIAGONALIZATION
      &END DIAGONALIZATION
      &MIXING
        METHOD BROYDEN_MIXING
        ALPHA 0.2
        BETA 0.5
      &END MIXING
      &SMEAR ON
        METHOD FERMI_DIRAC
        ELECTRONIC_TEMPERATURE [K] {temperature}
      &END SMEAR"""
    if mode == "restart_ot":
        return """      SCF_GUESS RESTART
      &OT ON
        MINIMIZER DIIS
        PRECONDITIONER FULL_ALL
      &END OT"""
    return """      SCF_GUESS RESTART
      &DIAGONALIZATION
      &END DIAGONALIZATION
      &MIXING
        METHOD BROYDEN_MIXING
        ALPHA 0.2
        BETA 0.5
      &END MIXING"""


def cp2k_input(mode, a, atoms, state, temperature, always_uks=False):
    multiplicity, charge = state
    kinds = "\n".join(f"""    &KIND {el}
      BASIS_SET DZVP-MOLOPT-SR-GTH
      POTENTIAL GTH-PBE
    &END KIND""" for el in sorted({atom[0] for atom in atoms}))
    coord = "\n".join(f"      {el} {x:.6f} {y:.6f} {z:.6f}" for el, x, y, z in atoms)
    spin = f"    UKS\n    MULTIPLICITY {multiplicity}\n" if multiplicity > 1 or always_uks else ""
    spin += f"    CHARGE {charge}\n" if charge != 0 else ""
    restart = "" if mode == "first" else "    WFN_RESTART_FILE_NAME first-RESTART.wfn\n"
    eps_scf = "1.0E-6" if mode == "first" and temperature is None else "1.0E-8"
    return f"""&GLOBAL
  PROJECT {mode}
  RUN_TYPE ENERGY
  PRINT_LEVEL LOW
&END GLOBAL
&FORCE_EVAL
  METHOD Quickstep
  &DFT
    BASIS_SET_FILE_NAME BASIS_MOLOPT
    POTENTIAL_FILE_NAME GTH_POTENTIALS
{spin}{restart}    &MGRID
      CUTOFF 400
      REL_CUTOFF 50
    &END MGRID
    &QS
      EPS_DEFAULT 1.0E-10
    &END QS
    &SCF
      EPS_SCF {eps_scf}
      MAX_SCF 200
{scf_section(mode, temperature)}
    &END SCF
    &XC
      &XC_FUNCTIONAL PBE
      &END XC_FUNCTIONAL
    &END XC
  &END DFT
  &SUBSYS
    &CELL
      ABC {a} {a} {a}
    &END CELL
    &COORD
{coord}
    &END COORD
{kinds}
  &END SUBSYS
&END FORCE_EVAL
"""


def write_case(folder, a, atoms, first_state, restart_state, temperature, always_uks=False):
    os.makedirs(folder, exist_ok=True)
    for mode in ("first", "restart_ot", "restart_diag"):
        state = first_state if mode == "first" else restart_state
        with open(os.path.join(folder, mode + ".inp"), "w") as f:
            f.write(cp2k_input(mode, a, atoms, state, temperature, always_uks))


for name, (a, atoms, multiplicity) in SYSTEMS.items():
    for temperature in TEMPERATURES:
        write_case(f"{name}_T{temperature}", a, atoms, (multiplicity, 0), (multiplicity, 0), temperature)
for name, (a, atoms, first_state, restart_state) in STATE_CHANGES.items():
    write_case(name, a, atoms, first_state, restart_state, None)
    if name != "NO_doublet_to_quartet":
        system, states = name.split("_", 1) if not name.startswith("Si_diamond") else ("Si_diamond", name[11:])
        write_case(f"{system}_uks_{states}", a, atoms, first_state, restart_state, None, always_uks=True)
for name, (a, atoms, first_state, restart_state) in FEWER_MOS_ON_FILE.items():
    write_case(name, a, atoms, first_state, restart_state, None, always_uks=True)

# Group 5: restarts that reach other lines of the restart reader than groups 1 to 4


def write_inputs(folder, inputs):
    os.makedirs(folder, exist_ok=True)
    for mode, text in inputs.items():
        with open(os.path.join(folder, mode + ".inp"), "w") as f:
            f.write(text)


# spin-restricted file written with smearing at 3000 K, spin-unrestricted restart without smearing
for name in ("Si_diamond", "H2O", "MgO"):
    a, atoms, _ = SYSTEMS[name]
    write_inputs(f"{name}_T3000_rks_to_uks",
                 {"first": cp2k_input("first", a, atoms, (1, 0), 3000),
                  "restart_ot": cp2k_input("restart_ot", a, atoms, (1, 0), None, always_uks=True),
                  "restart_diag": cp2k_input("restart_diag", a, atoms, (1, 0), None, always_uks=True)})
# the restart has no electron of one spin, but one MO of that spin (ADDED_MOS 1) and the file has more occupied ones
H2 = [("H", 0, 0, 0), ("H", 0, 0, 0.741)]
write_inputs("H2_uks_T5000_singlet_to_triplet",
             {"first": cp2k_input("first", BOX, H2, (1, 0), 5000, always_uks=True).replace("ADDED_MOS 20", "ADDED_MOS 4"),
              "restart_ot": cp2k_input("restart_ot", BOX, H2, (3, 0), None),
              "restart_diag": cp2k_input("restart_diag", BOX, H2, (3, 0), None).replace(
                  "SCF_GUESS RESTART", "SCF_GUESS RESTART\n      ADDED_MOS 1")})
# real-time propagation of the H2O cation with projection on the MOs of neutral H2O, read by the same routine:
# the file has 4 occupied MOs of the second spin, the cation 3
PROJECTION = """    &REAL_TIME_PROPAGATION
      EPS_ITER 1.0E-9
      INITIAL_WFN SCF_WFN
      MAT_EXP TAYLOR
      MAX_ITER 20
      &PRINT
        &PROJECTION_MO
          REF_MO_FILE_NAME first-RESTART.wfn
          REF_MO_INDEX 1 2 3
          REF_MO_SPIN 2
          TD_MO_INDEX 1 2 3
          TD_MO_SPIN 2
          &PRINT
            &EACH
              MD 1
            &END EACH
          &END PRINT
        &END PROJECTION_MO
      &END PRINT
    &END REAL_TIME_PROPAGATION
    &MGRID"""
MD = """&MOTION
  &MD
    ENSEMBLE NVE
    STEPS 2
    TIMESTEP [fs] 0.0005
  &END MD
&END MOTION
&FORCE_EVAL"""
H2O = SYSTEMS["H2O"][1]
write_inputs("H2O_uks_projection_of_cation_on_neutral",
             {"first": cp2k_input("first", BOX, H2O, (1, 0), None, always_uks=True),
              "projection": cp2k_input("first", BOX, H2O, (2, 1), None).replace("PROJECT first", "PROJECT projection").replace(
                  "RUN_TYPE ENERGY", "RUN_TYPE RT_PROPAGATION").replace("    &MGRID", PROJECTION).replace("&FORCE_EVAL", MD, 1)})

# Group 6: neutral spin-unrestricted run with smearing (300 K, one added MO per spin) from the file of the anion whose first
# spin has two more electrons and whose second spin has one electron less than the neutral system (two added MOs per spin)
SMEARING_300_K = """      &END MIXING
      &SMEAR ON
        METHOD FERMI_DIRAC
        ELECTRONIC_TEMPERATURE [K] 300
      &END SMEAR"""
ANION_TO_NEUTRAL_SMEARING = ["H2O", "N2", "O2_triplet", "NO_doublet", "CH3_doublet", "Si_diamond"]
for name in ANION_TO_NEUTRAL_SMEARING:
    a, atoms, multiplicity = SYSTEMS[name]
    diagonalisation = cp2k_input("restart_diag", a, atoms, (multiplicity, 0), None, always_uks=True)
    restart = diagonalisation.replace("SCF_GUESS RESTART", "SCF_GUESS RESTART\n      ADDED_MOS 1").replace(
        "      &END MIXING", SMEARING_300_K)
    anion = cp2k_input("restart_diag", a, atoms, (multiplicity + 3, -1), None, always_uks=True)
    without_file = "    WFN_RESTART_FILE_NAME first-RESTART.wfn\n"
    write_inputs(f"{name.split('_')[0]}_uks_anion_to_neutral_smearing",
                 {"first": anion.replace("PROJECT restart_diag", "PROJECT first").replace(without_file, "").replace(
                     "SCF_GUESS RESTART", "SCF_GUESS ATOMIC\n      ADDED_MOS 2"),
                  "restart_diag": restart,
                  "reference_atomic_guess": restart.replace("PROJECT restart_diag", "PROJECT reference_atomic_guess").replace(
                      without_file, "").replace("SCF_GUESS RESTART", "SCF_GUESS ATOMIC")})

# Group 7: restart with smearing at 3000 K and 2 added MOs from a file written with smearing at 3000 K and 20 added MOs
SMEARING_3000_K_2_ADDED_MOS = SMEARING_300_K.replace("[K] 300", "[K] 3000")
# (system, first run spin-unrestricted, restart spin-unrestricted)
SMEARING_FEWER_ADDED_MOS = [("O2_triplet", True, True), ("NO_doublet", True, True), ("Si_diamond", True, True),
                            ("Al_fcc", True, True), ("H2O", False, False), ("Si_diamond", False, False),
                            ("H2O", False, True)]
for name, first_uks, restart_uks in SMEARING_FEWER_ADDED_MOS:
    a, atoms, multiplicity = SYSTEMS[name]
    restart = cp2k_input("restart_diag", a, atoms, (multiplicity, 0), None, always_uks=restart_uks).replace(
        "SCF_GUESS RESTART", "SCF_GUESS RESTART\n      ADDED_MOS 2").replace("      &END MIXING", SMEARING_3000_K_2_ADDED_MOS)
    spin = "uks" if first_uks else "rks_to_uks" if restart_uks else "rks"
    system = name.replace("_triplet", "").replace("_doublet", "")
    write_inputs(f"{system}_T3000_{spin}_smearing_fewer_added_mos",
                 {"first": cp2k_input("first", a, atoms, (multiplicity, 0), 3000, always_uks=first_uks),
                  "restart_diag": restart,
                  "reference_atomic_guess": restart.replace("PROJECT restart_diag", "PROJECT reference_atomic_guess").replace(
                      "    WFN_RESTART_FILE_NAME first-RESTART.wfn\n", "").replace("SCF_GUESS RESTART", "SCF_GUESS ATOMIC")})

# Group 8: single runs of other code that reads a wavefunction file with the same routine
PROPAGATION_FROM_FILE = """    &REAL_TIME_PROPAGATION
      EPS_ITER 1.0E-9
      INITIAL_WFN RESTART_WFN
      MAT_EXP TAYLOR
      MAX_ITER 20
    &END REAL_TIME_PROPAGATION
    &MGRID"""


def propagation(text, block):
    return text.replace("RUN_TYPE ENERGY", "RUN_TYPE RT_PROPAGATION").replace("    &MGRID", block).replace("&FORCE_EVAL", MD, 1)


def check(text):
    return text.replace("PROJECT restart_ot", "PROJECT check").replace("PROJECT restart_diag", "PROJECT check").replace(
        "PROJECT first", "PROJECT check").replace("PROJECT projection", "PROJECT check")


# real-time propagation that starts from the MOs of a file written with smearing at 3000 K (no SCF before the propagation)
write_inputs("check_H2O_T3000_propagation_from_file",
             {"first": cp2k_input("first", BOX, H2O, (1, 0), 3000),
              "check": check(propagation(cp2k_input("restart_ot", BOX, H2O, (1, 0), None), PROPAGATION_FROM_FILE))})
# the same for a triplet from the file of the singlet: the file has one occupied MO of the second spin too many and one
# of the first spin too few
write_inputs("check_CH2_uks_singlet_to_triplet_propagation_from_file",
             {"first": cp2k_input("first", BOX, CH2, (1, 0), None, always_uks=True),
              "check": check(propagation(cp2k_input("restart_ot", BOX, CH2, (3, 0), None), PROPAGATION_FROM_FILE))})
# restart of a real-time propagation from its own restart file, which has more occupied MOs than the new run has MOs
WRITE_PROPAGATION_RESTART = PROPAGATION_FROM_FILE.replace("RESTART_WFN", "SCF_WFN").replace(
    "    &END REAL_TIME_PROPAGATION", """      &PRINT
        &RESTART
          &EACH
            MD 1
          &END EACH
        &END RESTART
      &END PRINT
    &END REAL_TIME_PROPAGATION""")
write_inputs("check_H2O_T3000_propagation_restart",
             {"first": propagation(cp2k_input("first", BOX, H2O, (1, 0), 3000), WRITE_PROPAGATION_RESTART),
              "check": check(propagation(cp2k_input("restart_ot", BOX, H2O, (1, 0), None).replace(
                  "first-RESTART.wfn", "first-RESTART.rtpwfn"), PROPAGATION_FROM_FILE.replace("RESTART_WFN", "RT_RESTART")))})
# MO projection as in group 5 with a negative number of additional reference MOs
write_inputs("check_H2O_uks_projection_negative_ref_add_lumo",
             {"first": cp2k_input("first", BOX, H2O, (1, 0), None, always_uks=True),
              "check": check(cp2k_input("first", BOX, H2O, (2, 1), None).replace("RUN_TYPE ENERGY", "RUN_TYPE RT_PROPAGATION").replace(
                  "    &MGRID", PROJECTION.replace("REF_MO_FILE_NAME", "REF_ADD_LUMO -1\n          REF_MO_FILE_NAME")).replace(
                  "&FORCE_EVAL", MD, 1))})
# spin-unrestricted restart with smearing and a fixed magnetic moment from a file with more added MOs
a, atoms, multiplicity = SYSTEMS["O2_triplet"]
write_inputs("check_O2_T3000_uks_smearing_fixed_magnetic_moment",
             {"first": cp2k_input("first", a, atoms, (multiplicity, 0), 3000),
              "check": check(cp2k_input("restart_diag", a, atoms, (multiplicity, 0), None).replace(
                  "SCF_GUESS RESTART", "SCF_GUESS RESTART\n      ADDED_MOS 2").replace(
                  "      &END MIXING", SMEARING_3000_K_2_ADDED_MOS.replace(
                      "        METHOD FERMI_DIRAC", "        METHOD FERMI_DIRAC\n        FIXED_MAGNETIC_MOMENT 2")))})
# GFN1-xTB (the overlap matrix of the MOs is not used for their orthonormalisation): smearing at 3000 K, then OT without smearing
a, atoms, _ = SYSTEMS["Si_diamond"]


def xtb(text):
    kinds = text[text.index("    &KIND"):text.index("  &END SUBSYS")]
    return text.replace(kinds, "").replace("      EPS_DEFAULT 1.0E-10\n", """      EPS_DEFAULT 1.0E-10
      METHOD XTB
      &XTB
        DO_EWALD T
        GFN_TYPE 1
      &END XTB
""")


write_inputs("check_Si_diamond_T3000_xtb",
             {"first": xtb(cp2k_input("first", a, atoms, (1, 0), 3000)),
              "check": check(xtb(cp2k_input("restart_ot", a, atoms, (1, 0), None)))})
NUMBER_OF_CHECKS = 6

print(len(SYSTEMS) * len(TEMPERATURES), "cases with smearing,", len(STATE_CHANGES), "cases with a change of state,",
      len(STATE_CHANGES) - 1, "of them repeated spin-unrestricted,", len(FEWER_MOS_ON_FILE), "with fewer MOs on the file,", 5, "further cases,", len(ANION_TO_NEUTRAL_SMEARING),
      "spin-unrestricted restarts with smearing from an anion file,", len(SMEARING_FEWER_ADDED_MOS),
      "restarts with smearing and fewer added MOs,", NUMBER_OF_CHECKS, "single checks")
