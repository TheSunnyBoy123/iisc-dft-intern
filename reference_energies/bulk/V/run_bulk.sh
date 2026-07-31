#!/bin/bash
export PATH=/apps/software/q-e-qe-7.3.1/bin:$PATH
mkdir -p tmp

# Step 1: vc-relax
mpirun -np 4 pw.x < vcrelax.in > vcrelax.out

# Check convergence
if grep -q "JOB DONE" vcrelax.out; then
    echo "vc-relax completed successfully" > bulk_status.dat
else
    echo "WARNING: JOB DONE not found in vcrelax.out" > bulk_status.dat
fi

# Step 2: Extract relaxed lattice parameter
RELAXED_A=$(awk '/Begin final coordinates/,0' vcrelax.out | grep "celldm(1)" | tail -1 | sed 's/.*celldm(1)=//' | sed 's/,.*//')
if [ -z "$RELAXED_A" ]; then
    RELAXED_A=$(grep "celldm(1)" vcrelax.out | tail -1 | sed 's/.*celldm(1)=//' | sed 's/,.*//')
fi
echo "Relaxed celldm(1) = $RELAXED_A" | tee -a bulk_status.dat

# Step 3: Generate SCF input with relaxed structure
cat > scf.in << EOF
&CONTROL
    calculation  = 'scf'
    pseudo_dir   = '/scratch/sunraj/reference_energies/pseudo/'
    outdir       = './tmp/'
    prefix       = 'V_bulk'
    max_seconds  = 82800
/
&SYSTEM
    ibrav        = 3
    celldm(1)    = $RELAXED_A
    nat          = 2
    ntyp         = 1
    ecutwfc      = 80
    occupations  = 'smearing'
    smearing     = 'mp'
    degauss      = 0.02
/
&ELECTRONS
    conv_thr     = 1.0D-5
    mixing_beta  = 0.3
    diagonalization = 'david'
/
ATOMIC_SPECIES
V 50.942 V.pbesol-spnl-kjpaw_psl.1.0.0.UPF
ATOMIC_POSITIONS (crystal)
V 0.0 0.0 0.0
V 0.5 0.5 0.5
K_POINTS (automatic)
10 10 10 0 0 0
EOF

# Step 4: Run SCF
mpirun -np 4 pw.x < scf.in > scf.out

# Step 5: Extract results
TOTAL_E=$(awk '/!/ {print $5}' scf.out)
NAT=2
EPERATOM=$(echo "$TOTAL_E / $NAT" | bc -l)
echo "V_bulk_total_energy = $TOTAL_E Ry" > bulk_energy.dat
echo "V_bulk_energy_per_atom = $EPERATOM Ry" >> bulk_energy.dat
echo "Relaxed celldm(1) = $RELAXED_A" >> bulk_energy.dat
echo "Relaxed a (A) = $(echo "$RELAXED_A * 0.529177" | bc -l)" >> bulk_energy.dat
echo "Total energy: $TOTAL_E Ry, Per atom: $EPERATOM Ry"
