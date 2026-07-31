#!/bin/bash
# Collect results from MMPD cluster and generate summary
PWD="sun@2026"
HOST="sunraj@10.194.16.11"
SCRATCH="/scratch/sunraj/reference_energies"
LOCAL_BASE="/Users/sunraj/Desktop/College/Summer Intern/reference_energies"
SSH_OPTS="-o StrictHostKeyChecking=no"

ELEMENTS_ATOM="Mn Fe Cr V Mo N C"
ELEMENTS_BULK="Mn Fe Cr V Mo"

mkdir -p "$LOCAL_BASE/logs"

echo "=== Collecting atom results ==="
for el in $ELEMENTS_ATOM; do
    echo "--- $el atom ---"
    mkdir -p "$LOCAL_BASE/atoms/$el"
    sshpass -p "$PWD" scp $SSH_OPTS "$HOST:$SCRATCH/atoms/$el/atom.out" "$LOCAL_BASE/atoms/$el/" 2>/dev/null || echo "  No atom.out"
    sshpass -p "$PWD" scp $SSH_OPTS "$HOST:$SCRATCH/atoms/$el/atom_energy.dat" "$LOCAL_BASE/atoms/$el/" 2>/dev/null || echo "  No atom_energy.dat"
done

echo "=== Collecting bulk results ==="
for el in $ELEMENTS_BULK; do
    echo "--- $el bulk ---"
    mkdir -p "$LOCAL_BASE/bulk/$el"
    sshpass -p "$PWD" scp $SSH_OPTS "$HOST:$SCRATCH/bulk/$el/vcrelax.out" "$LOCAL_BASE/bulk/$el/" 2>/dev/null || echo "  No vcrelax.out"
    sshpass -p "$PWD" scp $SSH_OPTS "$HOST:$SCRATCH/bulk/$el/scf.out" "$LOCAL_BASE/bulk/$el/" 2>/dev/null || echo "  No scf.out"
    sshpass -p "$PWD" scp $SSH_OPTS "$HOST:$SCRATCH/bulk/$el/bulk_energy.dat" "$LOCAL_BASE/bulk/$el/" 2>/dev/null || echo "  No bulk_energy.dat"
    sshpass -p "$PWD" scp $SSH_OPTS "$HOST:$SCRATCH/bulk/$el/bulk_status.dat" "$LOCAL_BASE/bulk/$el/" 2>/dev/null || echo "  No bulk_status.dat"
done

echo ""
echo "=== Generating atom_summary.txt ==="
SUMMARY_FILE="$LOCAL_BASE/atom_summary.txt"
echo "Element | Total energy (Ry) | Total energy (eV) | Final total magnetization | Convergence status" > "$SUMMARY_FILE"
echo "--------|--------------------|--------------------|---------------------------|---------------------" >> "$SUMMARY_FILE"

for el in $ELEMENTS_ATOM; do
    ENERGY=""
    EV=""
    MAG=""
    CONV="NOT CONVERGED"
    if [ -f "$LOCAL_BASE/atoms/$el/atom.out" ]; then
        ENERGY=$(awk '/!/ {print $5}' "$LOCAL_BASE/atoms/$el/atom.out")
        if [ -n "$ENERGY" ]; then
            EV=$(echo "$ENERGY * 13.6057" | bc -l)
        fi
        MAG=$(grep "total magnetization" "$LOCAL_BASE/atoms/$el/atom.out" | tail -1 | awk '{print $NF}')
        if grep -q "convergence has been achieved" "$LOCAL_BASE/atoms/$el/atom.out"; then
            CONV="CONVERGED"
        fi
    fi
    echo "$el | $ENERGY | $EV | $MAG | $CONV" >> "$SUMMARY_FILE"
done

cat "$SUMMARY_FILE"
