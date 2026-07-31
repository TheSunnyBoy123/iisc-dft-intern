#!/usr/bin/env python3
"""Generate Mn (alpha-Mn), C (graphite), N2 bulk/molecular input files."""

import os
import shutil
from pymatgen.core import Structure, Lattice, Element, Molecule
from pymatgen.io.vasp import Poscar
from pymatgen.symmetry.analyzer import SpacegroupAnalyzer

COHESIVE = os.path.dirname(os.path.abspath(__file__))
PSEUDO_SRC = os.path.join(COHESIVE, "..", "scripts", "pseudo")
ECUTWFC = 80

# --- Helper: write QE input from structure ---
def write_qe_input(el, label, structure, is_bulk=True, mag=0.0, ecutwfc=ECUTWFC,
                   kpts=None, smearing=True):
    pseudo_map = {
        "Fe": "Fe.pbesol-spn-kjpaw_psl.1.0.0.UPF",
        "Cr": "Cr.pbesol-spn-kjpaw_psl.1.0.0.UPF",
        "Mn": "Mn.pbesol-spn-kjpaw_psl.0.3.1.UPF",
        "V":  "V.pbesol-spnl-kjpaw_psl.1.0.0.UPF",
        "Mo": "Mo.pbesol-spn-kjpaw_psl.1.0.0.UPF",
        "N":  "N.pbesol-n-kjpaw_psl.1.0.0.UPF",
        "C":  "C.pbesol-n-kjpaw_psl.1.0.0.UPF",
    }
    masses = {
        "Fe": 55.845, "Cr": 51.996, "Mn": 54.938, "V": 50.942,
        "Mo": 95.950, "N": 14.007, "C": 12.011,
    }

    pseudo = pseudo_map[el]
    mass = masses[el]

    # Determine lattice type
    lattice = structure.lattice
    a = lattice.a
    b = lattice.b
    c = lattice.c
    alpha = lattice.alpha
    beta = lattice.beta
    gamma = lattice.gamma

    nat = len(structure)

    # Try to find a matching ibrav
    # For now, use ibrav=0 (user-defined lattice vectors)
    ibrav = 0
    celldm_str = ""
    if abs(b - a) / a < 0.01 and abs(c - a) / a < 0.01 and \
       abs(alpha - 90) < 1 and abs(beta - 90) < 1 and abs(gamma - 90) < 1:
        # Cubic
        ibrav = 1
        celldm1 = a * 1.889725989  # Å -> Bohr
        celldm_str = f"  celldm(1)={celldm1:.6f},\n"
    elif abs(alpha - 90) < 1 and abs(beta - 90) < 1 and abs(gamma - 120) < 1 and \
         abs(b - a) / a < 0.01:
        # Hexagonal
        ibrav = 4
        celldm1 = a * 1.889725989
        celldm3 = c / a
        celldm_str = f"  celldm(1)={celldm1:.6f},\n  celldm(3)={celldm3:.6f},\n"

    nspin_str = f"  nspin=2,\n  starting_magnetization(1)={mag},\n" if mag != 0 else ""
    occ_str = ""
    if smearing:
        occ_str = "  occupations='smearing',\n  smearing='mp',\n  degauss=0.02,\n"
    else:
        occ_str = "  occupations='fixed',\n"

    # Generate k-points
    if kpts is None:
        kpts_str = "K_POINTS gamma"
    elif isinstance(kpts, str):
        kpts_str = f"K_POINTS automatic\n{kpts}"
    else:
        kpts_str = f"K_POINTS automatic\n{kpts[0]} {kpts[1]} {kpts[2]} 0 0 0"

    # Lattice vectors for ibrav=0
    celldm_block = ""
    if ibrav == 0:
        ax = lattice.matrix[0][0] * 1.889725989
        ay = lattice.matrix[0][1] * 1.889725989
        az = lattice.matrix[0][2] * 1.889725989
        bx = lattice.matrix[1][0] * 1.889725989
        by = lattice.matrix[1][1] * 1.889725989
        bz = lattice.matrix[1][2] * 1.889725989
        cx = lattice.matrix[2][0] * 1.889725989
        cy = lattice.matrix[2][1] * 1.889725989
        cz = lattice.matrix[2][2] * 1.889725989
        celldm_block = f"""CELL_PARAMETERS bohr
{ax:.10f} {ay:.10f} {az:.10f}
{bx:.10f} {by:.10f} {bz:.10f}
{cx:.10f} {cy:.10f} {cz:.10f}
"""

    # Atomic positions in crystal (fractional) coordinates
    frac_coords = structure.frac_coords
    species = [str(s) for s in structure.species]
    atom_lines = []
    for sp, (x, y, z) in zip(species, frac_coords):
        atom_lines.append(f"{sp} {x:.10f} {y:.10f} {z:.10f}")

    inp = f"""&CONTROL
  calculation='scf',
  prefix='{label}',
  pseudo_dir='./pseudo/',
  outdir='./tmp/',
  max_seconds=82800
/
&SYSTEM
  ibrav={ibrav},
{celldm_str}  nat={nat},
  ntyp=1,
  ecutwfc={ecutwfc},
{occ_str}{nspin_str}
&ELECTRONS
  conv_thr=1.0d-8,
  mixing_beta=0.3,
/
ATOMIC_SPECIES
{el} {mass} {pseudo}
{celldm_block}ATOMIC_POSITIONS crystal
""" + "\n".join(atom_lines) + f"""

{kpts_str}
"""
    return inp


