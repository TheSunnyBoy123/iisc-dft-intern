#!/usr/bin/env python3
"""vc-relax: POSCAR -> relaxed structure.

Usage:
  Place in workflow/ alongside submit_vcrelax.pbs.
  Set COMPOUND, SHM, SCR, POSCAR_PATH below.
  Pseudopotentials must be in SCR/ (same dir as POSCAR).
"""

import subprocess, os, re, shutil, sys, math

# --- USER SETTINGS ---
COMPOUND = "REPLACE"
SHM = f"/dev/shm/sunraj/{COMPOUND}"
SCR = f"/scratch/sunraj/{COMPOUND}"
POSCAR_PATH = f"{SCR}/REPLACE.poscar"   # or POSCAR
PSEUDO_LIST = ["Fe.pbesol-spn-kjpaw_psl.1.0.0.UPF",
               "C.pbesol-n-kjpaw_psl.1.0.0.UPF"]
SPECIES_BLOCK = """ATOMIC_SPECIES
Fe  55.845  Fe.pbesol-spn-kjpaw_psl.1.0.0.UPF
C   12.011  C.pbesol-n-kjpaw_psl.1.0.0.UPF"""

KX, KY, KZ = 4, 4, 4   # k-point mesh
NP = 8                   # MPI processes
NK = 2                   # k-point pools
NDIAG = 1                # diagonalization procs per pool
# --- END USER SETTINGS ---

QE = "/apps/software/q-e-qe-7.3.1/bin/pw.x"
MPI_DIR = "/apps/openmpi/5.0.5"

os.makedirs(f"{SHM}/vcrelax_tmp", exist_ok=True)
os.makedirs(f"{SHM}/pseudo", exist_ok=True)
for pp in PSEUDO_LIST:
    shutil.copy(f"{SCR}/{pp}", f"{SHM}/pseudo/{pp}")

with open(POSCAR_PATH) as f:
    lines = f.readlines()

scale = float(lines[1].strip())
cell = [[float(x) * scale for x in lines[i].split()] for i in range(2, 5)]
species_names = lines[5].strip().split()
species_counts = [int(x) for x in lines[6].strip().split()]
nat = sum(species_counts)
ntyp = len(species_names)

pos_lines = []
for i in range(8, 8 + nat):
    parts = lines[i].strip().split()
    try:
        float(parts[0])
        sp = re.sub(r'[0-9+\-]+$', '', parts[3])
        x, y, z = float(parts[0]), float(parts[1]), float(parts[2])
    except ValueError:
        sp = re.sub(r'[0-9+\-]+$', '', parts[0])
        x, y, z = float(parts[1]), float(parts[2]), float(parts[3])
    pos_lines.append((sp, x, y, z))

def cell_str(c):
    return "\n".join(f"  {v[0]:20.14f}  {v[1]:20.14f}  {v[2]:20.14f}" for v in c)

def pos_str(positions):
    return "\n".join(f"{s}   {x:.10f}  {y:.10f}  {z:.10f}" for s, x, y, z in positions)

vcrelax_in = f"""\
&CONTROL
    calculation   = 'vc-relax'
    pseudo_dir    = '{SHM}/pseudo/'
    outdir        = '{SHM}/vcrelax_tmp'
    prefix        = '{COMPOUND}'
    forc_conv_thr = 1.0D-4
    etot_conv_thr = 1.0D-6
    disk_io       = 'low'
/
&SYSTEM
    ibrav         = 0
    nat           = {nat}
    ntyp          = {ntyp}
    ecutwfc       = 80
    occupations   = 'smearing'
    smearing      = 'mp'
    degauss       = 0.02
/
&ELECTRONS
    conv_thr         = 1.0D-4
    mixing_beta      = 0.15
    mixing_mode      = 'local-TF'
    electron_maxstep = 250
    diagonalization  = 'david'
/
&IONS
    ion_dynamics  = 'bfgs'
/
&CELL
    cell_dynamics = 'bfgs'
    press_conv_thr = 0.5
/
{SPECIES_BLOCK}
K_POINTS (automatic)
{KX} {KY} {KZ} 0 0 0
CELL_PARAMETERS (angstrom)
{cell_str(cell)}
ATOMIC_POSITIONS (crystal)
{pos_str(pos_lines)}
"""

in_path = f"{SHM}/vcrelax.in"
out_path = f"{SCR}/vcrelax.out"

with open(in_path, "w") as f:
    f.write(vcrelax_in)

if os.path.exists(out_path):
    shutil.move(out_path, f"{SCR}/vcrelax_old_{int(time.time())}.out")

cmd = f"{MPI_DIR}/bin/mpirun --oversubscribe -np {NP} {QE} -nk {NK} -ndiag {NDIAG} -in {in_path}"
env = os.environ.copy()
env["OMP_NUM_THREADS"] = "1"

with open(out_path, "w") as f:
    subprocess.run(cmd, shell=True, stdout=f, stderr=subprocess.STDOUT, env=env)

with open(out_path) as f:
    txt = f.read()

if "JOB DONE" not in txt:
    print("WARNING: vc-relax may not have converged", flush=True)

cell_blocks = re.findall(
    r'CELL_PARAMETERS \(angstrom\)\n((?:\s+[-\d.]+\s+[-\d.]+\s+[-\d.]+\n){3})', txt)
if not cell_blocks:
    print("ERROR: No CELL_PARAMETERS found", flush=True)
    sys.exit(1)
relaxed_cell = [[float(x) for x in row.split()] for row in cell_blocks[-1].strip().split('\n')]

pos_blocks = re.findall(
    r'ATOMIC_POSITIONS \(crystal\)\n((?:\s*\S+\s+[-\d.]+\s+[-\d.]+\s+[-\d.]+\n)+)', txt)
if not pos_blocks:
    print("ERROR: No ATOMIC_POSITIONS found", flush=True)
    sys.exit(1)
relaxed_pos = []
for line in pos_blocks[-1].strip().split('\n'):
    parts = line.split()
    sp = re.sub(r'[0-9+\-]+$', '', parts[0])
    relaxed_pos.append((sp, float(parts[1]), float(parts[2]), float(parts[3])))

with open(f"{SCR}/relaxed_params.dat", "w") as f:
    f.write("cell:\n" + cell_str(relaxed_cell) + "\n")
    f.write("positions:\n" + pos_str(relaxed_pos) + "\n")

def vec_norm(v):
    return math.sqrt(v[0]**2 + v[1]**2 + v[2]**2)

a, b, c = [vec_norm(v) for v in relaxed_cell]
vol = abs(sum(relaxed_cell[0][i] * (relaxed_cell[1][(i+1)%3] * relaxed_cell[2][(i+2)%3] -
                                     relaxed_cell[1][(i+2)%3] * relaxed_cell[2][(i+1)%3])
              for i in range(3)))
print(f"Relaxed: a={a:.6f} b={b:.6f} c={c:.6f} V={vol:.4f} A^3", flush=True)
print(f"Saved to {SCR}/relaxed_params.dat", flush=True)
