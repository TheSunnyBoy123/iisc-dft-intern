#!/bin/bash
export PATH=/apps/software/q-e-qe-7.3.1/bin:$PATH
mkdir -p pseudo tmp
mpirun -np 4 pw.x < atom.in > atom.out
E=$(awk '/!/ {print $5}' atom.out)
echo Mo_isolated_atom_energy = $E Ry > atom_energy.dat
echo $E