# ========== 1. ALPHA-Mn ==========
print("=== Alpha-Mn ===")
# Space group I-43m (#217), a = 8.913 Å
# Wyckoff positions from Bradley & Thewlis (1927)
a_mn = 8.913  # Å
alpha_mn_lattice = Lattice.cubic(a_mn)

# Mn positions in fractional coordinates for space group I-43m
# Site I (2a): (0,0,0), (1/2,1/2,1/2)
# Site II (8c): (x,x,x) with x=0.317
# Site III (24g): (x,y,0) etc with x=0.089, y=0.278
# Site IV (24g): (x,y,0) etc with x=0.178, y=0.317
# We'll generate all symmetry-equivalent positions

from pymatgen.symmetry.groups import SpaceGroup
sg = SpaceGroup("I-43m")

# Site I: 2a Wyckoff
site1_multiplicity = 2
site1_coords = [(0.0, 0.0, 0.0), (0.5, 0.5, 0.5)]

# Site II: 8c, (x,x,x) with x=0.317
x_ii = 0.317
site2_coords = []
for (u, v, w) in sg.get_orbit([x_ii, x_ii, x_ii]):
    # normalize to [0,1)
    site2_coords.append(tuple(c % 1.0 for c in (u, v, w)))

# Site III: 24g, (x,y,0) with x=0.089, y=0.278
x_iii, y_iii = 0.089, 0.278
site3_coords = []
for (u, v, w) in sg.get_orbit([x_iii, y_iii, 0.0]):
    site3_coords.append(tuple(c % 1.0 for c in (u, v, w)))

# Site IV: 24g, (x,y,0) with x=0.178, y=0.317
x_iv, y_iv = 0.178, 0.317
site4_coords = []
for (u, v, w) in sg.get_orbit([x_iv, y_iv, 0.0]):
    site4_coords.append(tuple(c % 1.0 for c in (u, v, w)))

# Remove duplicates and standardize
all_coords = []
seen = set()
for coord_list in [site1_coords, site2_coords, site3_coords, site4_coords]:
    for c in coord_list:
        rounded = tuple(round(x, 6) for x in c)
        if rounded not in seen:
            seen.add(rounded)
            all_coords.append(c)

print(f"Total atoms in alpha-Mn cell: {len(all_coords)}")

species_list = ["Mn"] * len(all_coords)
alpha_mn = Structure(alpha_mn_lattice, species_list, all_coords, coords_are_cartesian=False)

# Test that symmetry is correct
sga = SpacegroupAnalyzer(alpha_mn)
print(f"Space group: {sga.get_space_group_symbol()} ({sga.get_space_group_number()})")

d_mn = os.path.join(COHESIVE, "Mn")
os.makedirs(os.path.join(d_mn, "pseudo"), exist_ok=True)
os.makedirs(os.path.join(d_mn, "tmp"), exist_ok=True)

# Save POSCAR for reference
alpha_mn.to("poscar", os.path.join(d_mn, "Mn_bulk.poscar"))

# Write QE input
inp = write_qe_input("Mn", "Mn_bulk", alpha_mn, is_bulk=True, mag=2.0,
                     kpts=[4, 4, 4])
with open(os.path.join(d_mn, "Mn_bulk.in"), "w") as f:
    f.write(inp)

