#!/bin/bash
# gamma-Mn (001): bulk SCF + 15-layer slab
# Execute on compute node in tmux

MAT='/scratch/sunraj/Mn_wf/15layer'
BIN=/apps/software/q-e-qe-7.3.1/bin
NP_SLAB=${1:-32}

echo "=========================================="
echo "gamma-Mn (001) surface calculation"
echo "Date: $(date)"
echo "Host: $(hostname)"
echo "Slab cores: $NP_SLAB"
echo "=========================================="

# Step 1: Bulk SCF (spin-polarized)
echo ""
echo "--- Step 1: Bulk SCF (nspin=2) ---"
cd $MAT
mpirun -np 4 $BIN/pw.x -input mn_bulk_scf.in > mn_bulk_scf.out 2>&1
if grep -q "^!" mn_bulk_scf.out; then
    echo "Bulk SCF converged"
    E_TOT=$(grep "^!" mn_bulk_scf.out | tail -1 | awk '{print $5}')
    E_PER_ATOM=$(echo "$E_TOT / 4" | bc -l)
    echo "Bulk total: $E_TOT Ry"
    echo "Bulk per atom: $E_PER_ATOM Ry"
    echo "$E_PER_ATOM" > bulk_energy_per_atom.txt
else
    echo "ERROR: Bulk SCF failed"
    exit 1
fi

# Step 2: 15-layer slab SCF (spin-polarized)
echo ""
echo "--- Step 2: 15-layer slab SCF ---"
cd $MAT
mpirun -np $NP_SLAB $BIN/pw.x -input mn_slab_15.in > mn_slab_15.out 2>&1
if grep -q "^!" mn_slab_15.out; then
    echo "Slab SCF converged"
    E_SLAB=$(grep "^!" mn_slab_15.out | tail -1 | awk '{print $5}')
    echo "E_slab = $E_SLAB Ry"
    echo "$E_SLAB" > slab_energy.txt
else
    echo "ERROR: Slab SCF failed"
    exit 1
fi

# Step 3: pp.x
echo ""
echo "--- Step 3: pp.x ---"
cd $MAT
$BIN/pp.x -input pp.in > pp.out 2>&1
echo "pp.x done"

# Step 4: average.x
echo ""
echo "--- Step 4: average.x ---"
$BIN/average.x -input avg.in > avg.out 2>&1
echo "average.x done"

# Step 5: Results
echo ""
echo "=== RESULTS ==="

E_BULK_PER=$(cat bulk_energy_per_atom.txt 2>/dev/null || echo "NOT_FOUND")
echo "Bulk energy per atom: $E_BULK_PER Ry"

echo ""
echo "--- Slab Energy ---"
E_SLAB=$(cat slab_energy.txt 2>/dev/null || echo "NOT_FOUND")
echo "E_slab = $E_SLAB Ry"

echo ""
echo "--- Fermi Energy ---"
grep "Fermi" mn_slab_15.out
E_FERMI=$(grep "Fermi" mn_slab_15.out | awk '{print $5}')

echo ""
echo "--- Vacuum Potential ---"
echo "Top:"
tail -3 avg.dat
echo "Bottom:"
head -3 avg.dat
V_TOP=$(tail -1 avg.dat | awk '{print $3}')
V_BOT=$(head -1 avg.dat | awk '{print $3}')

echo ""
echo "--- Work Function ---"
if [ -n "$E_FERMI" ] && [ -n "$V_TOP" ]; then
    V_TOP_eV=$(echo "$V_TOP * 13.6058" | bc -l)
    WF=$(echo "$V_TOP_eV - $E_FERMI" | bc -l)
    echo "V_top = $V_TOP Ry = $V_TOP_eV eV"
    echo "E_Fermi = $E_FERMI eV"
    echo "Phi = $WF eV"
    V_BOT_eV=$(echo "$V_BOT * 13.6058" | bc -l)
    WF_BOT=$(echo "$V_BOT_eV - $E_FERMI" | bc -l)
    echo "V_bot = $V_BOT Ry = $V_BOT_eV eV"
    echo "Phi(bot) = $WF_BOT eV"
fi

echo ""
echo "--- Surface Energy ---"
if [ "$E_BULK_PER" != "NOT_FOUND" ] && [ "$E_SLAB" != "NOT_FOUND" ]; then
    AREA=$(echo "2.7295 * 2.7295" | bc -l)
    TWO_A=$(echo "2 * $AREA" | bc -l)
    DIFF=$(echo "$E_SLAB - 15 * $E_BULK_PER" | bc -l)
    GAMMA_RY=$(echo "$DIFF / $TWO_A" | bc -l)
    GAMMA_eV=$(echo "$GAMMA_RY * 13.6058" | bc -l)
    GAMMA_J=$(echo "$GAMMA_eV * 16.0217" | bc -l)
    echo "E_slab = $E_SLAB Ry"
    echo "15 * E_bulk = $(echo "15 * $E_BULK_PER" | bc -l) Ry"
    echo "A = $AREA A^2"
    echo "2A = $TWO_A A^2"
    echo "gamma = $GAMMA_RY Ry/A^2 = $GAMMA_eV eV/A^2 = $GAMMA_J J/m^2"
fi

echo ""
echo "=========================================="
echo "DONE"
echo "=========================================="
