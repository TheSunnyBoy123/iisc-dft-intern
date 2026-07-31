#!/usr/bin/env python3
"""Generate clean input files and run scripts for cohesive calculations."""

import os

COHESIVE = os.path.dirname(os.path.abspath(__file__))

ELEMENTS = {
    "Fe": {
        "pseudo": "Fe.pbesol-spn-kjpaw_psl.1.0.0.UPF",
        "mass": 55.845, "mag_atom": 4.0, "mag_bulk": 2.2,
        "bulk_type": "bcc", "celldm1": 5.416, "nat": 2, "kpts": "8 8 8 0 0 0"
    },
    "Cr": {
        "pseudo": "Cr.pbesol-spn-kjpaw_psl.1.0.0.UPF",
        "mass": 51.996, "mag_atom": 6.0, "mag_bulk": 0.5,
        "bulk_type": "bcc", "celldm1": 5.450, "nat": 2, "kpts": "10 10 10 0 0 0"
    },
    "Mn": {
        "pseudo": "Mn.pbesol-spn-kjpaw_psl.0.3.1.UPF",
        "mass": 54.938, "mag_atom": 5.0, "mag_bulk": 2.0,
        "bulk_type": "fcc", "celldm1": 7.295, "nat": 1, "kpts": "12 12 12 0 0 0"
    },
    "V": {
        "pseudo": "V.pbesol-spnl-kjpaw_psl.1.0.0.UPF",
        "mass": 50.942, "mag_atom": 3.0, "mag_bulk": 0.0,
        "bulk_type": "bcc", "celldm1": 5.715, "nat": 2, "kpts": "10 10 10 0 0 0"
    },
    "Mo": {
        "pseudo": "Mo.pbesol-spn-kjpaw_psl.1.0.0.UPF",
        "mass": 95.950, "mag_atom": 6.0, "mag_bulk": 0.0,
        "bulk_type": "bcc", "celldm1": 5.948, "nat": 2, "kpts": "10 10 10 0 0 0"
    },
    "N": {
        "pseudo": "N.pbesol-n-kjpaw_psl.1.0.0.UPF",
        "mass": 14.007, "mag_atom": 3.0, "mag_bulk": 0.0,
        "bulk_type": "n2", "celldm1": 37.8, "nat": 2, "kpts": "gamma"
    },
    "C": {
        "pseudo": "C.pbesol-n-kjpaw_psl.1.0.0.UPF",
        "mass": 12.011, "mag_atom": 2.0, "mag_bulk": 0.0,
        "bulk_type": "diamond", "celldm1": 6.737, "nat": 2, "kpts": "8 8 8 0 0 0"
    },
}

def write_file(path, content):
    os.makedirs(os.path.dirname(path), exist_ok=True)
    with open(path, "w") as f:
        f.write(content)
    if path.endswith(".sh"):
        os.chmod(path, 0o755)

for el, info in ELEMENTS.items():
    d = os.path.join(COHESIVE, el)
    pseudo = info["pseudo"]
    mass = info["mass"]
    mag_atom = info["mag_atom"]
    mag_bulk = info["mag_bulk"]
    nat = info["nat"]

    nspin_atom = f" nspin=2,\n tot_magnetization={mag_atom}," if mag_atom else ""
    nspin_bulk = f" nspin=2,\n starting_magnetization(1)={mag_bulk}," if mag_bulk else ""

    # --- atom.in ---
    atom_in = f"""&CONTROL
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
 ecutwfc=80,
 occupations='fixed',{nspin_atom}
/
&ELECTRONS
 conv_thr=1.0d-5,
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
    write_file(os.path.join(d, "atom.in"), atom_in)

    # --- bulk.in ---
    if info["bulk_type"] == "bcc":
        bulk_in = f"""&CONTROL
 calculation='scf',
 prefix='{el}_bulk',
 pseudo_dir='./pseudo/',
 outdir='./tmp/',
 max_seconds=82800
/
&SYSTEM
 ibrav=3,
 celldm(1)={info['celldm1']},
 nat={nat},
 ntyp=1,
 ecutwfc=80,
 occupations='smearing',
 smearing='mp',
 degauss=0.02,{nspin_bulk}
/
&ELECTRONS
 conv_thr=1.0d-5,
 mixing_beta=0.3,