# Write run script
mass_mn = 54.938
pseudo_mn = "Mn.pbesol-spn-kjpaw_psl.0.3.1.UPF"
nat_mn = len(all_coords)
script = f"""#!/bin/bash
export PATH=/apps/software/q-e-qe-7.3.1/bin:$PATH
mkdir -p pseudo tmp

cat > Mn_bulk.in << 'INNEREOF'
{inp}
INNEREOF

mpirun -np 8 pw.x < Mn_bulk.in > Mn_bulk.out
E=$(awk '/!/ {{print $5}}' Mn_bulk.out)
echo "Mn_bulk_total_energy = $E Ry" > Mn_bulk_energy.dat
echo "Mn_bulk_energy_per_atom = $(echo "$E / {nat_mn}" | bc -l) Ry" >> Mn_bulk_energy.dat
"""
with open(os.path.join(d_mn, "run_bulk.sh"), "w") as f:
    f.write(script)
os.chmod(os.path.join(d_mn, "run_bulk.sh"), 0o755)

# Copy pseudo
src_mn = os.path.join(PSEUDO_SRC, pseudo_mn)
dst_mn = os.path.join(d_mn, "pseudo", pseudo_mn)
if not os.path.exists(dst_mn):
    shutil.copy2(src_mn, dst_mn)


# ========== 2. GRAPHITE (C) ==========
print("\n=== Graphite (C) ===")
a_c = 2.464  # Å
c_c = 6.711  # Å
# Space group P6_3/mmc, 4 atoms
# C at (1/3, 2/3, 1/4) and (2/3, 1/3, 3/4) -> actually graphite structure
# Graphite: layers of hexagonal rings
# Position A: (1/3, 2/3, 1/4), (2/3, 1/3, 3/4) - layer 1
# Position B: (0, 0, 0), (0, 0, 1/2) - but for AB stacking
# Actually, graphite AB stacking:
# Layer 1 (A): C at (1/3, 2/3, 1/4) and (2/3, 1/3, 1/4) [wrong, let me use standard positions]
# 
# Standard graphite structure (space group P6_3/mmc #194):
# C1: (1/3, 2/3, 1/4)  - atom 1
# C2: (2/3, 1/3, 3/4)  - atom 2  
# C3: (0, 0, 0)         - atom 3
# C4: (0, 0, 1/2)       - atom 4

graphite_lattice = Lattice.hexagonal(a_c, c_c)
graphite_species = ["C", "C", "C", "C"]
graphite_coords = [
    (1/3, 2/3, 1/4),
    (2/3, 1/3, 3/4),
    (0.0, 0.0, 0.0),
    (0.0, 0.0, 0.5),
]
graphite = Structure(graphite_lattice, graphite_species, graphite_coords,
                     coords_are_cartesian=False)

sga = SpacegroupAnalyzer(graphite)
print(f"Space group: {sga.get_space_group_symbol()} ({sga.get_space_group_number()})")

d_c = os.path.join(COHESIVE, "C")
os.makedirs(os.path.join(d_c, "pseudo"), exist_ok=True)
os.makedirs(os.path.join(d_c, "tmp"), exist_ok=True)

graphite.to("poscar", os.path.join(d_c, "C_graphite.poscar"))

# Write QE input - need custom lattice vectors since ibrav=4
inp_c = write_qe_input("C", "C_bulk_graphite", graphite, is_bulk=True, mag=0.0,
                       kpts=[8, 8, 4], smearing=True)
with open(os.path.join(d_c, "C_bulk.in"), "w") as f:
    f.write(inp_c)

pseudo_c = "C.pbesol-n-kjpaw_psl.1.0.0.UPF"
script_c = f"""#!/bin/bash
export PATH=/apps/software/q-e-qe-7.3.1/bin:$PATH
mkdir -p pseudo tmp

cat > C_bulk.in << 'INNEREOF'
{inp_c}
INNEREOF

mpirun -np 4 pw.x < C_bulk.in > C_bulk.out
E=$(awk '/!/ {{print $5}}' C_bulk.out)
echo "C_bulk_graphite_total_energy = $E Ry" > C_bulk_energy.dat
echo "C_bulk_energy_per_atom = $(echo "$E / 4" | bc -l) Ry" >> C_bulk_energy.dat
"""
with open(os.path.join(d_c, "run_bulk.sh"), "w") as f:
    f.write(script_c)
os.chmod(os.path.join(d_c, "run_bulk.sh"), 0o755)

