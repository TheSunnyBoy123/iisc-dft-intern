#!/usr/bin/env python3
"""Generate input files for cohesive energy calculations.

Isolated atom + bulk SCF for Fe, Mn, Cr, V, Mo, N, C.
PBESOL pseudos, spin-polarized for magnetic elements.
"""

import os
import shutil

COHESIVE = os.path.dirname(os.path.abspath(__file__))
PSEUDO_SRC = os.path.join(COHESIVE, "..", "scripts", "pseudo")
BASE_DIR = os.path.join(COHESIVE)

PSEUDOS = {
    "Fe": "Fe.pbesol-spn-kjpaw_psl.1.0.0.UPF",
    "Cr": "Cr.pbesol-spn-kjpaw_psl.1.0.0.UPF",
    "Mn": "Mn.pbesol-spn-kjpaw_psl.0.3.1.UPF",
    "V":  "V.pbesol-spnl-kjpaw_psl.1.0.0.UPF",
    "Mo": "Mo.pbesol-spn-kjpaw_psl.1.0.0.UPF",
    "N":  "N.pbesol-n-kjpaw_psl.1.0.0.UPF",
    "C":  "C.pbesol-n-kjpaw_psl.1.0.0.UPF",
}

ATOMIC_MASSES = {
    "Fe": 55.845,
    "Cr": 51.996,
    "Mn": 54.938,
    "V":  50.942,
    "Mo": 95.950,
    "N":  14.007,
    "C":  12.011,
}

START_MAG = {
    "Fe": 4.0,
    "Cr": 6.0,
    "Mn": 5.0,
    "V":  3.0,
    "Mo": 6.0,
    "N":  3.0,
    "C":  2.0,
}

ECUTWFC = 80

def setup_element(el):
    d = os.path.join(BASE_DIR, el)
    pseudo_d = os.path.join(d, "pseudo")
    os.makedirs(pseudo_d, exist_ok=True)
    src = os.path.join(PSEUDO_SRC, PSEUDOS[el])
    dst = os.path.join(pseudo_d, PSEUDOS[el])
    if not os.path.exists(dst):
        shutil.copy2(src, dst)
    return d

def write_atom_input(el, d):
    mag = START_MAG[el]
    mass = ATOMIC_MASSES[el]
    pseudo = PSEUDOS[el]

    nspin_block = f"  nspin=2,\n  starting_magnetization(1)={mag},"
    if mag == 0:
        nspin_block = ""

    inp = f"""&CONTROL
  calculation='scf',
  prefix='{el}_atom',
  pseudo_dir='./pseudo/',
  outdir='./tmp/',
  max_seconds=82800
/
&SYSTEM
  ibrav=1,
  celldm(1)=37.8,
  nat=1,
  ntyp=1,
  ecutwfc={ECUTWFC},
  occupations='fixed',
{nspin_block}
/
&ELECTRONS
  conv_thr=1.0d-8,
  mixing_beta=0.3,
  startingpot='atomic',
  startingwfc='atomic'
/
ATOMIC_SPECIES
{el} {mass} {pseudo}
ATOMIC_POSITIONS angstrom
{el} 0.0 0.0 0.0
K_POINTS gamma
"""
    path = os.path.join(d, f"{el}_atom.in")
    with open(path, "w") as f:
        f.write(inp)
    return path

def write_atom_script(el, d):
    mass = ATOMIC_MASSES[el]
    pseudo = PSEUDOS[el]
    mag = START_MAG[el]
    nspin_lines = f"""nspin=2
starting_magnetization(1)={mag}"""
    if mag == 0:
        nspin_lines = ""

    script = f"""#!/bin/bash
export PATH=/apps/software/q-e-qe-7.3.1/bin:$PATH
mkdir -p pseudo tmp

cat > {el}_atom.in << EOF
&CONTROL
 calculation='scf',
 prefix='{el}_atom',
 pseudo_dir='./pseudo/',
 outdir='./tmp/',
 max_seconds=82800
/
&SYSTEM
 ibrav=1,
 celldm(1)=37.8,
 nat=1,
 ntyp=1,
 ecutwfc={ECUTWFC},
 occupations='fixed',
{nspin_lines}
/
&ELECTRONS
 conv_thr=1.0d-8,
 mixing_beta=0.3,
 startingpot='atomic',
 startingwfc='atomic'
/
ATOMIC_SPECIES
{el} {mass} {pseudo}
ATOMIC_POSITIONS angstrom
{el} 0.0 0.0 0.0
K_POINTS gamma
EOF

mpirun -np 4 pw.x < {el}_atom.in > {el}_atom.out
E=$(awk '/!/ {{print $5}}' {el}_atom.out)
echo "{el}_isolated_atom_energy = $E Ry" > {el}_atom_energy.dat
echo "{el}_isolated_atom_energy = $E Ry"
"""
    # Copy pseudo first
    src = os.path.join(PSEUDO_SRC, PSEUDOS[el])
    pth = os.path.join(d, "pseudo", PSEUDOS[el])
    if not os.path.exists(pth):
        shutil.copy2(src, pth)

    path = os.path.join(d, f"run_atom.sh")
    with open(path, "w") as f:
        f.write(script)
    os.chmod(path, 0o755)
    return path

