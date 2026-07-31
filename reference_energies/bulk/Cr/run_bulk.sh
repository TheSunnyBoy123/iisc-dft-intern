#!/bin/bash
export PATH=/apps/software/q-e-qe-7.3.1/bin:$PATH
mkdir -p tmp

# Step 1: vc-relax (AFM)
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

# Step 3: Generate SCF input with relaxed structure (AFM)
cat > scf.in << EOF
&CONTROL
    calculation  = 'scf'
    pseudo_dir   = '/scratch/sunraj/reference_energies/pseudo/'
    outdir       = './tmp/'
    prefix       = 'Cr_bulk'
    max_seconds  = 82800
/
&SYSTEM
    ibrav        = 3
    celldm(1)    = $RELAXED_A
    nat          = 2
    ntyp         = 2
    ecutwfc      = 80
    occupations  = 'smearing'
    smearing     = 'mp'
    degauss      = 0.02
    nspin        = 2
    starting_magnetization(1) = 0.7
    starting_magnetization(2) = -0.7
/
&ELECTRONS
    conv_thr     = 1.0D-5
    mixing_beta  = 0.3
    diagonalization = 'david'
/
ATOMIC_SPECIES
Cr1 51.996 Cr.pbesol-spn-kjpaw_psl.1.0.0.UPF
Cr2 51.996 Cr.pbesol-spn-kjpaw_psl.1.0.0.UPF
ATOMIC_POSITIONS (crystal)
Cr1 0.0 0.0 0.0
Cr2 0.5 0.5 0.5
K_POINTS (automatic)
10 10 10 0 0 0
EOF

# Step 4: Run SCF
mpirun -np 4 pw.x < scf.in > scf.out

# Step 5: Extract results
TOTAL_E=$(awk '/!/ {print $5}' scf.out)
MAG=$(grep "total magnetization" scf.out | tail -1 | awk '{print $NF}')
NAT=2
EPERATOM=$(echo "$TOTAL_E / $NAT" | bc -l)
# Extract local moments
LOCAL_MOM1=$(grep "atom    1" scf.out | tail -1 | awk '{print $NF}')
LOCAL_MOM2=$(grep "atom    2" scf.out | tail -1 | awk '{print $NF}')
echo "Cr_bulk_total_energy = $TOTAL_E Ry" > bulk_energy.dat
echo "Cr_bulk_energy_per_atom = $EPERATOM Ry" >> bulk_energy.dat
echo "Total magnetization = $MAG mu_B" >> bulk_energy.dat
echo "Local moment Cr1 = $LOCAL_MOM1 mu_B" >> bulk_energy.dat
echo "Local moment Cr2 = $LOCAL_MOM2 mu_B" >> bulk_energy.dat
echo "Relaxed celldm(1) = $RELAXED_A" >> bulk_energy.dat
echo "Relaxed a (A) = $(echo "$RELAXED_A * 0.529177" | bc -l)" >> bulk_energy.dat
echo "Total energy: $TOTAL_E Ry, Per atom: $EPERATOM Ry, Total mag: $MAG"
echo "Local moments: Cr1=$LOCAL_MOM1, Cr2=$LOCAL_MOM2"
