#!/usr/bin/env python3
"""Generate QE input files for γ-Mn (001) work function + surface energy."""

import os

OUTDIR = "/scratch/sunraj/Mn_wf/50layer"
PSEUDO_DIR = f"{OUTDIR}/pseudo"
TMP_DIR = f"{OUTDIR}/tmp"

PSEUDO = "Mn.pbesol-spn-kjpaw_psl.0.3.1.UPF"
A_BULK = 3.8601          # fcc lattice constant (Å)
A_SURF = 2.7295          # surface in-plane (a/√2)
INTERLAYER = A_BULK / 2  # 1.93 Å
VACUUM = 10.0            # Å
N_LAYERS = 50
SLAB_HEIGHT = N_LAYERS * INTERLAYER
CELL_Z = SLAB_HEIGHT + VACUUM

# Write bulk vc-relax input
def write_bulk_input():
    content = f"""&CONTROL
    calculation  = 'vc-relax'
    pseudo_dir   = '{PSEUDO_DIR}/'
    outdir       = '{TMP_DIR}/'
    prefix       = 'mn_bulk'
    verbosity    = 'high'
    tprnfor      = .true.
    tstress      = .true.
    disk_io      = 'low'
    wf_collect   = .false.
/
&SYSTEM
    ibrav        = 2
    a            = {A_BULK}
    nat          = 4
    ntyp         = 1
    ecutwfc      = 70
    ecutrho      = 560
    occupations  = 'smearing'
    smearing     = 'mv'
    degauss      = 0.02
    nspin        = 2
    starting_magnetization(1) = 0.7
    nosym        = .false.
    noinv        = .false.
/
&ELECTRONS
    conv_thr     = 1.0D-6
    mixing_beta  = 0.3
    electron_maxstep = 200
    diagonalization = 'david'
    startingpot  = 'atomic'
    startingwfc  = 'atomic+random'
/
&IONS
    ion_dynamics = 'bfgs'
/
&CELL
    cell_dynamics = 'bfgs'
/
ATOMIC_SPECIES
Mn 54.938 {PSEUDO}

ATOMIC_POSITIONS (crystal)
Mn 0.00 0.00 0.00
Mn 0.50 0.50 0.00
Mn 0.50 0.00 0.50
Mn 0.00 0.50 0.50

K_POINTS (automatic)
15 15 15 0 0 0
"""
    with open("mn_bulk.in", "w") as f:
        f.write(content)
    print("Written: mn_bulk.in")


# Write 100-layer slab SCF input
def write_slab_input():
    # Bottom vacuum = top vacuum = VACUUM/2
    bottom_vac = VACUUM / 2
    atom_lines = []
    for i in range(N_LAYERS):
        z_frac = (bottom_vac + (i + 0.5) * INTERLAYER) / CELL_Z
        if i % 2 == 0:
            atom_lines.append(f"Mn 0.00000000  0.00000000  {z_frac:.8f}")
        else:
            atom_lines.append(f"Mn 0.50000000  0.50000000  {z_frac:.8f}")

    atoms_str = "\n".join(atom_lines)

    content = f"""&CONTROL
    calculation  = 'scf'
    pseudo_dir   = '{PSEUDO_DIR}/'
    outdir       = '{TMP_DIR}/'
    prefix       = 'mn_slab_100'
    verbosity    = 'high'
    tprnfor      = .true.
    tstress      = .true.
    disk_io      = 'low'
    wf_collect   = .false.
/
&SYSTEM
    ibrav        = 0
    nat          = {N_LAYERS}
    ntyp         = 1
    ecutwfc      = 70
    ecutrho      = 560
    occupations  = 'smearing'
    smearing     = 'mv'
    degauss      = 0.02
    nspin        = 2
    starting_magnetization(1) = 0.7
    nosym        = .true.
    noinv        = .true.
/
&ELECTRONS
    conv_thr     = 1.0D-6
    mixing_beta  = 0.3
    electron_maxstep = 200
    diagonalization = 'david'
    startingpot  = 'atomic'
    startingwfc  = 'atomic+random'
/

ATOMIC_SPECIES
Mn 54.938 {PSEUDO}

ATOMIC_POSITIONS (crystal)
{atoms_str}

K_POINTS (automatic)
15 15 1 0 0 0

CELL_PARAMETERS (angstrom)
{A_SURF}  0.0000  0.0000
0.0000  {A_SURF}  0.0000
0.0000  0.0000  {CELL_Z:.4f}
"""
    with open("mn_slab_100.in", "w") as f:
        f.write(content)
    print(f"Written: mn_slab_100.in ({N_LAYERS} atoms, cell_z={CELL_Z:.2f} Å)")