def write_bulk_input(el, d, structure_type):
    mass = ATOMIC_MASSES[el]
    pseudo = PSEUDOS[el]

    bulk_params = {
        "Fe": {"ibrav": 3, "celldm1": 5.416, "nat": 2, "mag": 2.2, "kpts": "8 8 8 0 0 0",
               "coords": [("Fe", 0.0, 0.0, 0.0), ("Fe", 0.5, 0.5, 0.5)]},
        "Cr": {"ibrav": 3, "celldm1": 5.450, "nat": 2, "mag": 0.5, "kpts": "10 10 10 0 0 0",
               "coords": [("Cr", 0.0, 0.0, 0.0), ("Cr", 0.5, 0.5, 0.5)]},
        "V":  {"ibrav": 3, "celldm1": 5.715, "nat": 2, "mag": 0.0, "kpts": "10 10 10 0 0 0",
               "coords": [("V",  0.0, 0.0, 0.0), ("V",  0.5, 0.5, 0.5)]},
        "Mo": {"ibrav": 3, "celldm1": 5.948, "nat": 2, "mag": 0.0, "kpts": "10 10 10 0 0 0",
               "coords": [("Mo", 0.0, 0.0, 0.0), ("Mo", 0.5, 0.5, 0.5)]},
    }

    if structure_type == "bcc" and el in bulk_params:
        p = bulk_params[el]
        nspin_block = f"  nspin=2,\n  starting_magnetization(1)={p['mag']},"
        if p['mag'] == 0:
            nspin_block = ""

        coords_lines = "\n".join(f"{sym} {x} {y} {z}" for sym, x, y, z in p['coords'])

        inp = f"""&CONTROL
  calculation='scf',
  prefix='{el}_bulk',
  pseudo_dir='./pseudo/',
  outdir='./tmp/',
  max_seconds=82800
/
&SYSTEM
  ibrav={p['ibrav']},
  celldm(1)={p['celldm1']},
  nat={p['nat']},
  ntyp=1,
  ecutwfc={ECUTWFC},
  occupations='smearing',
  smearing='mp',
  degauss=0.02,
{nspin_block}
/
&ELECTRONS
  conv_thr=1.0d-8,
  mixing_beta=0.3,
/
ATOMIC_SPECIES
{el} {mass} {pseudo}
ATOMIC_POSITIONS crystal
{coords_lines}
K_POINTS automatic
{p['kpts']}
"""
        path = os.path.join(d, f"{el}_bulk.in")
        with open(path, "w") as f:
            f.write(inp)
        return path

    return None

def write_bulk_script(el, d, structure_type):
    mass = ATOMIC_MASSES[el]
    pseudo = PSEUDOS[el]

    if structure_type == "bcc":
        p = {
            "Fe": {"ibrav": 3, "celldm1": 5.416, "nat": 2, "mag": 2.2, "kpts": "8 8 8 0 0 0"},
            "Cr": {"ibrav": 3, "celldm1": 5.450, "nat": 2, "mag": 0.5, "kpts": "10 10 10 0 0 0"},
            "V":  {"ibrav": 3, "celldm1": 5.715, "nat": 2, "mag": 0.0, "kpts": "10 10 10 0 0 0"},
            "Mo": {"ibrav": 3, "celldm1": 5.948, "nat": 2, "mag": 0.0, "kpts": "10 10 10 0 0 0"},
        }[el]

        nspin_lines = f"""nspin=2
starting_magnetization(1)={p['mag']}"""
        if p['mag'] == 0:
            nspin_lines = ""

        # Bulk coords in crystal
        nspin_block = f"  nspin=2,\n  starting_magnetization(1)={p['mag']}," if p['mag'] != 0 else ""

        script = f"""#!/bin/bash
export PATH=/apps/software/q-e-qe-7.3.1/bin:$PATH
mkdir -p pseudo tmp

cat > {el}_bulk.in << EOF
&CONTROL
 calculation='scf',
 prefix='{el}_bulk',
 pseudo_dir='./pseudo/',
 outdir='./tmp/',
 max_seconds=82800
/
&SYSTEM
 ibrav={p['ibrav']},
 celldm(1)={p['celldm1']},
 nat={p['nat']},
 ntyp=1,
 ecutwfc={ECUTWFC},
 occupations='smearing',
 smearing='mp',
 degauss=0.02,
{nspin_block}
/
&ELECTRONS
 conv_thr=1.0d-8,
 mixing_beta=0.3,
/
ATOMIC_SPECIES
{el} {mass} {pseudo}
ATOMIC_POSITIONS crystal
{el} 0.0 0.0 0.0
{el} 0.5 0.5 0.5
K_POINTS automatic
{p['kpts']}
EOF

mpirun -np 4 pw.x < {el}_bulk.in > {el}_bulk.out
E=$(awk '/!/ {{print $5}}' {el}_bulk.out)
NAT={p['nat']}
E_PER_ATOM=$(echo "$E / $NAT" | bc -l)
echo "{el}_bulk_total_energy = $E Ry" > {el}_bulk_energy.dat
echo "{el}_bulk_energy_per_atom = $E_PER_ATOM Ry" >> {el}_bulk_energy.dat
echo "{el}_bulk_energy_per_atom = $E_PER_ATOM Ry"
"""
        path = os.path.join(d, f"run_bulk.sh")
        with open(path, "w") as f:
            f.write(script)
        os.chmod(path, 0o755)
        return path

    elif structure_type == "complex":
        # For Mn, C, N - handled separately
        pass

    return None

def main():
    # --- Simple BCC metals ---
    for el in ["Fe", "Cr", "V", "Mo"]:
        d = setup_element(el)
        print(f"[{el}] Setting up...")
        write_atom_script(el, d)
        write_bulk_script(el, d, "bcc")
        print(f"  -> atom + bulk scripts created")

    # --- Mn (alpha-Mn, complex cubic) ---
    d = setup_element("Mn")
    print(f"[Mn] Setting up...")
    write_atom_script("Mn", d)

    print("\n--- Bulk structures requiring POSCAR files ---")
    print("Mn (alpha-Mn), C (graphite), N (N2 molecule)")
    print("These need POSCAR/input files - generating separately.")

if __name__ == "__main__":
    main()
