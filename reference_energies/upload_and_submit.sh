#!/bin/bash
# Upload reference_energies to MMPD cluster and submit jobs
PWD="sun@2026"
HOST="sunraj@10.194.16.11"
SCRATCH="/scratch/sunraj/reference_energies"
LOCAL_BASE="/Users/sunraj/Desktop/College/Summer Intern/reference_energies"
SSH_OPTS="-o StrictHostKeyChecking=no"

ELEMENTS_ATOM="Mn Fe Cr V Mo N C"
ELEMENTS_BULK="Mn Fe Cr V Mo"

echo "=== Creating remote directories ==="
sshpass -p "$PWD" ssh $SSH_OPTS "$HOST" "mkdir -p $SCRATCH/pseudo $SCRATCH/logs"
for el in $ELEMENTS_ATOM; do
    sshpass -p "$PWD" ssh $SSH_OPTS "$HOST" "mkdir -p $SCRATCH/atoms/$el/tmp"
done
for el in $ELEMENTS_BULK; do
    sshpass -p "$PWD" ssh $SSH_OPTS "$HOST" "mkdir -p $SCRATCH/bulk/$el/tmp"
done

echo "=== Copying pseudopotentials ==="
sshpass -p "$PWD" scp $SSH_OPTS "$LOCAL_BASE/pseudo/"*.UPF "$HOST:$SCRATCH/pseudo/"

echo "=== Copying atom files ==="
for el in $ELEMENTS_ATOM; do
    sshpass -p "$PWD" scp $SSH_OPTS \
        "$LOCAL_BASE/atoms/$el/atom.in" \
        "$LOCAL_BASE/atoms/$el/run_atom.sh" \
        "$LOCAL_BASE/atoms/$el/submit_atom.pbs" \
        "$HOST:$SCRATCH/atoms/$el/"
done

echo "=== Copying bulk files ==="
for el in $ELEMENTS_BULK; do
    sshpass -p "$PWD" scp $SSH_OPTS \
        "$LOCAL_BASE/bulk/$el/vcrelax.in" \
        "$LOCAL_BASE/bulk/$el/run_bulk.sh" \
        "$LOCAL_BASE/bulk/$el/submit_bulk.pbs" \
        "$HOST:$SCRATCH/bulk/$el/"
done

echo "=== Updating pseudo_dir in input files ==="
# On the cluster, pseudo_dir should point to the shared pseudo directory
for el in $ELEMENTS_ATOM; do
    sshpass -p "$PWD" ssh $SSH_OPTS "$HOST" "cd $SCRATCH/atoms/$el && sed -i 's|pseudo_dir.*=.*|pseudo_dir = $SCRATCH/pseudo/|' atom.in"
done
for el in $ELEMENTS_BULK; do
    sshpass -p "$PWD" ssh $SSH_OPTS "$HOST" "cd $SCRATCH/bulk/$el && sed -i 's|pseudo_dir.*=.*|pseudo_dir = $SCRATCH/pseudo/|' vcrelax.in"
done

echo "=== Making scripts executable ==="
for el in $ELEMENTS_ATOM; do
    sshpass -p "$PWD" ssh $SSH_OPTS "$HOST" "chmod +x $SCRATCH/atoms/$el/run_atom.sh $SCRATCH/atoms/$el/submit_atom.pbs"
done
for el in $ELEMENTS_BULK; do
    sshpass -p "$PWD" ssh $SSH_OPTS "$HOST" "chmod +x $SCRATCH/bulk/$el/run_bulk.sh $SCRATCH/bulk/$el/submit_bulk.pbs"
done

echo "=== Checking queue on MMPD ==="
sshpass -p "$PWD" ssh $SSH_OPTS "$HOST" "qstat" 2>&1
echo ""
echo "=== Submitting atom jobs ==="
for el in $ELEMENTS_ATOM; do
    echo "Submitting $el atom..."
    JOB_ID=$(sshpass -p "$PWD" ssh $SSH_OPTS "$HOST" "cd $SCRATCH/atoms/$el && qsub submit_atom.pbs" 2>&1)
    echo "  $el atom: $JOB_ID"
done

echo "=== Submitting bulk jobs ==="
for el in $ELEMENTS_BULK; do
    echo "Submitting $el bulk..."
    JOB_ID=$(sshpass -p "$PWD" ssh $SSH_OPTS "$HOST" "cd $SCRATCH/bulk/$el && qsub submit_bulk.pbs" 2>&1)
    echo "  $el bulk: $JOB_ID"
done

echo ""
echo "=== All jobs submitted. Queue status: ==="
sleep 2
sshpass -p "$PWD" ssh $SSH_OPTS "$HOST" "qstat" 2>&1
echo ""
echo "To check status later:"
echo "  sshpass -p 'sun@2026' ssh sunraj@10.194.16.11 qstat"