# Write pp.x input
def write_pp_input():
    content = f"""&INPUTPP
    prefix     = 'mn_slab_100'
    outdir     = '{TMP_DIR}/'
    filplot    = 'reduced_100.pot'
    plot_num   = 11
/

&PLOT
    iflag        = 3
    output_format = 3
    filepp       = 'reduced_100.pp'
/
"""
    with open("pp.in", "w") as f:
        f.write(content)
    print("Written: pp.in")


# Write average.x input
def write_average_input():
    # Interlayer spacing in bohr: 1.93 Å * 1.88973 = 3.647 bohr
    window_au = INTERLAYER * 1.88973
    # Number of slices: cell_z * 100 / interlayer (100 slices per interlayer spacing)
    n_slices = int(CELL_Z / INTERLAYER * 100)
    # Round to nearest nice number
    n_slices = ((n_slices + 50) // 100) * 100

    content = f"""1
reduced_100.pot
1
{n_slices}
3
{window_au:.3f}
"""
    with open("avg.in", "w") as f:
        f.write(content)
    print(f"Written: avg.in (n_slices={n_slices}, window={window_au:.3f} bohr)")


# Write the cluster run script
def write_run_script():
    script = """#!/bin/bash
# Run script for gamma-Mn (001) 100-layer slab
# Execute on compute node in tmux

MAT=""" + repr(OUTDIR) + """
BIN=/apps/software/q-e-qe-7.3.1/bin
NP=${1:-32}

echo "=========================================="
echo "Starting gamma-Mn bulk + slab calculation"
echo "Date: $(date)"
echo "Host: $(hostname)"
echo "Cores: $NP"
echo "=========================================="

# Step 1: Bulk vc-relax
echo ""
echo "--- Step 1: Bulk vc-relax ---"
cd $MAT
mpirun -np 4 $BIN/pw.x -input mn_bulk.in > mn_bulk.out 2>&1
if grep -q "Begin final coordinates" mn_bulk.out; then
    echo "Bulk vc-relax converged successfully"
    E_BULK_TOT=$(awk '/!/ {printf "%.8f", $5}' mn_bulk.out)
    E_BULK_PER_ATOM=$(echo "$E_BULK_TOT / 4" | bc -l)
    echo "Bulk total energy: $E_BULK_TOT Ry"
    echo "Bulk energy per atom: $E_BULK_PER_ATOM Ry"
    echo "$E_BULK_PER_ATOM" > bulk_energy_per_atom.txt
else
    echo "WARNING: Bulk vc-relax may not have converged"
fi

# Step 2: 100-layer slab SCF
echo ""
echo "--- Step 2: 100-layer slab SCF ---"
cd $MAT
mpirun -np $NP $BIN/pw.x -input mn_slab_100.in > mn_slab_100.out 2>&1
if grep -q "!" mn_slab_100.out; then
    echo "Slab SCF converged"
else
    echo "WARNING: Slab SCF may not have converged"
fi

# Step 3: pp.x - electrostatic potential
echo ""
echo "--- Step 3: pp.x potential extraction ---"
$BIN/pp.x -input pp.in > pp.out 2>&1
echo "pp.x done"

# Step 4: average.x - planar averaging
echo ""
echo "--- Step 4: average.x planar averaging ---"
$BIN/average.x -input avg.in > avg.out 2>&1
echo "average.x done"

# Step 5: Extract results
echo ""
echo "--- Results ---"
echo "=== Bulk energy ==="
E_BULK_PER_ATOM=$(cat bulk_energy_per_atom.txt 2>/dev/null || echo "NOT_FOUND")
echo "E_bulk (per atom) = $E_BULK_PER_ATOM Ry"

echo ""
echo "=== Slab SCF Results ==="
grep "!" mn_slab_100.out | tail -1
E_SLAB=$(awk '/!/ {printf "%.8f", $5}' mn_slab_100.out)
grep "Fermi" mn_slab_100.out
E_FERMI=$(grep "Fermi" mn_slab_100.out | awk '{print $5}')

echo ""
echo "=== Vacuum Potential ==="
echo "Top of cell:"
tail -3 avg.dat
echo "Bottom of cell:"
head -3 avg.dat
V_VAC_TOP=$(tail -1 avg.dat | awk '{print $3}')
V_VAC_BOT=$(head -1 avg.dat | awk '{print $3}')

echo ""
echo "=== Work Function ==="
if [ -n "$E_FERMI" ] && [ -n "$V_VAC_TOP" ]; then
    V_VAC_eV=$(echo "$V_VAC_TOP * 13.6058" | bc -l)
    WF=$(echo "$V_VAC_eV - $E_FERMI" | bc -l)
    echo "V_vacuum = $V_VAC_TOP Ry = $V_VAC_eV eV"
    echo "E_Fermi  = $E_FERMI eV"
    echo "Work function Phi = $WF eV"
    echo ""
    echo "Using bottom vacuum:"
    V_VAC_BOT_eV=$(echo "$V_VAC_BOT * 13.6058" | bc -l)
    WF_BOT=$(echo "$V_VAC_BOT_eV - $E_FERMI" | bc -l)
    echo "V_vacuum(bot) = $V_VAC_BOT Ry = $V_VAC_BOT_eV eV"
    echo "Work function Phi(bot) = $WF_BOT eV"
fi

echo ""
echo "=== Surface Energy ==="
if [ -n "$E_BULK_PER_ATOM" ] && [ -n "$E_SLAB" ]; then
    AREA=$(echo \"""" + str(A_SURF) + """ * """ + str(A_SURF) + """\" | bc -l)
    TWO_A=$(echo "2 * $AREA" | bc -l)
    DIFF=$(echo "$E_SLAB - 100 * $E_BULK_PER_ATOM" | bc -l)
    GAMMA_RY=$(echo "$DIFF / $TWO_A" | bc -l)
    GAMMA_eV=$(echo "$GAMMA_RY * 13.6058" | bc -l)
    GAMMA_J=$(echo "$GAMMA_eV * 16.0217" | bc -l)
    echo "E_slab = $E_SLAB Ry"
    echo "100 * E_bulk = $(echo "100 * $E_BULK_PER_ATOM" | bc -l) Ry"
    echo "Surface area A = $AREA Angstrom^2"
    echo "2A = $TWO_A Angstrom^2"
    echo "gamma = $GAMMA_RY Ry/A^2 = $GAMMA_eV eV/A^2"
    echo "gamma = $GAMMA_J J/m^2"
fi

echo ""
echo "=========================================="
echo "Calculation complete!"
echo "Date: $(date)"
echo "=========================================="
"""
    with open("run.sh", "w") as f:
        f.write(script)
    os.chmod("run.sh", 0o755)
    print("Written: run.sh")


if __name__ == "__main__":
    write_bulk_input()
    write_slab_input()
    write_pp_input()
    write_average_input()
    write_run_script()
    print("\\nAll input files generated successfully!")
    print(f"  - Slab height: {SLAB_HEIGHT:.2f} A")
    print(f"  - Cell height: {CELL_Z:.2f} A")
    print(f"  - Vacuum: {VACUUM} A")
    print(f"\\nUpload to cluster:")
    print(f"  sshpass -p 'sun@2026' scp mn_*.in pp.in avg.in run.sh sunraj@10.194.16.11:{OUTDIR}/")
