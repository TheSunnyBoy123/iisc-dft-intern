#!/bin/bash
export PATH=/apps/software/q-e-qe-7.3.1/bin:$PATH
MAT=/scratch/sunraj/Ni
mkdir -p $MAT/pseudo $MAT/tmp
rm -f calc-ecut.dat ecut.* tmp/*
for ecut in 30 40 50 60; do
INP=ecut.$ecut
cat > $INP.in << EOF
&CONTROL
calculation  = 'scf'
pseudo_dir   = '${MAT}/pseudo/'
outdir       = '${MAT}/tmp/'
prefix       = 'ni'
/
&SYSTEM
ibrav        = 2
celldm(1)    = 6.5671
nat          = 4
ntyp         = 1
occupations  = 'smearing'
smearing     = 'mv'
degauss      = 0.02
ecutwfc      = $ecut
nspin        = 2
starting_magnetization(1) = 0.6
/
&ELECTRONS
mixing_beta  = 0.7
conv_thr     = 1.0D-6
/
ATOMIC_SPECIES
Ni 58.6934 Ni.pbesol-spn-kjpaw_psl.1.0.0.UPF
ATOMIC_POSITIONS (crystal)
Ni 0.0 0.0 0.0
Ni 0.0 0.5 0.5
Ni 0.5 0.0 0.5
Ni 0.5 0.5 0.0
K_POINTS (automatic)
8 8 8 0 0 0
EOF
mpirun -np 4 pw.x < $INP.in > $INP.out
awk -v e="$ecut" '/!/ {printf"%d %s\n",e,$5}' $INP.out >> calc-ecut.dat
done
