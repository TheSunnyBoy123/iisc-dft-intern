&CONTROL
 calculation='scf',
 prefix='ni_atom',
 pseudo_dir='/scratch/sunraj/Ni/pseudo/',
 outdir='./tmp/'
 max_seconds=82800
/
&SYSTEM
 ibrav=1,
 celldm(1)=37.8,
 nat=1,
 ntyp=1,
 ecutwfc=60,
 occupations='fixed',
 nspin=2,
 starting_magnetization(1)=0.8,
/
&ELECTRONS
 conv_thr=1.0d-8
 mixing_beta=0.3
 startingpot='atomic'
 startingwfc='atomic'
/
ATOMIC_SPECIES
Ni 58.6934 
ATOMIC_POSITIONS angstrom
Ni 0.0 0.0 0.0
K_POINTS gamma