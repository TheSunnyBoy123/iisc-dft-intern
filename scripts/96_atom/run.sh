#!/bin/bash
# Fe48Ni48 vacancy calculation (stable SCF version)

cd "$(dirname "$0")" || exit 1

export PATH=/apps/software/q-e-qe-7.3.1/bin:$PATH

mkdir -p tmp

# =========================================================
# Parallel settings
# =========================================================

NP=16
NK=4

export OMP_NUM_THREADS=1

# =========================================================
# Run QE
# =========================================================

mpirun -np ${NP} pw.x -nk ${NK} -in input.in > output.out 2>&1
