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
