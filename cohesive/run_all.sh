#!/bin/bash
# Run all cohesive energy calculations (isolated atom + bulk)
# Usage: ./run_all.sh [local|submit]
#   local  - run serially on this node
#   submit - create PBS scripts for cluster submission

MODE="${1:-local}"
BASE="$(cd "$(dirname "$0")" && pwd)"
ELEMENTS="Fe Cr Mn V Mo N C"

run_local() {
    for el in $ELEMENTS; do
        echo "=== $el isolated atom ==="
        (cd "$BASE/$el" && ./run_atom.sh 2>&1)
        echo "=== $el bulk ==="
        (cd "$BASE/$el" && ./run_bulk.sh 2>&1)
    done
}

submit_pbs() {
    for el in $ELEMENTS; do
        for calc in atom bulk; do
            cat > "$BASE/$el/submit_${el}_${calc}.pbs" << PBS
#!/bin/bash
#PBS -N ${el}_${calc}
#PBS -l nodes=1:ppn=4
#PBS -q workq
#PBS -o ${el}_${calc}.out
#PBS -e ${el}_${calc}.err

cd \$PBS_O_WORKDIR

export PATH=/apps/software/q-e-qe-7.3.1/bin:\$PATH

nprocs=\`cat \$PBS_NODEFILE | wc -l\`

./run_${calc}.sh
PBS
            chmod +x "$BASE/$el/submit_${el}_${calc}.pbs"
            echo "Created: $BASE/$el/submit_${el}_${calc}.pbs"
        done
    done
    echo ""
    echo "To submit all jobs:"
    echo "  for el in $ELEMENTS; do qsub \$el/submit_\${el}_atom.pbs; done"
    echo "  for el in $ELEMENTS; do qsub \$el/submit_\${el}_bulk.pbs; done"
}

collect_results() {
    echo "=========================================="
    echo " Cohesive Energy Results"
    echo "=========================================="
    echo ""
    for el in $ELEMENTS; do
        atom_file="$BASE/$el/${el}_atom_energy.dat"
        bulk_file="$BASE/$el/${el}_bulk_energy.dat"
        echo "--- $el ---"
        if [ -f "$atom_file" ]; then
            cat "$atom_file"
        else
            echo "  Atom: NOT FOUND"
        fi
        if [ -f "$bulk_file" ]; then
            grep "per_atom" "$bulk_file" 2>/dev/null || cat "$bulk_file"
        else
            echo "  Bulk: NOT FOUND"
        fi
        echo ""
    done | tee "$BASE/cohesive_energies.dat"
}

case "$MODE" in
    local)
        run_local
        collect_results
        ;;
    submit)
        submit_pbs
        ;;
    collect)
        collect_results
        ;;
    *)
        echo "Usage: $0 [local|submit|collect]"
        exit 1
        ;;
esac
