#!/bin/bash
#PBS -N Mo_MC_DOS
#PBS -l select=1:ncpus=4:mpiprocs=4
#PBS -l walltime=12:00:00
#PBS -q qreg_1day_small
#PBS -j oe
#PBS -o dos_workflow.log

module load codes/QuantEspre-7.2
export OMP_NUM_THREADS=1

BASE=/localscratch/metshub/JYOTI/sunraj

run_compound() {
    local NAME=$1
    local INP_DIR=$2
    local MATDIR=$BASE/$NAME

    mkdir -p $MATDIR/pseudo $MATDIR/tmp

    # Copy pseudopotentials if needed
    for pp in Mo.pbesol-spn-kjpaw_psl.1.0.0.UPF C.pbesol-n-kjpaw_psl.1.0.0.UPF N.pbesol-n-kjpaw_psl.1.0.0.UPF; do
        [ -f $MATDIR/pseudo/$pp ] || cp $BASE/MoC/pseudo/$pp $MATDIR/pseudo/
    done

    echo "=== $NAME: SCF ==="
    mpirun -np 4 pw.x -in $INP_DIR/scf.in > $MATDIR/scf.out
    grep -q "JOB DONE" $MATDIR/scf.out || { echo "SCF failed for $NAME"; return 1; }

    echo "=== $NAME: NSCF ==="
    mpirun -np 4 pw.x -in $INP_DIR/nscf.in > $MATDIR/nscf.out
    grep -q "JOB DONE" $MATDIR/nscf.out || { echo "NSCF failed for $NAME"; return 1; }

    echo "=== $NAME: Total DOS ==="
    mpirun -np 4 dos.x -in $INP_DIR/dos.in > $MATDIR/dos.out
    grep -q "JOB DONE" $MATDIR/dos.out || { echo "dos.x failed for $NAME"; return 1; }

    echo "=== $NAME: Projected DOS ==="
    mpirun -np 4 projwfc.x -in $INP_DIR/projwfc.in > $MATDIR/projwfc.out
    grep -q "JOB DONE" $MATDIR/projwfc.out || { echo "projwfc.x failed for $NAME"; return 1; }

    echo "=== $NAME completed ==="
}

SCRIPT_DIR=$(cd "$(dirname "$0")" && pwd)

run_compound "MoN" "$SCRIPT_DIR/inputs/MoN"
run_compound "MoC" "$SCRIPT_DIR/inputs/MoC"

echo "=== All DOS calculations complete ==="
