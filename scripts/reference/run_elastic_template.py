#!/usr/bin/env python3
"""Elastic constants via stress-strain fitting.

Requires: relaxed_params.dat, scf_energy.dat from previous stages.
Generates 24 strained SCFs (6 types × 4 amplitudes), runs them, fits Cij.
"""

import subprocess, os, re, shutil, sys, time, json, math
import numpy as np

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
STRAIN_AMPS = [-0.010, -0.005, 0.005, 0.010]
STRAIN_TYPES = ["xx", "yy", "zz", "xy", "xz", "yz"]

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

E0 = None
try:
    with open(f"{SCR}/scf_energy.dat") as f:
        E0 = float(f.read().strip())
except:
    pass

def cell_str(c):
    return "\n".join(f"  {v[0]:20.14f}  {v[1]:20.14f}  {v[2]:20.14f}" for v in c)

def pos_str(positions):
    return "\n".join(f"{s}   {x:.10f}  {y:.10f}  {z:.10f}" for s, x, y, z in positions)

LOG = open(f"{SCR}/elastic_workflow.log", "a", buffering=1)
def log(msg):
    ts = time.strftime("%H:%M:%S")
    print(f"[{ts}] {msg}", flush=True)
    LOG.write(f"[{ts}] {msg}\n"); LOG.flush()

log(f"{COMPOUND} Elastic Constants (conv_thr=1e-4)")
log(f"E0 = {E0} Ry")

strain_dir = f"{SCR}/strain_calc"
if os.path.exists(strain_dir):
    shutil.rmtree(strain_dir)
os.makedirs(strain_dir)

def make_input(tag, strain_type, delta, ref_cell, ref_pos):
    outdir = f"{strain_dir}/{tag}"
    os.makedirs(outdir, exist_ok=True)

    a_vec, b_vec, c_vec = ref_cell

    if strain_type == "xx":
        new_cell = [[(1+delta)*v for v in a_vec], list(b_vec), list(c_vec)]
    elif strain_type == "yy":
        new_cell = [list(a_vec), [(1+delta)*v for v in b_vec], list(c_vec)]
    elif strain_type == "zz":
        new_cell = [list(a_vec), list(b_vec), [(1+delta)*v for v in c_vec]]
    elif strain_type == "xy":
        new_cell = [[a_vec[0]+delta/2*b_vec[0], a_vec[1]+delta/2*b_vec[1], a_vec[2]+delta/2*b_vec[2]],
                    list(b_vec), list(c_vec)]
    elif strain_type == "xz":
        new_cell = [[a_vec[0]+delta/2*c_vec[0], a_vec[1]+delta/2*c_vec[1], a_vec[2]+delta/2*c_vec[2]],
                    list(b_vec), list(c_vec)]
    elif strain_type == "yz":
        new_cell = [list(a_vec),
                    [b_vec[0]+delta/2*c_vec[0], b_vec[1]+delta/2*c_vec[1], b_vec[2]+delta/2*c_vec[2]],
                    list(c_vec)]

    return f"""\
&CONTROL
    calculation  = 'scf'
    pseudo_dir   = '{SHM}/pseudo/'
    outdir       = '{strain_dir}/{tag}'
    prefix       = '{COMPOUND}_strain'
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
{cell_str(new_cell)}
ATOMIC_POSITIONS (crystal)
{pos_str(ref_pos)}
"""

all_tags = []
for s in STRAIN_TYPES:
    for d in STRAIN_AMPS:
        tag = f"{s}_{d}"
        all_tags.append(tag)
        inp = make_input(tag, s, d, cell, positions)
        with open(f"{strain_dir}/{tag}.in", "w") as f:
            f.write(inp)

log(f"Running {len(all_tags)} strain SCFs...")
for i, tag in enumerate(all_tags):
    log(f"  [{i+1}/{len(all_tags)}] {tag}")
    cmd = f"{MPI_DIR}/bin/mpirun --oversubscribe -np {NP} {QE} -nk {NK} -ndiag {NDIAG} -in {strain_dir}/{tag}.in"
    env = os.environ.copy()
    env["OMP_NUM_THREADS"] = "1"
    with open(f"{strain_dir}/{tag}.out", "w") as f:
        subprocess.run(cmd, shell=True, stdout=f, stderr=subprocess.STDOUT, env=env)

def parse_stress(out_path):
    with open(out_path) as f:
        lines = f.readlines()
    for i, line in enumerate(lines):
        if "total   stress" in line and i + 3 < len(lines):
            try:
                r1 = [-float(x)/10 for x in lines[i+1].split()[3:6]]
                r2 = [-float(x)/10 for x in lines[i+2].split()[3:6]]
                r3 = [-float(x)/10 for x in lines[i+3].split()[3:6]]
                return [r1, r2, r3]
            except:
                pass
    return None

log("Extracting stress tensors...")
n_ok = 0
with open(f"{SCR}/strain_data.dat", "w") as f:
    f.write("# strain amplitude s11 s22 s33 s12 s13 s23 E_Ry\n")
    for tag in all_tags:
        out_path = f"{strain_dir}/{tag}.out"
        if not os.path.exists(out_path):
            continue
        energy = None
        with open(out_path) as fh:
            for line in fh:
                if line.startswith("!") and "total energy" in line:
                    energy = float(line.split()[-2])
        if energy is None:
            continue
        stress = parse_stress(out_path)
        if stress is None:
            continue
        s = tag.split("_")[0]
        d_val = tag.split("_")[1]
        s11, s22, s33 = stress[0][0], stress[1][1], stress[2][2]
        s12, s13, s23 = stress[0][1], stress[0][2], stress[1][2]
        f.write(f"{s}  {d_val}  {s11:.8f}  {s22:.8f}  {s33:.8f}  {s12:.8f}  {s13:.8f}  {s23:.8f}  {energy:.10f}\n")
        n_ok += 1

