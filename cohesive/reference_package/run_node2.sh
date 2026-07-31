#!/bin/bash
export OMP_NUM_THREADS=1
for f in atoms/*_atom.in; do
n=$(basename $f .in)
mpirun -np 32 pw.x -in $f > ${n}.out
done