src_c = os.path.join(PSEUDO_SRC, pseudo_c)
dst_c = os.path.join(d_c, "pseudo", pseudo_c)
if not os.path.exists(dst_c):
    shutil.copy2(src_c, dst_c)


# ========== 3. N2 MOLECULE ==========
print("\n=== N2 molecule ===")
# Two N atoms in a large box, bond length 1.0975 Å along x
box_size = 20.0  # Å
bond = 1.0975  # Å

n2_lattice = Lattice.cubic(box_size)
n2_species = ["N", "N"]
n2_coords = [
    (0.5 - bond/(2*box_size), 0.5, 0.5),
    (0.5 + bond/(2*box_size), 0.5, 0.5),
]
n2 = Structure(n2_lattice, n2_species, n2_coords, coords_are_cartesian=False)

d_n = os.path.join(COHESIVE, "N")
os.makedirs(os.path.join(d_n, "pseudo"), exist_ok=True)
os.makedirs(os.path.join(d_n, "tmp"), exist_ok=True)

n2.to("poscar", os.path.join(d_n, "N2.poscar"))

# For N2, non-magnetic is incorrect - N2 is diamagnetic (singlet ground state)
inp_n = write_qe_input("N", "N2_molecule", n2, is_bulk=False, mag=0.0,
                       kpts="gamma", smearing=False)
with open(os.path.join(d_n, "N2_bulk.in"), "w") as f:
    f.write(inp_n)

pseudo_n = "N.pbesol-n-kjpaw_psl.1.0.0.UPF"
script_n = f"""#!/bin/bash
export PATH=/apps/software/q-e-qe-7.3.1/bin:$PATH
mkdir -p pseudo tmp

cat > N2_bulk.in << 'INNEREOF'
{inp_n}
INNEREOF

mpirun -np 4 pw.x < N2_bulk.in > N2_bulk.out
E=$(awk '/!/ {{print $5}}' N2_bulk.out)
echo "N2_molecule_total_energy = $E Ry" > N2_bulk_energy.dat
echo "N2_energy_per_atom = $(echo "$E / 2" | bc -l) Ry" >> N2_bulk_energy.dat
"""
with open(os.path.join(d_n, "run_bulk.sh"), "w") as f:
    f.write(script_n)
os.chmod(os.path.join(d_n, "run_bulk.sh"), 0o755)

src_n = os.path.join(PSEUDO_SRC, pseudo_n)
dst_n = os.path.join(d_n, "pseudo", pseudo_n)
if not os.path.exists(dst_n):
    shutil.copy2(src_n, dst_n)

# ========== 4. N and C atom scripts ==========
for el, mag, pseudo_file in [("C", 2.0, "C.pbesol-n-kjpaw_psl.1.0.0.UPF"),
                              ("N", 3.0, "N.pbesol-n-kjpaw_psl.1.0.0.UPF")]:
    d = os.path.join(COHESIVE, el)
    os.makedirs(os.path.join(d, "pseudo"), exist_ok=True)
    mass = {"C": 12.011, "N": 14.007}[el]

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
 nspin=2,
 starting_magnetization(1)={mag},
/
&ELECTRONS
 conv_thr=1.0d-8,
 mixing_beta=0.3,
 startingpot='atomic',
 startingwfc='atomic'
/
ATOMIC_SPECIES
{el} {mass} {pseudo_file}
ATOMIC_POSITIONS angstrom
{el} 0.0 0.0 0.0
K_POINTS gamma
EOF

mpirun -np 4 pw.x < {el}_atom.in > {el}_atom.out
E=$(awk '/!/ {{print $5}}' {el}_atom.out)
echo "{el}_isolated_atom_energy = $E Ry" > {el}_atom_energy.dat
echo "{el}_isolated_atom_energy = $E Ry"
"""
    with open(os.path.join(d, "run_atom.sh"), "w") as f:
        f.write(script)
    os.chmod(os.path.join(d, "run_atom.sh"), 0o755)

    src = os.path.join(PSEUDO_SRC, pseudo_file)
    dst = os.path.join(d, "pseudo", pseudo_file)
    if not os.path.exists(dst):
        shutil.copy2(src, dst)

print("\n=== Done ===")
print("Created:")
print("  Mn/ - alpha-Mn bulk input (58 atoms), run_bulk.sh")
print("  C/  - graphite bulk input, run_bulk.sh, run_atom.sh")
print("  N/  - N2 molecule input, run_bulk.sh, run_atom.sh")
