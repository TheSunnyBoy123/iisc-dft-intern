#!/bin/bash
# Deploy fixes to cluster and resubmit all jobs
PWD="sun@2026"
HOST="sunraj@10.194.16.11"
SCRATCH="/scratch/sunraj/reference_energies"
LOCAL_BASE="/Users/sunraj/Desktop/College/Summer Intern/reference_energies"
SSH_OPTS="-o StrictHostKeyChecking=no"
AOMS="Mn Fe Cr V Mo N C"
BLKS="Mn Fe Cr V Mo"

# 1. Fix local atom input files (starting_magnetization -> tot_magnetization)
echo "=== Fixing atom inputs (starting_magnetization -> tot_magnetization) ==="

cat > "$LOCAL_BASE/atoms/Mn/atom.in" << 'EOF'
&CONTROL
    calculation  = 'scf'
    pseudo_dir   = '/scratch/sunraj/reference_energies/pseudo/'
    outdir       = './tmp/'
    prefix       = 'Mn_atom'
    max_seconds  = 82800
/
&SYSTEM
    ibrav        = 1
    celldm(1)    = 37.8
    nat          = 1
    ntyp         = 1
    ecutwfc      = 80
    occupations  = 'fixed'
    nspin        = 2
    tot_magnetization = 5.0
/
&ELECTRONS
    conv_thr     = 1.0D-5
    mixing_beta  = 0.3
    diagonalization = 'david'
    startingpot  = 'atomic'
    startingwfc  = 'atomic'
/
ATOMIC_SPECIES
Mn 54.938 Mn.pbesol-spn-kjpaw_psl.0.3.1.UPF
ATOMIC_POSITIONS (angstrom)
Mn 0.0 0.0 0.0
K_POINTS (gamma)
EOF

cat > "$LOCAL_BASE/atoms/Fe/atom.in" << 'EOF'
&CONTROL
    calculation  = 'scf'
    pseudo_dir   = '/scratch/sunraj/reference_energies/pseudo/'
    outdir       = './tmp/'
    prefix       = 'Fe_atom'
    max_seconds  = 82800
/
&SYSTEM
    ibrav        = 1
    celldm(1)    = 37.8
    nat          = 1
    ntyp         = 1
    ecutwfc      = 80
    occupations  = 'fixed'
    nspin        = 2
    tot_magnetization = 4.0
/
&ELECTRONS
    conv_thr     = 1.0D-5
    mixing_beta  = 0.3
    diagonalization = 'david'
    startingpot  = 'atomic'
    startingwfc  = 'atomic'
/
ATOMIC_SPECIES
Fe 55.845 Fe.pbesol-spn-kjpaw_psl.1.0.0.UPF
ATOMIC_POSITIONS (angstrom)
Fe 0.0 0.0 0.0
K_POINTS (gamma)
EOF

cat > "$LOCAL_BASE/atoms/Cr/atom.in" << 'EOF'
&CONTROL
    calculation  = 'scf'
    pseudo_dir   = '/scratch/sunraj/reference_energies/pseudo/'
    outdir       = './tmp/'
    prefix       = 'Cr_atom'
    max_seconds  = 82800
/
&SYSTEM
    ibrav        = 1
    celldm(1)    = 37.8
    nat          = 1
    ntyp         = 1
    ecutwfc      = 80
    occupations  = 'fixed'
    nspin        = 2
    tot_magnetization = 6.0
/
&ELECTRONS
    conv_thr     = 1.0D-5
    mixing_beta  = 0.3
    diagonalization = 'david'
    startingpot  = 'atomic'
    startingwfc  = 'atomic'
/
ATOMIC_SPECIES
Cr 51.996 Cr.pbesol-spn-kjpaw_psl.1.0.0.UPF
ATOMIC_POSITIONS (angstrom)
Cr 0.0 0.0 0.0
K_POINTS (gamma)
EOF

cat > "$LOCAL_BASE/atoms/V/atom.in" << 'EOF'
&CONTROL
    calculation  = 'scf'
    pseudo_dir   = '/scratch/sunraj/reference_energies/pseudo/'
    outdir       = './tmp/'
    prefix       = 'V_atom'
    max_seconds  = 82800
