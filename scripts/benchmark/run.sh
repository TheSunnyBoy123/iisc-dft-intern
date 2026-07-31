export PATH=/apps/software/q-e-qe-7.3.1/bin:$PATH

INPUT="mn4n.in"

mkdir -p benchmark_logs

configs=(
    "1  1 1"   # single-core baseline for honest speedup
 
    # --- MPI/OMP sweep at 16 total cores, NK=1 ---
    # (16x1 already in original, so skipped here)
    "8  2 1"   
    "4  4 1"   # 16 cores, balanced hybrid
    "2  8 1"   # 16 cores, OMP-heavy
    "4  4 2"
    "2  8 2"
    "16 1 8"  
)

echo "MPI OMP NK WALLTIME(s)" > benchmark_summary.dat

for cfg in "${configs[@]}"
do
    read MPI OMP NK <<< $cfg

    export OMP_NUM_THREADS=$OMP
    export OMP_PROC_BIND=spread
    export OMP_PLACES=cores

    OUTFILE="benchmark_logs/out_np${MPI}_omp${OMP}_nk${NK}.out"

    echo "========================================="
    echo "Running MPI=$MPI OMP=$OMP NK=$NK"
    echo "========================================="

    START=$(date +%s)

    mpirun -np $MPI pw.x -nk $NK -in $INPUT > $OUTFILE

    END=$(date +%s)

    WALL=$((END-START))

    echo "$MPI $OMP $NK $WALL" >> benchmark_summary.dat

done

echo "Benchmarking complete."