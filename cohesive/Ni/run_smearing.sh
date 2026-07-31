#!/bin/bash
export PATH=/apps/software/q-e-qe-7.3.1/bin:$PATH
MAT=/scratch/sunraj/Ni
mkdir -p $MAT/pseudo $MAT/tmp
rm -f calc-smearing.dat smearing.* tmp/*
for sf in fd gauss mp mv; do
for se in 0.005 0.010 0.015 0.020 0.025 0.030; do
INP=smearing.$sf.$se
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
smearing     = '$sf'
degauss      = $se
ecutwfc      = 60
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
awk -v sfx="$sf" -v se="$se" '/!/ {printf"%-6s %1.3f %s\n",sfx,se,$5}' $INP.out >> calc-smearing.dat
done
done
