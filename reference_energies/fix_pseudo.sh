#!/bin/bash
PSEUDO='/scratch/sunraj/reference_energies/pseudo/'
for f in $(find /scratch/sunraj/reference_energies -name '*.in' -type f); do
    sed -i "s|pseudo_dir = [^']*|pseudo_dir = $PSEUDO|" "$f"
done
echo "Fixed pseudo_dir in:"
grep -r "pseudo_dir" /scratch/sunraj/reference_energies --include="*.in"
