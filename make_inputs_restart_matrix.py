#!/usr/bin/env python3
"""Restart matrix for CP2K issue 6535: restarts from files written with smearing for many SCF setups.

Layout of cases_restart_matrix/:
  <system>__<first run>/first.inp           writes first-RESTART.wfn (Gamma point) or first-RESTART.kp (k-points)
  <system>__<first run>/<restart>.inp       restart from that file
  references/<system>/<restart>.inp         the same restart input with SCF_GUESS ATOMIC (reference energy)
The first runs use diagonalisation with smearing; their smearing method, mixing method and ADDED_MOS are in the
folder name. The set is not a full product: every system has one first run with Fermi-Dirac smearing at 3000 K
and three first runs whose smearing method, mixing method and ADDED_MOS rotate through the lists below; every first
run is restarted with OT (DIIS, FULL_ALL) and with diagonalisation (Broyden mixing, no added MOs), both without
smearing, and with further restart settings that rotate through RESTARTS_ROTATING. All rotations are fixed counters,
nothing is drawn at random. The set of cases is fixed here, before any run; restart_matrix_plan.md lists it.
"""
import itertools
import os

OUT = "cases_restart_matrix"
BOX = 10.0  # edge of the cubic cell of the molecules in Angstrom

DIAMOND = [(0, 0, 0), (0, .5, .5), (.5, 0, .5), (.5, .5, 0),
           (.25, .25, .25), (.25, .75, .75), (.75, .25, .75), (.75, .75, .25)]
ROCKSALT = [(0, 0, 0), (0, .5, .5), (.5, 0, .5), (.5, .5, 0),
            (.5, .5, .5), (.5, 0, 0), (0, .5, 0), (0, 0, .5)]
FCC = [(0, 0, 0), (0, .5, .5), (.5, 0, .5), (.5, .5, 0)]


