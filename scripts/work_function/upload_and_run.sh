#!/bin/bash
PASS='sun@2026'
HOST=sunraj@10.194.16.11

sshpass -p "$PASS" ssh "$HOST" "mkdir -p /scratch/sunraj/Mn_wf/15layer/{pseudo,tmp} && if [ ! -f /scratch/sunraj/Mn_wf/15layer/pseudo/Mn.pbesol-spn-kjpaw_psl.0.3.1.UPF ]; then cp /scratch/sunraj/Mn2N/pseudo/Mn.pbesol-spn-kjpaw_psl.0.3.1.UPF /scratch/sunraj/Mn_wf/15layer/pseudo/; fi" && \
sshpass -p "$PASS" scp mn_bulk_relax.in mn_slab_15.in pp.in avg.in run.sh "$HOST:/scratch/sunraj/Mn_wf/15layer/" && \
echo "Uploaded" && \
sshpass -p "$PASS" ssh -tt "$HOST" "tmux kill-session -t Mn_wf_15 2>/dev/null; tmux new-session -d -s Mn_wf_15 'ssh node1 \"cd /scratch/sunraj/Mn_wf/15layer && bash run.sh 32\"'" && \
echo "Session started: Mn_wf_15"
