#!/bin/bash
# Upload script template
# Usage: bash upload_template.sh

PWD="sun@2026"
HOST="sunraj@10.194.16.11"
SCRATCH="/scratch/sunraj/<COMPOUND>"
LOCAL="/path/to/local/<COMPOUND>"

echo "=== Creating remote directories ==="
sshpass -p "$PWD" ssh -o StrictHostKeyChecking=no "$HOST" \
  "mkdir -p $SCRATCH/workflow $SCRATCH/logs $SCRATCH/tmp"

echo "=== Copying pseudopotentials ==="
sshpass -p "$PWD" scp -o StrictHostKeyChecking=no \
  "$LOCAL/../pseudo/Fe.pbesol-spn-kjpaw_psl.1.0.0.UPF" \
  "$LOCAL/../pseudo/C.pbesol-n-kjpaw_psl.1.0.0.UPF" \
  "$HOST:$SCRATCH/"

echo "=== Copying POSCAR and scripts ==="
sshpass -p "$PWD" scp -o StrictHostKeyChecking=no \
  "$LOCAL/<COMPOUND>.poscar" \
  "$HOST:$SCRATCH/"

sshpass -p "$PWD" scp -o StrictHostKeyChecking=no \
  "$LOCAL/workflow/run_vcrelax.py" \
  "$LOCAL/workflow/run_scf.py" \
  "$LOCAL/workflow/run_elastic.py" \
  "$LOCAL/workflow/submit_vcrelax.pbs" \
  "$HOST:$SCRATCH/workflow/"

echo "=== Submitting vc-relax ==="
sshpass -p "$PWD" ssh -o StrictHostKeyChecking=no "$HOST" \
  "cd $SCRATCH && qsub workflow/submit_vcrelax.pbs"