log(f"Extracted {n_ok}/{len(all_tags)}")

# --- Fit elastic constants (stress-strain) ---
data = np.loadtxt(f"{SCR}/strain_data.dat", skiprows=1, dtype=str)
if len(data.shape) == 1:
    data = data.reshape(1, -1)

t, de = data[:, 0], data[:, 1].astype(float)
s11, s22, s33 = data[:, 2].astype(float), data[:, 3].astype(float), data[:, 4].astype(float)
s12, s13, s23 = data[:, 5].astype(float), data[:, 6].astype(float), data[:, 7].astype(float)

def linfit(mask, x, y):
    return np.polyfit(x[mask], y[mask], 1)[0]

m = t == 'xx'
C11 = linfit(m, de, s11)
C12_f, C13_f = linfit(m, de, s22), linfit(m, de, s33)

m = t == 'yy'
C12_s = linfit(m, de, s11)
C22 = linfit(m, de, s22)
C23_f = linfit(m, de, s33)

m = t == 'zz'
C13_t = linfit(m, de, s11)
C23_s = linfit(m, de, s22)
C33 = linfit(m, de, s33)

m = t == 'xy'
C66 = linfit(m, 2*de, s12)
m = t == 'xz'
C55 = linfit(m, 2*de, s13)
m = t == 'yz'
C44 = linfit(m, 2*de, s23)

C12 = (C12_f + C12_s) / 2
C13 = (C13_f + C13_t) / 2
C23 = (C23_f + C23_s) / 2

detC = C11*C22*C33 + 2*C12*C13*C23 - C12**2*C33 - C13**2*C22 - C23**2*C11
S11 = (C22*C33 - C23**2) / detC
S22 = (C11*C33 - C13**2) / detC
S33 = (C11*C22 - C12**2) / detC
S12 = (C13*C23 - C12*C33) / detC
S13 = (C12*C23 - C13*C22) / detC
S23 = (C12*C13 - C23*C11) / detC
S44, S55, S66 = 1/C44, 1/C55, 1/C66

BV = (C11 + C22 + C33 + 2*(C12 + C13 + C23)) / 9
GV = (C11 + C22 + C33 - C12 - C13 - C23 + 3*(C44 + C55 + C66)) / 15
BR = 1 / (S11 + S22 + S33 + 2*(S12 + S13 + S23))
GR = 15 / (4*(S11 + S22 + S33) - 4*(S12 + S13 + S23) + 3*(S44 + S55 + S66))
BH = (BV + BR) / 2
GH = (GV + GR) / 2
YH = 9*BH*GH / (3*BH + GH)
nu = (3*BH - 2*GH) / (2*(3*BH + GH))
Pugh = BH / GH
AV = (GV - GR) / (GV + GR) * 100
A1 = 2*C44 / (C22 + C33 - 2*C23)
A2 = 2*C55 / (C11 + C33 - 2*C13)
A3 = 2*C66 / (C11 + C22 - 2*C12)
born = all([C11 > 0, C22 > 0, C33 > 0, C44 > 0, C55 > 0, C66 > 0,
            C11 + C22 - 2*C12 > 0, C11 + C33 - 2*C13 > 0,
            C22 + C33 - 2*C23 > 0, detC > 0])

log("=" * 60)
log(f"{COMPOUND} Elastic Constants")
log("=" * 60)
for t, v in [("C11", C11), ("C22", C22), ("C33", C33), ("C44", C44),
             ("C55", C55), ("C66", C66), ("C12", C12), ("C13", C13), ("C23", C23)]:
    log(f"  {t}={v:7.1f} GPa")
log(f"  BV={BV:7.1f} BR={BR:7.1f} BH={BH:7.1f}")
log(f"  GV={GV:7.1f} GR={GR:7.1f} GH={GH:7.1f}")
log(f"  Y={YH:7.1f} GPa  nu={nu:.4f}  B/G={Pugh:.4f}  AV={AV:.2f}%")
log(f"  A1={A1:.3f}  A2={A2:.3f}  A3={A3:.3f}")
log(f"  Born: {'PASS' if born else 'FAIL'}")

res = {k: round(v, 1) for k, v in [("C11", C11), ("C22", C22), ("C33", C33),
       ("C44", C44), ("C55", C55), ("C66", C66), ("C12", C12), ("C13", C13), ("C23", C23)]}
res.update({"BV": round(BV, 1), "BR": round(BR, 1), "BH": round(BH, 1),
            "GV": round(GV, 1), "GR": round(GR, 1), "GH": round(GH, 1),
            "YH": round(YH, 1), "nu": round(nu, 4), "Pugh": round(Pugh, 4),
            "AV": round(AV, 2), "A1": round(A1, 3), "A2": round(A2, 3),
            "A3": round(A3, 3), "born": bool(born)})

with open(f"{SCR}/elastic_constants.json", "w") as f:
    json.dump(res, f, indent=2)

with open(f"{SCR}/elastic_constants.dat", "w") as f:
    for k in ["C11", "C22", "C33", "C44", "C55", "C66", "C12", "C13", "C23"]:
        f.write(f"{k}={res[k]} GPa\n")
    f.write(f"BV={res['BV']} GV={res['GV']} BH={res['BH']} GH={res['GH']} YH={res['YH']} nu={res['nu']} Pugh={res['Pugh']}\nAV={res['AV']}%\n")
    f.write(f"A1={res['A1']} A2={res['A2']} A3={res['A3']} Born={'PASS' if res['born'] else 'FAIL'}\n")

LOG.close()