/
ATOMIC_SPECIES
{el} {mass} {pseudo}
ATOMIC_POSITIONS crystal
{el} 0.0 0.0 0.0
{el} 0.5 0.5 0.5
K_POINTS automatic
{info['kpts']}
"""
    elif info["bulk_type"] == "fcc":
        bulk_in = f"""&CONTROL
 calculation='scf',
 prefix='{el}_bulk',
 pseudo_dir='./pseudo/',
 outdir='./tmp/',
 max_seconds=82800
/
&SYSTEM
 ibrav=2,
 celldm(1)={info['celldm1']},
 nat={nat},
 ntyp=1,
 ecutwfc=80,
 occupations='smearing',
 smearing='mp',
 degauss=0.02,{nspin_bulk}
/
&ELECTRONS
 conv_thr=1.0d-5,
 mixing_beta=0.3,
/
ATOMIC_SPECIES
{el} {mass} {pseudo}
ATOMIC_POSITIONS crystal
{el} 0.0 0.0 0.0
K_POINTS automatic
{info['kpts']}
"""
    elif info["bulk_type"] == "diamond":
        bulk_in = f"""&CONTROL
 calculation='scf',
 prefix='{el}_bulk',
 pseudo_dir='./pseudo/',
 outdir='./tmp/',
 max_seconds=82800
/
&SYSTEM
 ibrav=2,
 celldm(1)={info['celldm1']},
 nat={nat},
 ntyp=1,
 ecutwfc=80,
 occupations='smearing',
 smearing='mp',
 degauss=0.02,{nspin_bulk}
/
&ELECTRONS
 conv_thr=1.0d-5,
 mixing_beta=0.3,
/
ATOMIC_SPECIES
{el} {mass} {pseudo}
ATOMIC_POSITIONS crystal
{el} 0.0 0.0 0.0
{el} 0.25 0.25 0.25
K_POINTS automatic
{info['kpts']}
"""
    elif info["bulk_type"] == "n2":
        bulk_in = f"""&CONTROL
 calculation='scf',
 prefix='N2_bulk',
 pseudo_dir='./pseudo/',
 outdir='./tmp/',
 max_seconds=82800
/
&SYSTEM
 ibrav=1,
 celldm(1)={info['celldm1']},
 nat={nat},
 ntyp=1,
 ecutwfc=80,
 occupations='fixed',{nspin_bulk}
/
&ELECTRONS
 conv_thr=1.0d-5,
 mixing_beta=0.3,
 startingpot='atomic',
 startingwfc='atomic'
/
ATOMIC_SPECIES
{el} {mass} {pseudo}
ATOMIC_POSITIONS crystal
N 0.47256 0.5 0.5
N 0.52744 0.5 0.5
K_POINTS gamma
"""

    write_file(os.path.join(d, "bulk.in"), bulk_in)

    # --- run_atom.sh ---
    run_atom = f"""#!/bin/bash
export PATH=/apps/software/q-e-qe-7.3.1/bin:$PATH
mkdir -p pseudo tmp
mpirun -np 4 pw.x < atom.in > atom.out
E=$(awk '/!/ {{print $5}}' atom.out)
echo "{el}_isolated_atom_energy = $E Ry" > atom_energy.dat
echo "$E"
"""
    write_file(os.path.join(d, "run_atom.sh"), run_atom)

    # --- run_bulk.sh ---
    run_bulk = f"""#!/bin/bash
export PATH=/apps/software/q-e-qe-7.3.1/bin:$PATH
mkdir -p pseudo tmp
mpirun -np 4 pw.x < bulk.in > bulk.out
E=$(awk '/!/ {{print $5}}' bulk.out)
echo "{el}_bulk_total_energy = $E Ry" > bulk_energy.dat
echo "{el}_bulk_energy_per_atom = $(echo \"$E / {nat}\" | bc -l) Ry" >> bulk_energy.dat
echo "$E"
"""
    write_file(os.path.join(d, "run_bulk.sh"), run_bulk)

    print(f"{el}: atom.in + bulk.in + run scripts created")

# Copy pseudos from scripts/pseudo
pseudo_src = os.path.join(COHESIVE, "..", "scripts", "pseudo")
for el, info in ELEMENTS.items():
    src = os.path.join(pseudo_src, info["pseudo"])
    dst = os.path.join(COHESIVE, el, "pseudo", info["pseudo"])
    if not os.path.exists(dst):
        import shutil
        os.makedirs(os.path.dirname(dst), exist_ok=True)
        shutil.copy2(src, dst)
        print(f"  Copied {info['pseudo']}")

print("\nDone. All files generated.")
