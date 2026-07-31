#!/bin/bash
export PATH=/apps/software/q-e-qe-7.3.1/bin:$PATH
mkdir -p pseudo tmp
mpirun -np 4 pw.x < bulk.in > bulk.out
E=$(awk '/!/ {print $5}' bulk.out)
echo Cr_bulk_total_energy = $E Ry > bulk_energy.dat
echo Cr_bulk_energy_per_atom = $(echo "$E / 2" | bc -l) Ry >> bulk_energy.dat
echo $E
