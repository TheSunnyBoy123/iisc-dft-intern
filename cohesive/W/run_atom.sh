#!/bin/bash
export PATH=/apps/software/q-e-qe-7.3.1/bin:$PATH
mkdir -p pseudo tmp
cat > W_atom.in << EOF
&CONTROL
 calculation='scf',
 prefix='W_atom',
 pseudo_dir='./pseudo/',
 outdir='./tmp/',
 max_seconds=82800
/
&SYSTEM
 ibrav=1,
 celldm(1)=37.8,
 nat=1,
 ntyp=1,
 ecutwfc=60,
 occupations='fixed'
/
&ELECTRONS
 conv_thr=1.0d-6
 mixing_beta=0.3
 startingpot='atomic'
 startingwfc='atomic'
/
ATOMIC_SPECIES
W 183.84 W.pbe-spn-kjpaw_psl.1.0.0.UPF
ATOMIC_POSITIONS angstrom
W 0.0 0.0 0.0
K_POINTS gamma
EOF
mpirun -np 4 pw.x < W_atom.in > W_atom.out
E=$(awk '/!/ {print $5}' W_atom.out)
echo "W_isolated_atom_energy = $E Ry" > W_atom_energy.dat
echo "W_isolated_atom_energy = $E Ry"
