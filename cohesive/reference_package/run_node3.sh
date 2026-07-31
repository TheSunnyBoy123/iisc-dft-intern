#!/bin/bash
export OMP_NUM_THREADS=1
mpirun -np 48 pw.x -in bulk/Mn_vcrelax.in > Mn.out &
mpirun -np 48 pw.x -in bulk/Fe_vcrelax.in > Fe.out &
mpirun -np 64 pw.x -in bulk/Cr_vcrelax.in > Cr.out &
mpirun -np 32 pw.x -in bulk/V_vcrelax.in > V.out &
mpirun -np 32 pw.x -in bulk/Mo_vcrelax.in > Mo.out &
wait