/
&SYSTEM
    ibrav        = 1
    celldm(1)    = 37.8
    nat          = 1
    ntyp         = 1
    ecutwfc      = 80
    occupations  = 'fixed'
    nspin        = 2
    tot_magnetization = 3.0
/
&ELECTRONS
    conv_thr     = 1.0D-5
    mixing_beta  = 0.3
    diagonalization = 'david'
    startingpot  = 'atomic'
    startingwfc  = 'atomic'
/
ATOMIC_SPECIES
V 50.942 V.pbesol-spnl-kjpaw_psl.1.0.0.UPF
ATOMIC_POSITIONS (angstrom)
V 0.0 0.0 0.0
K_POINTS (gamma)
EOF

cat > "$LOCAL_BASE/atoms/Mo/atom.in" << 'EOF'
&CONTROL
    calculation  = 'scf'
    pseudo_dir   = '/scratch/sunraj/reference_energies/pseudo/'
    outdir       = './tmp/'
    prefix       = 'Mo_atom'
    max_seconds  = 82800
/
&SYSTEM
    ibrav        = 1
    celldm(1)    = 37.8
    nat          = 1
    ntyp         = 1
    ecutwfc      = 80
    occupations  = 'fixed'
    nspin        = 2
    tot_magnetization = 6.0
/
&ELECTRONS
    conv_thr     = 1.0D-5
    mixing_beta  = 0.3
    diagonalization = 'david'
    startingpot  = 'atomic'
    startingwfc  = 'atomic'
/
ATOMIC_SPECIES
Mo 95.95 Mo.pbesol-spn-kjpaw_psl.1.0.0.UPF
ATOMIC_POSITIONS (angstrom)
Mo 0.0 0.0 0.0
K_POINTS (gamma)
EOF

cat > "$LOCAL_BASE/atoms/N/atom.in" << 'EOF'
&CONTROL
    calculation  = 'scf'
    pseudo_dir   = '/scratch/sunraj/reference_energies/pseudo/'
    outdir       = './tmp/'
    prefix       = 'N_atom'
    max_seconds  = 82800
/
&SYSTEM
    ibrav        = 1
    celldm(1)    = 37.8
    nat          = 1
    ntyp         = 1
    ecutwfc      = 80
    occupations  = 'fixed'
    nspin        = 2
    tot_magnetization = 3.0
/
&ELECTRONS
    conv_thr     = 1.0D-5
    mixing_beta  = 0.3
    diagonalization = 'david'
    startingpot  = 'atomic'
    startingwfc  = 'atomic'
/
ATOMIC_SPECIES
N 14.007 N.pbesol-n-kjpaw_psl.1.0.0.UPF
ATOMIC_POSITIONS (angstrom)
N 0.0 0.0 0.0
K_POINTS (gamma)
EOF

cat > "$LOCAL_BASE/atoms/C/atom.in" << 'EOF'
&CONTROL
    calculation  = 'scf'
    pseudo_dir   = '/scratch/sunraj/reference_energies/pseudo/'
    outdir       = './tmp/'
    prefix       = 'C_atom'
    max_seconds  = 82800
/
&SYSTEM
    ibrav        = 1
    celldm(1)    = 37.8
    nat          = 1
    ntyp         = 1
    ecutwfc      = 80
    occupations  = 'fixed'
    nspin        = 2
    tot_magnetization = 2.0
/
&ELECTRONS
    conv_thr     = 1.0D-5
    mixing_beta  = 0.3
    diagonalization = 'david'
    startingpot  = 'atomic'
    startingwfc  = 'atomic'
/
ATOMIC_SPECIES
C 12.011 C.pbesol-n-kjpaw_psl.1.0.0.UPF
ATOMIC_POSITIONS (angstrom)
C 0.0 0.0 0.0
K_POINTS (gamma)
EOF

# 2. Fix bulk vcrelax.in files with proper pseudo_dir
echo "=== Fixing bulk vcrelax.in files ==="
for el in $BLKS; do
    f="$LOCAL_BASE/bulk/$el/vcrelax.in"
    sed -i '' "s|pseudo_dir.*=.*|pseudo_dir   = '/scratch/sunraj/reference_energies/pseudo/'|" "$f"
    grep pseudo_dir "$f"
