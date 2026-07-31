#!/usr/bin/env python3
"""Reference SCF from relaxed structure.

Requires: relaxed_params.dat from vc-relax stage.
"""

import subprocess, os, re, shutil, sys, math

COMPOUND = "REPLACE"
SHM = f"/dev/shm/sunraj/{COMPOUND}"
SCR = f"/scratch/sunraj/{COMPOUND}"
PSEUDO_LIST = ["Fe.pbesol-spn-kjpaw_psl.1.0.0.UPF",
               "C.pbesol-n-kjpaw_psl.1.0.0.UPF"]
SPECIES_BLOCK = """ATOMIC_SPECIES
Fe  55.845  Fe.pbesol-spn-kjpaw_psl.1.0.0.UPF
C   12.011  C.pbesol-n-kjpaw_psl.1.0.0.UPF"""
KX, KY, KZ = 4, 4, 4
NP = 8; NK = 2; NDIAG = 1

QE = "/apps/software/q-e-qe-7.3.1/bin/pw.x"
MPI_DIR = "/apps/openmpi/5.0.5"

os.makedirs(f"{SHM}/pseudo", exist_ok=True)
for pp in PSEUDO_LIST:
    dst = f"{SHM}/pseudo/{pp}"
    if not os.path.exists(dst):
        shutil.copy(f"{SCR}/{pp}", dst)

with open(f"{SCR}/relaxed_params.dat") as f:
    text = f.read()

cell_match = re.search(r'cell:\n((?:\s+[-\d.]+\s+[-\d.]+\s+[-\d.]+\n){3})', text)
cell = [[float(x) for x in row.split()] for row in cell_match.group(1).strip().split('\n')]

pos_match = re.search(r'positions:\n((?:\s*\S+\s+[-\d.]+\s+[-\d.]+\s+[-\d.]+\n)+)', text)
positions = []
for line in pos_match.group(1).strip().split('\n'):
    parts = line.split()
    positions.append((parts[0], float(parts[1]), float(parts[2]), float(parts[3])))

nat = len(positions)
ntyp = len(set(p[0] for p in positions))

def cell_str(c):
    return "\n".join(f"  {v[0]:20.14f}  {v[1]:20.14f}  {v[2]:20.14f}" for v in c)

def pos_str(positions):
    return "\n".join(f"{s}   {x:.10f}  {y:.10f}  {z:.10f}" for s, x, y, z in positions)

outdir = f"{SHM}/scf_tmp"
os.makedirs(outdir, exist_ok=True)

scf_in = f"""\
&CONTROL
    calculation  = 'scf'
    pseudo_dir   = '{SHM}/pseudo/'
    outdir       = '{outdir}'
    prefix       = '{COMPOUND}'
    verbosity    = 'high'
    tstress      = .true.
    tprnfor      = .true.
    disk_io      = 'medium'
/
&SYSTEM
    ibrav        = 0
    nat          = {nat}
    ntyp         = {ntyp}
    ecutwfc      = 80
    occupations  = 'smearing'
    smearing     = 'mp'
    degauss      = 0.02
/
&ELECTRONS
    conv_thr         = 1.0D-4
    mixing_beta      = 0.3
    mixing_mode      = 'plain'
    diagonalization  = 'david'
/
{SPECIES_BLOCK}
K_POINTS (automatic)
{KX} {KY} {KZ} 0 0 0
CELL_PARAMETERS (angstrom)
{cell_str(cell)}
ATOMIC_POSITIONS (crystal)
{pos_str(positions)}
"""

in_path = f"{SHM}/scf.in"
out_path = f"{SCR}/scf.out"

with open(in_path, "w") as f:
    f.write(scf_in)

cmd = f"{MPI_DIR}/bin/mpirun --oversubscribe -np {NP} {QE} -nk {NK} -ndiag {NDIAG} -in {in_path}"
env = os.environ.copy()
env["OMP_NUM_THREADS"] = "1"

with open(out_path, "w") as f:
    subprocess.run(cmd, shell=True, stdout=f, stderr=subprocess.STDOUT, env=env)

with open(out_path) as f:
    txt = f.read()

energy = None
for line in txt.split('\n'):
    if line.startswith("!") and "total energy" in line:
        energy = float(line.split()[-2])

with open(f"{SCR}/scf_energy.dat", "w") as f:
    f.write(f"{energy}\n")

print(f"SCF energy: {energy} Ry", flush=True)
