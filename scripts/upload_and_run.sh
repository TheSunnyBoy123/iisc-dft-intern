#!/bin/bash
PWD="sun@2026"
HOST="sunraj@10.194.16.11"
SCRATCH="/scratch/sunraj"
LOCAL="/Users/sunraj/Desktop/College/Summer Intern/scripts"

MATERIALS="MnN Mn4N Mn2N Mn3N2"

echo "=== Creating directories ==="
for mat in $MATERIALS; do
  sshpass -p "$PWD" ssh -o StrictHostKeyChecking=no "$HOST" \
    "mkdir -p $SCRATCH/$mat/pseudo $SCRATCH/$mat/tmp"
done

echo "=== Copying pseudopotentials ==="
for mat in $MATERIALS; do
  sshpass -p "$PWD" scp -o StrictHostKeyChecking=no \
    "$LOCAL/$mat/pseudo/Mn.pbesol-spn-kjpaw_psl.0.3.1.UPF" \
    "$LOCAL/$mat/pseudo/N.pbesol-n-kjpaw_psl.1.0.0.UPF" \
    "$HOST:$SCRATCH/$mat/pseudo/"
done

echo "=== Copying run scripts ==="
for mat in $MATERIALS; do
  sshpass -p "$PWD" scp -o StrictHostKeyChecking=no \
    "$LOCAL/$mat/run_ecut.sh" \
    "$LOCAL/$mat/run_kpoint.sh" \
    "$LOCAL/$mat/run_smearing.sh" \
    "$LOCAL/$mat/run_ev_spin.sh" \
    "$HOST:$SCRATCH/$mat/"
done

echo "=== Starting tmux sessions ==="
for mat in $MATERIALS; do
  sshpass -p "$PWD" ssh -o StrictHostKeyChecking=no "$HOST" \
    "cd $SCRATCH/$mat && tmux new-session -d -s ${mat}_run \
      'bash run_ecut.sh; bash run_kpoint.sh; bash run_smearing.sh; bash run_ev_spin.sh; echo DONE'"
  echo "  tmux session ${mat}_run started (${mat})"
done

echo ""
sleep 2
sshpass -p "$PWD" ssh -o StrictHostKeyChecking=no "$HOST" "tmux ls 2>/dev/null || echo No sessions"

echo ""
echo "Commands:"
echo "  tmux attach -t MnN_run"
echo "  Ctrl+B d  to detach"