def cubic(sites, elements, a):
    return (a, a, a), [(elements[i * len(elements) // len(sites)], x * a, y * a, z * a) for i, (x, y, z) in enumerate(sites)]


H2O = [("O", 0, 0, 0.1173), ("H", 0, 0.7572, -0.4692), ("H", 0, -0.7572, -0.4692)]
# graphene, rectangular cell with 8 atoms (C-C distance 1.42 Angstrom), 12 Angstrom between the layers
GRAPHENE = [("C", x + shift, y, 0.0) for shift in (0.0, 2.46)
            for x, y in ((0.0, 0.0), (1.23, 0.71), (1.23, 2.13), (0.0, 2.84))]

# name: cell (Angstrom), atoms, multiplicity, electronic-structure method, valence electrons, k-point mesh or None
SYSTEMS = {
    "H2O": ((BOX,) * 3, H2O, 1, "gpw", 8, None),
    "O2_triplet": ((BOX,) * 3, [("O", 0, 0, 0), ("O", 0, 0, 1.208)], 3, "gpw", 12, None),
    "NO_doublet": ((BOX,) * 3, [("N", 0, 0, 0), ("O", 0, 0, 1.151)], 2, "gpw", 11, None),
    "Si8": cubic(DIAMOND, ["Si"], 5.431) + (1, "gpw", 32, "2 2 2"),
    "MgO8": cubic(ROCKSALT, ["Mg", "O"], 4.212) + (1, "gpw", 64, "2 2 2"),
    "Al4": cubic(FCC, ["Al"], 4.050) + (1, "gpw", 12, "2 2 2"),
    "Cu4": cubic(FCC, ["Cu"], 3.610) + (1, "gpw", 44, "2 2 2"),
    "graphene8": ((4.92, 4.26, 12.0), GRAPHENE, 1, "gpw", 32, "2 2 1"),
    "H2O_gapw_all_electron": ((BOX,) * 3, H2O, 1, "gapw", 10, None),
    "Si8_xtb": cubic(DIAMOND, ["Si"], 5.431) + (1, "xtb", 32, "2 2 2"),
    "H2O_pbe0_admm": ((BOX,) * 3, H2O, 1, "admm", 8, None),
    # added after the review of the plan: orthogonal basis (PM6) and SCC-DFTB
    "H2O_pm6": ((BOX,) * 3, H2O, 1, "pm6", 8, None),
    "O2_triplet_pm6": ((BOX,) * 3, [("O", 0, 0, 0), ("O", 0, 0, 1.208)], 3, "pm6", 12, None),
    "H2O_scc_dftb": ((BOX,) * 3, H2O, 1, "dftb", 8, None),
}
# methods that mix atomic charges: only these mixing methods exist for them (qs_charge_mixing.F)
CHARGE_MIXING_METHODS = ["xtb", "dftb"]
CHARGE_MIXING = ["BROYDEN_MIXING", "DIRECT_P_MIXING", "MODIFIED_BROYDEN_MIXING"]
# semi-empirical methods mix the density matrix: only DIRECT_P_MIXING exists for them (qs_mixing_utils.F)
FIRST_RUN_MIXING = {"pm6": "DIRECT_P_MIXING"}
# systems with only the first run "Fermi-Dirac 3000 K, Broyden mixing, ADDED_MOS 20"
ONLY_3000K_SYSTEMS = ["H2O_pm6", "O2_triplet_pm6", "H2O_scc_dftb"]
# closed-shell systems that are also run spin-unrestricted (multiplicity 1)
SPIN_UNRESTRICTED_COPIES = ["H2O", "Si8", "Al4"]

SMEARING = {  # widths in Hartree
    "fermi_dirac_300K": "METHOD FERMI_DIRAC\n        ELECTRONIC_TEMPERATURE [K] 300",
    "fermi_dirac_3000K": "METHOD FERMI_DIRAC\n        ELECTRONIC_TEMPERATURE [K] 3000",
    "gaussian_0.002": "METHOD GAUSSIAN\n        SIGMA 0.002",
    "gaussian_0.02": "METHOD GAUSSIAN\n        SIGMA 0.02",
    "methfessel_paxton_0.005": "METHOD METHFESSEL_PAXTON\n        SIGMA 0.005",
    "methfessel_paxton_0.02": "METHOD METHFESSEL_PAXTON\n        SIGMA 0.02",
    "marzari_vanderbilt_0.005": "METHOD MARZARI_VANDERBILT\n        SIGMA 0.005",
    "marzari_vanderbilt_0.02": "METHOD MARZARI_VANDERBILT\n        SIGMA 0.02",
    "energy_window_0.02": "METHOD ENERGY_WINDOW\n        WINDOW_SIZE 0.02",
}
SMEARING_ROTATING = [name for name in SMEARING if name != "fermi_dirac_3000K"]
MIXING = ["BROYDEN_MIXING", "DIRECT_P_MIXING", "KERKER_MIXING", "PULAY_MIXING", "MULTISECANT_MIXING",
          "MODIFIED_BROYDEN_MIXING", "NEW_PULAY_MIXING"]
ADDED_MOS = [5, 20]
# METHOD LIST: occupied MOs of the closed-shell system minus one doubly occupied, then 1.5 and 0.5; ADDED_MOS 1
LIST_SYSTEMS = ["H2O", "Si8", "Al4"]
# systems whose 3000 K file is also given to code that reads it without a following SCF
REAL_TIME_PROPAGATION_SYSTEMS = ["H2O", "O2_triplet", "Si8"]


def mixing(method):
    return f"""      &MIXING
        METHOD {method}
        ALPHA 0.2
        BETA 0.5
        NBUFFER 8
      &END MIXING"""


def diagonalisation(method="BROYDEN_MIXING", added_mos=0, smearing=None, algorithm=None, mom=None):
    """mom: None, or the index of the highest occupied alpha MO, which the maximum overlap method empties"""
    text = f"      ADDED_MOS {added_mos}\n" if added_mos else ""
    text += "      &DIAGONALIZATION\n"
    if algorithm == "DAVIDSON":
        text += "        ALGORITHM DAVIDSON\n        &DAVIDSON\n        &END DAVIDSON\n"
    elif algorithm == "LANCZOS":
        text += "        ALGORITHM LANCZOS\n        &KRYLOV\n        &END KRYLOV\n"
    elif algorithm == "OT":
        text += ("        ALGORITHM OT\n        &OT\n          MINIMIZER CG\n          PRECONDITIONER FULL_ALL\n"
                 "        &END OT\n")
    text += "      &END DIAGONALIZATION\n" + mixing(method)
    if smearing:
        text += f"\n      &SMEAR ON\n        {smearing}\n      &END SMEAR"
    if mom:
        text += f"\n      &MOM ON\n        DEOCC_ALPHA {mom}\n        OCC_ALPHA {mom + 1}\n      &END MOM"
    return text


def ot(minimizer, preconditioner, added_mos=0, algorithm=None, outer_scf=False, rotation=False):
    """added_mos > 0: OT with ROTATION; outer_scf: 15 inner steps per outer step"""
    text = f"      ADDED_MOS {added_mos}\n" if added_mos else ""
    text += f"      &OT ON\n        MINIMIZER {minimizer}\n        PRECONDITIONER {preconditioner}\n"
    text += "        ROTATION\n" if added_mos or rotation else ""
    text += f"        ALGORITHM {algorithm}\n" if algorithm else ""
    text += "      &END OT"
    if outer_scf:
        text += "\n      &OUTER_SCF\n        EPS_SCF 1.0E-8\n        MAX_SCF 20\n      &END OUTER_SCF"
    return text


# restart settings at the Gamma point: name -> (SCF guess, rest of the SCF section)
RESTARTS_ALWAYS = {
    "ot_diis_full_all": ("RESTART", ot("DIIS", "FULL_ALL")),
    "diag_broyden": ("RESTART", diagonalisation("BROYDEN_MIXING")),
}
RESTARTS_ROTATING = {
    "ot_cg_full_all": ("RESTART", ot("CG", "FULL_ALL")),
    "ot_diis_full_single_inverse": ("RESTART", ot("DIIS", "FULL_SINGLE_INVERSE")),
    "ot_cg_full_kinetic": ("RESTART", ot("CG", "FULL_KINETIC")),
    "ot_broyden_full_single_inverse": ("RESTART", ot("BROYDEN", "FULL_SINGLE_INVERSE")),
    "diag_direct_p": ("RESTART", diagonalisation("DIRECT_P_MIXING")),
    "diag_kerker": ("RESTART", diagonalisation("KERKER_MIXING")),
    "diag_pulay": ("RESTART", diagonalisation("PULAY_MIXING")),
    "diag_multisecant": ("RESTART", diagonalisation("MULTISECANT_MIXING")),
    "diag_broyden_added_mos_5": ("RESTART", diagonalisation("BROYDEN_MIXING", added_mos=5)),
    "diag_davidson": ("RESTART", diagonalisation("BROYDEN_MIXING", algorithm="DAVIDSON")),
    "diag_lanczos": ("RESTART", diagonalisation("BROYDEN_MIXING", algorithm="LANCZOS")),
    "diag_ot": ("RESTART", diagonalisation("BROYDEN_MIXING", algorithm="OT")),
    "smearing_fermi_dirac_300K_added_mos_2": ("RESTART", diagonalisation("BROYDEN_MIXING", 2, SMEARING["fermi_dirac_300K"])),
    "smearing_gaussian_0.002_added_mos_2": ("RESTART", diagonalisation("BROYDEN_MIXING", 2, SMEARING["gaussian_0.002"])),
    "history_restart_ot_diis_full_all": ("HISTORY_RESTART", ot("DIIS", "FULL_ALL")),
}
# restart settings with k-points (diagonalisation only)
KPOINT_MIXING_ROTATING = ["DIRECT_P_MIXING", "KERKER_MIXING", "PULAY_MIXING", "MULTISECANT_MIXING"]
KPOINT_SMEARING_ROTATING = ["gaussian_0.002", "methfessel_paxton_0.02", "marzari_vanderbilt_0.02", "fermi_dirac_300K"]
KPOINT_GAMMA_SCHEME_SYSTEMS = ["Si8", "MgO8", "Al4"]


def kinds(atoms, method, basis_set="DZVP-MOLOPT-SR-GTH"):
    if method in ("xtb", "pm6", "dftb"):
        return ""
    basis = {"gapw": "      BASIS_SET 6-31Gx\n      POTENTIAL ALL",
             "admm": "      BASIS_SET DZVP-MOLOPT-SR-GTH\n      BASIS_SET AUX_FIT cFIT3\n      POTENTIAL GTH-PBE"
             }.get(method, f"      BASIS_SET {basis_set}\n      POTENTIAL GTH-PBE")
    return "\n".join(f"    &KIND {el}\n{basis}\n    &END KIND" for el in sorted({atom[0] for atom in atoms})) + "\n"


def cp2k_input(project, system, scf_guess, scf, spin_unrestricted=False, kpoints=None, restart_file=None,
               real_time_propagation=None, state=None, roks=False, basis_set="DZVP-MOLOPT-SR-GTH",
               geometry_optimisation=False, admm_purification="NONE", outer_scf=False):
    """real_time_propagation: None, or the INITIAL_WFN of a real-time propagation of two steps;
    state: None, or (multiplicity, charge) instead of the multiplicity of SYSTEMS and charge 0;
    outer_scf: MAX_SCF 15 for the inner loop"""
    cell, atoms, multiplicity, method, _, _ = SYSTEMS[system]
    multiplicity, charge = state or (multiplicity, 0)
    files = {"gapw": "    BASIS_SET_FILE_NAME EMSL_BASIS_SETS\n    POTENTIAL_FILE_NAME POTENTIAL\n",
             "admm": "    BASIS_SET_FILE_NAME BASIS_MOLOPT\n    BASIS_SET_FILE_NAME BASIS_ADMM\n"
                     "    POTENTIAL_FILE_NAME GTH_POTENTIALS\n",
             "xtb": "", "pm6": "", "dftb": ""
             }.get(method, "    BASIS_SET_FILE_NAME BASIS_MOLOPT\n    POTENTIAL_FILE_NAME GTH_POTENTIALS\n")
    if roks:
        spin = f"    ROKS\n    MULTIPLICITY {multiplicity}\n"
    else:
        spin = f"    UKS\n    MULTIPLICITY {multiplicity}\n" if multiplicity > 1 or spin_unrestricted else ""
    spin += f"    CHARGE {charge}\n" if charge else ""
    restart = f"    WFN_RESTART_FILE_NAME {restart_file}\n" if restart_file else ""
    qs = {"gapw": "      METHOD GAPW\n",
          "xtb": "      METHOD xTB\n      &xTB\n        GFN_TYPE 1\n        DO_EWALD T\n      &END xTB\n",
          "pm6": "      METHOD PM6\n      &SE\n      &END SE\n",
          "dftb": """      METHOD DFTB
      &DFTB
        SELF_CONSISTENT T
        DISPERSION F
        DO_EWALD T
        &PARAMETER
          PARAM_FILE_PATH DFTB/scc
          PARAM_FILE_NAME scc_parameter
        &END PARAMETER
      &END DFTB
"""}.get(method, "")
    admm = f"""    &AUXILIARY_DENSITY_MATRIX_METHOD
      METHOD BASIS_PROJECTION
      ADMM_PURIFICATION_METHOD {admm_purification}
    &END AUXILIARY_DENSITY_MATRIX_METHOD
""" if method == "admm" else ""
    xc = {"xtb": "", "pm6": "", "dftb": "",
          "admm": """    &XC
      &XC_FUNCTIONAL
        &PBE
          SCALE_X 0.75
          SCALE_C 1.0
        &END PBE
      &END XC_FUNCTIONAL
      &HF
        FRACTION 0.25
        &SCREENING
          EPS_SCHWARZ 1.0E-7
        &END SCREENING
        &INTERACTION_POTENTIAL
          POTENTIAL_TYPE TRUNCATED
          CUTOFF_RADIUS 4.0
          T_C_G_DATA t_c_g.dat
        &END INTERACTION_POTENTIAL
      &END HF
    &END XC
"""}.get(method, "    &XC\n      &XC_FUNCTIONAL PBE\n      &END XC_FUNCTIONAL\n    &END XC\n")
    kpoint_section = f"    &KPOINTS\n      SCHEME {kpoints}\n    &END KPOINTS\n" if kpoints else ""
    propagation = f"""    &REAL_TIME_PROPAGATION
      INITIAL_WFN {real_time_propagation}
      MAX_ITER 50
      EPS_ITER 1.0E-9
    &END REAL_TIME_PROPAGATION
""" if real_time_propagation else ""
    motion = """&MOTION
  &MD
    ENSEMBLE NVE
    STEPS 2
    TIMESTEP [fs] 0.01
  &END MD
&END MOTION
""" if real_time_propagation else """&MOTION
  &GEO_OPT
    MAX_ITER 2
  &END GEO_OPT
&END MOTION
""" if geometry_optimisation else ""
    run_type = "RT_PROPAGATION" if real_time_propagation else "GEO_OPT" if geometry_optimisation else "ENERGY"
    cell_periodicity = "      PERIODIC NONE\n" if method == "pm6" else ""
    coord = "\n".join(f"      {el} {x:.6f} {y:.6f} {z:.6f}" for el, x, y, z in atoms)
    return f"""&GLOBAL
  PROJECT {project}
  RUN_TYPE {run_type}
  PRINT_LEVEL LOW
&END GLOBAL
{motion}&FORCE_EVAL
  METHOD Quickstep
  &DFT
{files}{spin}{restart}{admm}{kpoint_section}{propagation}    &MGRID
      CUTOFF 400
      REL_CUTOFF 50
    &END MGRID
    &QS
      EPS_DEFAULT 1.0E-10
{qs}    &END QS
    &SCF
      EPS_SCF {"1.0E-7" if project == "first" else "1.0E-8"}
      MAX_SCF {15 if outer_scf else 200}
      SCF_GUESS {scf_guess}
{scf}
    &END SCF
{xc}    &PRINT
      &MULLIKEN ON
      &END MULLIKEN
    &END PRINT
  &END DFT
  &SUBSYS
    &CELL
      ABC {cell[0]} {cell[1]} {cell[2]}
{cell_periodicity}    &END CELL
    &COORD
{coord}
    &END COORD
{kinds(atoms, method, basis_set)}  &END SUBSYS
&END FORCE_EVAL
"""


plan = []  # (case folder, first-run description, [restart names])
restarts_of_case = {}  # case folder -> its restart settings
cases = []  # (case folder, restart, class of the restart, what is expected)

REFERENCE = "energy and electron number of the reference"
STOPS = "stops with an error message"
ONE_STEP = "reads the file, then one SCF step and 'SCF run NOT converged'"


def write(path, text):
    os.makedirs(os.path.dirname(path), exist_ok=True)
    # a reference is shared by all cases of a system with the same restart setting: it has to be the same input
    assert not os.path.exists(path) or open(path).read() == text, path
    with open(path, "w") as f:
        f.write(text)


def setting(scf, guess="RESTART", kpoints=None, extension="wfn", restart_class=None, expected=REFERENCE, **options):
    """one restart: SCF section, SCF guess, k-points of the restart, extension of the file it reads, class and
    expected outcome for the table, further options of cp2k_input"""
    return dict(scf=scf, guess=guess, kpoints=kpoints, extension=extension, restart_class=restart_class,
                expected=expected, options=options)


def add_case(system, label, first_scf, restarts, spin_unrestricted=False, kpoints=None, description="",
             first_state=None, restart_class="smearing -> no smearing, Gamma point"):
    """restarts: name -> setting(); first_state: None, or (multiplicity, charge) of the first run if it differs from
    the restart; restart_class: class of the restarts that do not name their own"""
    reference_system = system + ("_spin_unrestricted" if spin_unrestricted else "")
    case = f"{reference_system}__{label}"
    write(f"{OUT}/{case}/first.inp",
          cp2k_input("first", system, "ATOMIC", first_scf, spin_unrestricted, kpoints, state=first_state))
    for name, r in restarts.items():
        options = dict(r["options"])
        unrestricted = options.pop("spin_unrestricted", spin_unrestricted)
        propagation = options.pop("real_time_propagation", False)
        write(f"{OUT}/{case}/{name}.inp",
              cp2k_input(name, system, r["guess"], r["scf"], unrestricted, r["kpoints"],
                         f"first-RESTART.{r['extension']}", "RESTART_WFN" if propagation else None, **options))
        reference_folder = system + ("_spin_unrestricted" if unrestricted else "")
        write(f"{OUT}/references/{reference_folder}/{name}.inp",
              cp2k_input(name, system, "ATOMIC", r["scf"], unrestricted, r["kpoints"],
                         real_time_propagation="SCF_WFN" if propagation else None, **options))
        cases.append((case, name, reference_folder, r["restart_class"] or restart_class, r["expected"]))
    plan.append((case, description, list(restarts)))
    restarts_of_case[case] = restarts


SMEARING_TO_SMEARING = "smearing -> smearing with fewer added MOs, Gamma point"
ALL_GAMMA_RESTARTS = {name: setting(scf, guess) for name, (guess, scf) in {**RESTARTS_ALWAYS, **RESTARTS_ROTATING}.items()}
for name in ALL_GAMMA_RESTARTS:
    if name.startswith("smearing_"):
        ALL_GAMMA_RESTARTS[name]["restart_class"] = SMEARING_TO_SMEARING
    if name.startswith("history_restart"):
        # with SCF_GUESS HISTORY_RESTART the first SCF is limited to one step (qs_scf.F), so an energy run ends
        # with "SCF run NOT converged" after the file was read
        ALL_GAMMA_RESTARTS[name].update(restart_class="smearing -> no smearing with SCF_GUESS HISTORY_RESTART",
                                        expected=ONE_STEP)


def gamma_restarts(names):
    return {name: ALL_GAMMA_RESTARTS[name] for name in names}


NO_SCF_FOLLOWS = "smearing -> code that reads the file and runs no SCF"
# no SCF follows: the electron density is built directly from the MOs of the file
REAL_TIME_PROPAGATION = setting(ot("DIIS", "FULL_ALL"), real_time_propagation=True, restart_class=NO_SCF_FOLLOWS,
                                expected=STOPS)

# Restart settings added after the review of the plan; each for the named systems, from their file
# "Fermi-Dirac 3000 K, Broyden mixing, ADDED_MOS 20". Number of alpha electrons for the maximum overlap method.
ALPHA_ELECTRONS = {"H2O": 4, "O2_triplet": 7, "NO_doublet": 6}
OTHER_SPIN = "smearing -> no smearing with another spin treatment, Gamma point"
EXTRA_RESTARTS = {
    # OT with ROTATION and added MOs, fewer and more than the file has
    "ot_rotation_cg_full_all_added_mos_2": (["H2O", "O2_triplet", "Si8", "MgO8"],
                                            lambda system: setting(ot("CG", "FULL_ALL", added_mos=2))),
    "ot_rotation_cg_full_all_added_mos_30": (["H2O", "O2_triplet", "Si8", "MgO8"],
                                             lambda system: setting(ot("CG", "FULL_ALL", added_mos=30))),
    "ot_irac_cg_full_single_inverse": (["H2O", "Si8", "MgO8"],
                                       lambda system: setting(ot("CG", "FULL_SINGLE_INVERSE", algorithm="IRAC"))),
    "ot_cg_full_all_outer_scf": (["H2O", "O2_triplet", "Si8", "MgO8"],
                                 lambda system: setting(ot("CG", "FULL_ALL", outer_scf=True), outer_scf=True)),
    "ot_diis_full_all_basis_tzvp_molopt_gth": (["H2O", "O2_triplet", "Si8"],
                                               lambda system: setting(ot("DIIS", "FULL_ALL"),
                                                                      basis_set="TZVP-MOLOPT-GTH",
                                                                      restart_class="smearing -> no smearing in "
                                                                                    "another basis set")),
    "geometry_optimisation_2_steps_ot_diis_full_all": (["H2O", "O2_triplet", "Si8"],
                                                       lambda system: setting(ot("DIIS", "FULL_ALL"),
                                                                              geometry_optimisation=True)),
    "diag_broyden_added_mos_5_maximum_overlap_method": (["H2O_spin_unrestricted", "O2_triplet", "NO_doublet"],
                                                        lambda system: setting(diagonalisation(
                                                            "BROYDEN_MIXING", 5, mom=ALPHA_ELECTRONS[system]))),
    # ROKS with OT needs ROTATION (qs_scf.F)
    "roks_ot_rotation_cg_full_all_from_uks_file": (["O2_triplet", "NO_doublet"],
                                                   lambda system: setting(ot("CG", "FULL_ALL", rotation=True),
                                                                          roks=True, restart_class=OTHER_SPIN)),
    "uks_ot_diis_full_all_from_rks_file": (["H2O", "Si8", "Al4"],
                                           lambda system: setting(ot("DIIS", "FULL_ALL"), spin_unrestricted=True,
                                                                  restart_class=OTHER_SPIN)),
    "rks_ot_diis_full_all_from_uks_file": (["H2O_spin_unrestricted", "Si8_spin_unrestricted",
                                            "Al4_spin_unrestricted"],
                                           lambda system: setting(ot("DIIS", "FULL_ALL"), spin_unrestricted=False,
                                                                  restart_class=OTHER_SPIN)),
    "ot_diis_full_all_admm_purification_mo_diag": (["H2O_pbe0_admm"],
                                                   lambda system: setting(ot("DIIS", "FULL_ALL"),
                                                                          admm_purification="MO_DIAG")),
}

rotating_restart = itertools.cycle(RESTARTS_ROTATING)
rotating_smearing = itertools.cycle(SMEARING_ROTATING)
rotating_mixing = itertools.cycle(MIXING)
rotating_added_mos = itertools.cycle(ADDED_MOS)
rotating_charge_mixing = itertools.cycle(CHARGE_MIXING)


def gamma_first_runs(system, spin_unrestricted=False, only_3000K=False):
    restarts = gamma_restarts(list(RESTARTS_ALWAYS) + [next(rotating_restart) for _ in range(4)])
    if system in REAL_TIME_PROPAGATION_SYSTEMS and not spin_unrestricted:
        restarts["real_time_propagation_from_wfn_file"] = REAL_TIME_PROPAGATION
    for name, (systems, make) in EXTRA_RESTARTS.items():
        if system + ("_spin_unrestricted" if spin_unrestricted else "") in systems:
            restarts[name] = make(system)
    method = FIRST_RUN_MIXING.get(SYSTEMS[system][3], "BROYDEN_MIXING")
    add_case(system, f"fermi_dirac_3000K__{method}__added_mos_20",
             diagonalisation(method, 20, SMEARING["fermi_dirac_3000K"]), restarts,
             spin_unrestricted, description=f"Gamma point, Fermi-Dirac 3000 K, {method}, ADDED_MOS 20")
    if only_3000K:
        return
    open_shell = SYSTEMS[system][2] > 1 or spin_unrestricted
    for _ in range(3):
        smearing, method, added = next(rotating_smearing), next(rotating_mixing), next(rotating_added_mos)
        if SYSTEMS[system][3] in CHARGE_MIXING_METHODS:
            method = next(rotating_charge_mixing)
        names = list(RESTARTS_ALWAYS) + [next(rotating_restart) for _ in range(2)]
        # the common Fermi level of both spins (set_mo_occupation_3) does not exist for the energy window
        fixed_moment = "\n        FIXED_MAGNETIC_MOMENT -1" if open_shell and smearing.startswith("energy_window") else ""
        add_case(system, f"{smearing}__{method}__added_mos_{added}",
                 diagonalisation(method, added, SMEARING[smearing] + fixed_moment), gamma_restarts(names),
                 spin_unrestricted,
                 description=f"Gamma point, {smearing}, {method}, ADDED_MOS {added}")


for system in SYSTEMS:
    gamma_first_runs(system, only_3000K=system in ONLY_3000K_SYSTEMS)
for system in SPIN_UNRESTRICTED_COPIES:
    gamma_first_runs(system, spin_unrestricted=True, only_3000K=True)
for system in LIST_SYSTEMS:
    occupied = SYSTEMS[system][4] // 2
    occupations = " ".join(["2.0"] * (occupied - 1) + ["1.5", "0.5"])
    names = list(RESTARTS_ALWAYS) + [next(rotating_restart) for _ in range(2)]
    add_case(system, "list__BROYDEN_MIXING__added_mos_1",
             diagonalisation("BROYDEN_MIXING", 1, f"METHOD LIST\n        LIST {occupations}"), gamma_restarts(names),
             description="Gamma point, METHOD LIST (highest occupied MO 1.5, next MO 0.5), Broyden mixing, ADDED_MOS 1")

# k-points: the restart reads the real-space density matrix from first-RESTART.kp
rotating_kpoint_mixing = itertools.cycle(KPOINT_MIXING_ROTATING)
rotating_kpoint_smearing = itertools.cycle(KPOINT_SMEARING_ROTATING)


KPOINT_FILE = "k-point file (.kp, density matrix) -> k-point run"
OTHER_KIND_OF_FILE = "file of the other kind (Gamma-point file <-> k-point file)"


def kpoint_restarts(scheme):
    method = next(rotating_kpoint_mixing)
    kpoints = "kpoints_scheme_gamma" if scheme == "GAMMA" else "kpoints"
    return {
        f"{kpoints}_diag_broyden": setting(diagonalisation("BROYDEN_MIXING"), kpoints=scheme, extension="kp"),
        f"{kpoints}_diag_{method.lower().replace('_mixing', '')}":
            setting(diagonalisation(method), kpoints=scheme, extension="kp"),
        f"{kpoints}_smearing_fermi_dirac_300K_added_mos_2":
            setting(diagonalisation("BROYDEN_MIXING", 2, SMEARING["fermi_dirac_300K"]), kpoints=scheme, extension="kp"),
        # a Gamma-point run that is given the k-point file
        "gamma_ot_diis_full_all_from_kpoint_file":
            setting(ot("DIIS", "FULL_ALL"), extension="kp", restart_class=OTHER_KIND_OF_FILE),
    }


for system, entry in SYSTEMS.items():
    if entry[5] is None:
        continue
    scheme, mesh = f"MONKHORST-PACK {entry[5]}", entry[5].replace(" ", "x")
    add_case(system, f"kpoints_{mesh}__fermi_dirac_3000K__BROYDEN_MIXING__added_mos_20",
             diagonalisation("BROYDEN_MIXING", 20, SMEARING["fermi_dirac_3000K"]), kpoint_restarts(scheme),
             kpoints=scheme, description=f"k-points {mesh}, Fermi-Dirac 3000 K, Broyden mixing, ADDED_MOS 20",
             restart_class=KPOINT_FILE)
    smearing, method = next(rotating_kpoint_smearing), next(rotating_mixing)
    if entry[3] in CHARGE_MIXING_METHODS:
        method = next(rotating_charge_mixing)
    add_case(system, f"kpoints_{mesh}__{smearing}__{method}__added_mos_5",
             diagonalisation(method, 5, SMEARING[smearing]), kpoint_restarts(scheme),
             kpoints=scheme, description=f"k-points {mesh}, {smearing}, {method}, ADDED_MOS 5",
             restart_class=KPOINT_FILE)
    # a k-point run that is given the Gamma-point file of the same system
    add_case(system, "gamma_file_for_kpoint_restart__fermi_dirac_3000K__BROYDEN_MIXING__added_mos_20",
             diagonalisation("BROYDEN_MIXING", 20, SMEARING["fermi_dirac_3000K"]),
             {"kpoints_diag_broyden_from_gamma_file": setting(diagonalisation("BROYDEN_MIXING"), kpoints=scheme)},
             description=f"Gamma point, Fermi-Dirac 3000 K, Broyden mixing, ADDED_MOS 20; restart with k-points {mesh}",
             restart_class=OTHER_KIND_OF_FILE)
for system in KPOINT_GAMMA_SCHEME_SYSTEMS:
    add_case(system, "kpoints_scheme_gamma__fermi_dirac_3000K__BROYDEN_MIXING__added_mos_20",
             diagonalisation("BROYDEN_MIXING", 20, SMEARING["fermi_dirac_3000K"]), kpoint_restarts("GAMMA"),
             kpoints="GAMMA", description="k-point code with SCHEME GAMMA, Fermi-Dirac 3000 K, Broyden mixing, "
                                          "ADDED_MOS 20", restart_class=KPOINT_FILE)

# The file has FEWER MOs for a spin than the restart occupies (first run without smearing and without added MOs,
# in another charge or multiplicity). This is an input error: CP2K is expected to stop with a clear message.
FEWER_MOS_ON_FILE = {  # label: (system, spin-unrestricted, (multiplicity, charge) of the first run)
    "fewer_mos_on_file__first_run_cation_doublet": ("H2O", True, (2, 1)),
    "fewer_mos_on_file__first_run_singlet": ("O2_triplet", True, (1, 0)),
    "fewer_mos_on_file__first_run_dication": ("Si8", False, (1, 2)),
}
for label, (system, spin_unrestricted, first_state) in FEWER_MOS_ON_FILE.items():
    add_case(system, label, ot("DIIS", "FULL_ALL"),
             {name: setting(scf, guess, expected=STOPS) for name, (guess, scf) in RESTARTS_ALWAYS.items()},
             spin_unrestricted, first_state=first_state,
             restart_class="file with fewer MOs than the restart occupies (input error)",
             description=f"Gamma point, no smearing, OT, multiplicity {first_state[0]}, charge {first_state[1]}: "
                         "fewer MOs on the file than the restart occupies")

# Cases named by the ChatGPT review of the plan, added before the first run.
# (1) The file has enough MOs but was written for another charge: its number of occupied MOs differs.
OTHER_CHARGE = {  # label part: (system, spin-unrestricted, (multiplicity, charge) of the first run)
    "cation": [("H2O", True, (2, 1)), ("O2_triplet", True, (2, 1)), ("Si8", False, (1, 2))],
    "anion": [("H2O", True, (2, -1)), ("O2_triplet", True, (2, -1)), ("Si8", False, (1, -2))],
}
ANOTHER_CHARGE = "file of another charge with enough MOs"
for ion, entries in OTHER_CHARGE.items():
    for system, spin_unrestricted, first_state in entries:
        state = f"multiplicity {first_state[0]}, charge {first_state[1]}"
        restarts = {name: setting(scf, guess) for name, (guess, scf) in RESTARTS_ALWAYS.items()}
        if ion == "cation":
            add_case(system, "first_run_cation__no_smearing__BROYDEN_MIXING__added_mos_5",
                     diagonalisation("BROYDEN_MIXING", 5), restarts, spin_unrestricted, first_state=first_state,
                     restart_class=ANOTHER_CHARGE,
                     description=f"Gamma point, no smearing, Broyden mixing, ADDED_MOS 5, {state}")
        restarts = dict(restarts)
        restarts["smearing_fermi_dirac_3000K_added_mos_20"] = setting(
            diagonalisation("BROYDEN_MIXING", 20, SMEARING["fermi_dirac_3000K"]))
        add_case(system, f"first_run_{ion}__fermi_dirac_3000K__BROYDEN_MIXING__added_mos_20",
                 diagonalisation("BROYDEN_MIXING", 20, SMEARING["fermi_dirac_3000K"]), restarts, spin_unrestricted,
                 first_state=first_state, restart_class=ANOTHER_CHARGE,
                 description=f"Gamma point, Fermi-Dirac 3000 K, Broyden mixing, ADDED_MOS 20, {state}")
# (2) Fixed magnetic moment in the first run (own Fermi level per spin)
for system, spin_unrestricted, moment in [("O2_triplet", False, 2), ("NO_doublet", False, 1), ("H2O", True, 0),
                                          ("Al4", True, 0)]:
    add_case(system, f"fermi_dirac_3000K_fixed_magnetic_moment_{moment}__BROYDEN_MIXING__added_mos_20",
             diagonalisation("BROYDEN_MIXING", 20,
                             SMEARING["fermi_dirac_3000K"] + f"\n        FIXED_MAGNETIC_MOMENT {moment}"),
             gamma_restarts(list(RESTARTS_ALWAYS)), spin_unrestricted,
             description=f"Gamma point, Fermi-Dirac 3000 K with FIXED_MAGNETIC_MOMENT {moment}, Broyden mixing, "
                         "ADDED_MOS 20")
# (3) Files written without smearing: these restarts worked before and must work as before
for system in REAL_TIME_PROPAGATION_SYSTEMS:
    restarts = {name: setting(scf, guess) for name, (guess, scf) in RESTARTS_ALWAYS.items()}
    restarts["real_time_propagation_from_wfn_file"] = setting(ot("DIIS", "FULL_ALL"), real_time_propagation=True)
    add_case(system, "no_smearing__ot_diis_full_all", ot("DIIS", "FULL_ALL"), restarts,
             restart_class="file written without smearing (worked before)",
             description="Gamma point, no smearing, OT")

# Added after the runs: these first runs stopped or did not converge with their mixing method (or, for the last two,
# with OT), so their restarts could not run. The cases stay in the table; the same smearing and the same restarts are
# run in addition from a first run that converges (Broyden mixing).
FIRST_RUNS_THAT_FAILED = [
    "Al4__gaussian_0.002__PULAY_MIXING__added_mos_20", "Cu4__gaussian_0.02__MULTISECANT_MIXING__added_mos_5",
    "H2O_gapw_all_electron__gaussian_0.002__MULTISECANT_MIXING__added_mos_20",
    "H2O_pbe0_admm__fermi_dirac_300K__MULTISECANT_MIXING__added_mos_5",
    "O2_triplet__methfessel_paxton_0.02__MULTISECANT_MIXING__added_mos_5",
    "Si8__gaussian_0.02__PULAY_MIXING__added_mos_5", "Si8__methfessel_paxton_0.005__MULTISECANT_MIXING__added_mos_20",
    "Si8_xtb__methfessel_paxton_0.02__DIRECT_P_MIXING__added_mos_5",
]
for case in FIRST_RUNS_THAT_FAILED:
    system, smearing, method, added = case.split("__")
    added = int(added.replace("added_mos_", ""))
    add_case(system, f"{smearing}__BROYDEN_MIXING_instead_of_{method}__added_mos_{added}",
             diagonalisation("BROYDEN_MIXING", added, SMEARING[smearing]), restarts_of_case[case],
             description=f"Gamma point, {smearing}, BROYDEN_MIXING (the first run with {method} failed), "
                         f"ADDED_MOS {added}")
add_case("Si8", "no_smearing__diag_broyden", diagonalisation("BROYDEN_MIXING"),
         restarts_of_case["Si8__no_smearing__ot_diis_full_all"],
         restart_class="file written without smearing (worked before)",
         description="Gamma point, no smearing, diagonalisation with Broyden mixing (the first run with OT failed)")
add_case("O2_triplet", "fewer_mos_on_file__first_run_singlet_diag_broyden", diagonalisation("BROYDEN_MIXING"),
         restarts_of_case["O2_triplet_spin_unrestricted__fewer_mos_on_file__first_run_singlet"], True,
         first_state=(1, 0), restart_class="file with fewer MOs than the restart occupies (input error)",
         description="Gamma point, no smearing, diagonalisation with Broyden mixing, multiplicity 1, charge 0 "
                     "(the first run with OT failed): fewer MOs on the file than the restart occupies")

if __name__ == "__main__":
    with open("restart_matrix_plan.md", "w") as f:
        f.write("# Restart matrix: all first runs and their restarts\n\n"
                f"{len(plan)} first runs, {sum(len(restarts) for _, _, restarts in plan)} restarts.\n\n"
                "| case folder | first run | restarts |\n|---|---|---|\n")
        for case, description, restarts in plan:
            f.write(f"| {case} | {description} | {', '.join(restarts)} |\n")
    with open("restart_matrix_cases.tsv", "w") as f:
        f.write("case folder\trestart\treference folder\tclass\texpected\n")
        for row in cases:
            f.write("\t".join(row) + "\n")
    print(len(plan), "first runs,", sum(len(restarts) for _, _, restarts in plan), "restarts")