done

# 3. Fix bulk run_bulk.sh scf.in templates 
echo "=== Fixing scf.in templates in run_bulk.sh ==="
for el in $BLKS; do
    f="$LOCAL_BASE/bulk/$el/run_bulk.sh"
    sed -i '' "s|pseudo_dir.*=.*|pseudo_dir   = '/scratch/sunraj/reference_energies/pseudo/'|" "$f"
done

# 4. Create Mo bulk files
echo "=== Creating Mo bulk files ==="
mkdir -p "$LOCAL_BASE/bulk/Mo"
cat > "$LOCAL_BASE/bulk/Mo/vcrelax.in" << 'EOF'
&CONTROL
    calculation  = 'vc-relax'
    pseudo_dir   = '/scratch/sunraj/reference_energies/pseudo/'
    outdir       = './tmp/'
    prefix       = 'Mo_bulk'
    max_seconds  = 82800
/
&SYSTEM
    ibrav        = 3
    celldm(1)    = 5.95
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
&IONS
    ion_dynamics = 'bfgs'
/
&CELL
    cell_dynamics = 'bfgs'
/
ATOMIC_SPECIES
Mo 95.95 Mo.pbesol-spn-kjpaw_psl.1.0.0.UPF
ATOMIC_POSITIONS (crystal)
Mo 0.0 0.0 0.0
Mo 0.5 0.5 0.5
K_POINTS (automatic)
10 10 10 0 0 0
EOF

cat > "$LOCAL_BASE/bulk/Mo/run_bulk.sh" << 'EOF'
#!/bin/bash
export PATH=/apps/software/q-e-qe-7.3.1/bin:$PATH
mkdir -p tmp

mpirun -np 4 pw.x < vcrelax.in > vcrelax.out

if grep -q "JOB DONE" vcrelax.out; then
    echo "vc-relax completed successfully" > bulk_status.dat
else
    echo "WARNING: JOB DONE not found in vcrelax.out" > bulk_status.dat
fi

RELAXED_A=$(awk '/Begin final coordinates/,0' vcrelax.out | grep "celldm(1)" | tail -1 | sed 's/.*celldm(1)=//' | sed 's/,.*//')
if [ -z "$RELAXED_A" ]; then
    RELAXED_A=$(grep "celldm(1)" vcrelax.out | tail -1 | sed 's/.*celldm(1)=//' | sed 's/,.*//')
fi
echo "Relaxed celldm(1) = $RELAXED_A" | tee -a bulk_status.dat

cat > scf.in << SCFEOF
&CONTROL
    calculation  = 'scf'
    pseudo_dir   = '/scratch/sunraj/reference_energies/pseudo/'
    outdir       = './tmp/'
    prefix       = 'Mo_bulk'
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
Mo 95.95 Mo.pbesol-spn-kjpaw_psl.1.0.0.UPF
ATOMIC_POSITIONS (crystal)
Mo 0.0 0.0 0.0
Mo 0.5 0.5 0.5
K_POINTS (automatic)
10 10 10 0 0 0
SCFEOF

mpirun -np 4 pw.x < scf.in > scf.out

TOTAL_E=$(awk '/!/ {print $5}' scf.out)
NAT=2
EPERATOM=$(echo "$TOTAL_E / $NAT" | bc -l)
echo "Mo_bulk_total_energy = $TOTAL_E Ry" > bulk_energy.dat
echo "Mo_bulk_energy_per_atom = $EPERATOM Ry" >> bulk_energy.dat
echo "Relaxed celldm(1) = $RELAXED_A" >> bulk_energy.dat
echo "Relaxed a (A) = $(echo "$RELAXED_A * 0.529177" | bc -l)" >> bulk_energy.dat
SCFEOF

cp "$LOCAL_BASE/bulk/Mo/submit_bulk.pbs" "$LOCAL_BASE/bulk/Mo/submit_bulk.pbs.bak" 2>/dev/null
cat > "$LOCAL_BASE/bulk/Mo/submit_bulk.pbs" << 'EOF'
#!/bin/bash
#PBS -N Mo_bulk_ref
#PBS -l nodes=1:ppn=4
#PBS -q workq
#PBS -o Mo_bulk.out
#PBS -e Mo_bulk.err

cd $PBS_O_WORKDIR

export PATH=/apps/software/q-e-qe-7.3.1/bin:$PATH

nprocs=`cat $PBS_NODEFILE | wc -l`

./run_bulk.sh
EOF

chmod +x "$LOCAL_BASE/bulk/Mo/run_bulk.sh" "$LOCAL_BASE/bulk/Mo/submit_bulk.pbs"

# 5. Fix run_bulk.sh for other bulk elements with proper pseudo_dir
# Already done above via sed

# 6. Package everything and upload
echo "=== Packaging files ==="
cd "$LOCAL_BASE"
tar czf /tmp/reference_energies_fixed.tar.gz \
    atoms/Mn/atom.in atoms/Fe/atom.in atoms/Cr/atom.in atoms/V/atom.in atoms/Mo/atom.in atoms/N/atom.in atoms/C/atom.in \
    atoms/Mn/run_atom.sh atoms/Fe/run_atom.sh atoms/Cr/run_atom.sh atoms/V/run_atom.sh atoms/Mo/run_atom.sh atoms/N/run_atom.sh atoms/C/run_atom.sh \
    atoms/Mn/submit_atom.pbs atoms/Fe/submit_atom.pbs atoms/Cr/submit_atom.pbs atoms/V/submit_atom.pbs atoms/Mo/submit_atom.pbs atoms/N/submit_atom.pbs atoms/C/submit_atom.pbs \
    bulk/Mn/vcrelax.in bulk/Fe/vcrelax.in bulk/Cr/vcrelax.in bulk/V/vcrelax.in bulk/Mo/vcrelax.in \
    bulk/Mn/run_bulk.sh bulk/Fe/run_bulk.sh bulk/Cr/run_bulk.sh bulk/V/run_bulk.sh bulk/Mo/run_bulk.sh \
    bulk/Mn/submit_bulk.pbs bulk/Fe/submit_bulk.pbs bulk/Cr/submit_bulk.pbs bulk/V/submit_bulk.pbs bulk/Mo/submit_bulk.pbs

echo "=== Uploading tarball ==="
sshpass -p "$PWD" scp $SSH_OPTS /tmp/reference_energies_fixed.tar.gz "$HOST:$SCRATCH/"

# 7. Extract and fix on cluster
echo "=== Extracting and cleaning on cluster ==="
sshpass -p "$PWD" ssh $SSH_OPTS "$HOST" "
cd $SCRATCH
tar xzf reference_energies_fixed.tar.gz
chmod +x atoms/*/run_atom.sh atoms/*/submit_atom.pbs
chmod +x bulk/*/run_bulk.sh bulk/*/submit_bulk.pbs
# Clean old outputs
for d in atoms/*/; do rm -f \$d/CRASH \$d/atom.out \$d/atom_energy.dat \$d/tmp/*; done
for d in bulk/*/; do rm -f \$d/CRASH \$d/vcrelax.out \$d/scf.out \$d/bulk_energy.dat \$d/bulk_status.dat \$d/scf.in \$d/input_tmp.in \$d/tmp/*; done
# Verify all files
echo '=== Checking pseudo_dir ==='
grep -r 'pseudo_dir' atoms/*/atom.in bulk/*/vcrelax.in
echo '=== Checking first lines ==='
head -1 atoms/Mn/atom.in
head -1 bulk/Mn/vcrelax.in
" 2>&1

# 8. Submit all jobs
echo "=== Submitting all jobs ==="
sshpass -p "$PWD" ssh $SSH_OPTS "$HOST" "
cd $SCRATCH
echo '=== Queue status before ==='
qstat
echo '=== Submitting atom jobs ==='
for d in atoms/Mn atoms/Fe atoms/Cr atoms/V atoms/Mo atoms/N atoms/C; do
    (cd \$d && qsub submit_atom.pbs)
    sleep 0.5
done
echo '=== Submitting bulk jobs ==='
for d in bulk/Mn bulk/Fe bulk/Cr bulk/V bulk/Mo; do
    (cd \$d && qsub submit_bulk.pbs)
    sleep 0.5
done
echo '=== Queue status after ==='
sleep 3
qstat
" 2>&1

echo "=== Done! ==="
