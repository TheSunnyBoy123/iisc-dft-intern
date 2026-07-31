# Handoff: DFT Convergence Workflow for Mn-N Materials

## Overview

This directory contains Quantum ESPRESSO convergence calculations for Mn-N materials: MnN, Mn2N, Mn3N2, Mn4N. Each material follows the same workflow: **ecut** (plane-wave cutoff) convergence → **kpoint** convergence → **smearing** function selection → **E-V** equation of state.

---

## Directory Structure (per material)

Each material directory (MnN, Mn2N, Mn3N2, Mn4N) contains:

```
Material/
├── Material.poscar           # Crystal structure (VASP POSCAR format) — SOURCE OF TRUTH for coordinates
├── pseudo/                    # Pseudopotentials (UPF files, shared across materials)
│   ├── Mn.pbesol-spn-kjpaw_psl.0.3.1.UPF
│   └── N.pbesol-n-kjpaw_psl.1.0.0.UPF
├── results/                   # Generated plots
│   ├── material-ecut-plot.png
│   ├── material-kpoint-plot.png
│   ├── material-smearing-plot.png
│   └── material-ev_plot.png
├── run_ecut.sh                # Script: ecut convergence (20-120 Ry)
├── run_kpoint.sh              # Script: kpoint convergence (4x4x4 to 16x16x16)
├── run_smearing.sh            # Script: smearing function comparison (fd/gauss/mp/mv x degauss)
├── run_ev_spin.sh             # Script: E-V curve (spin-polarized, lattice scaled 0.95-1.05)
├── plot_ecut.py               # Plot ecut convergence
├── plot_kpoint.py             # Plot kpoint convergence
├── plot_smearing.py           # Plot smearing comparison
└── plot_ev.py                 # Plot E-V with Birch-Murnaghan fit
```

---

## Script Generation

All `.sh` scripts should be written by referencing the code files in Mn4N/. The .poscar files contain the exact values. All scripts should first be written on the local then scp to the cluster and execute. Always ensure that the number of cores is just less than the number of atoms so for 12 atoms -> 8 cores.

---

## Cluster Setup

| Item | Detail |
|------|--------|
| Host | `sunraj@10.194.16.11` |
| Password | `sun@2026` |
| Scratch root | `/scratch/sunraj/` |
| QE binary | `/apps/software/q-e-qe-7.3.1/bin/pw.x` |
| MPI | `mpirun -np N` (N = number of cores, per material) |
| Session mgmt | Use `tmux` for long-running jobs |

### Cluster Directory Convention

- Local path: `/Users/sunraj/Desktop/College/Summer Intern/scripts/Material/`
- Cluster path: `/scratch/sunraj/Material/`
- Scripts set `MAT=/scratch/sunraj/Material/` for pseudo_dir, outdir, and working directory
- Must have `$MAT/pseudo/`, `$MAT/tmp/`, `$MAT/ecut/`, `$MAT/kpoint/`, `$MAT/smearing/`

---

## Workflow (in order)

### 1. Generate scripts

### 2. Upload to cluster

```bash
# Per material:
sshpass -p 'sun@2026' ssh sunraj@10.194.16.11 "mkdir -p /scratch/sunraj/Material/pseudo /scratch/sunraj/Material/tmp"
sshpass -p 'sun@2026' scp Material/pseudo/*.UPF sunraj@10.194.16.11:/scratch/sunraj/Material/pseudo/
sshpass -p 'sun@2026' scp Material/run_*.sh sunraj@10.194.16.11:/scratch/sunraj/Material/
```

Or use `upload_and_run.sh` (uploads all materials and starts tmux sessions).

### 3. Run ecut convergence (first)

```bash
sshpass -p 'sun@2026' ssh sunraj@10.194.16.11 \
  "cd /scratch/sunraj/Material && tmux new-session -d -s Material_ecut 'bash run_ecut.sh; echo ECUT_DONE'"
```

Monitor:
```bash
# Check data file:
cat /scratch/sunraj/Material/calc-ecut.dat

# Check tmux:
tmux capture-pane -t Material_ecut -p | tail -20

# List completed outputs:
ls /scratch/sunraj/Material/ecut.*.out | wc -l
```

Typical ecut values: 20, 30, 40, 50, 60, 70, 80, 100, 120 Ry.

### 4. Plot ecut

Retrieve `calc-ecut.dat` from cluster and create `plot_ecut.py` with the data hardcoded in a list of `(ecut, energy)` tuples. Save plot to `results/material-ecut-plot.png` on the local machine

### 5. Run kpoint convergence (use converged ecut)

After ecut is done, update `run_kpoint.sh` with the converged ecut value, re-upload, and run.

```bash
sshpass -p 'sun@2026' ssh sunraj@10.194.16.11 \
  "cd /scratch/sunraj/Material && tmux new-session -d -s Material_kpoint 'bash run_kpoint.sh; echo KPOINT_DONE'"
```

Typical kpoint values: 4, 6, 8, 10, 12, 14, 16 (monkhorst-pack grid).

### 6. Plot kpoint

Same pattern — retrieve data, create `plot_kpoint.py`, plot and bring on the local machine

### 7. Run smearing (use converged ecut + kpoint)

Update `run_smearing.sh` with converged ecut and kpoint values, re-upload, run.

Types: `fd` (Fermi-Dirac), `gauss` (Gaussian), `mp` (Methfessel-Paxton), `mv` (Marzari-Vanderbilt / cold smearing).
Degauss values: 0.005, 0.010, 0.015, 0.020, 0.025, 0.030 Ry.

### 8. Plot smearing

Create `plot_smearing.py` overlaying all 4 smearing types.

### 9. Run E-V curve (spin-polarized)

Uses converged ecut and kpoint. Scales lattice parameters by 0.94 to 1.06.

---

## Key Script Details

### run_ecut.sh
- **Awk line:** Must use `awk -v e="$ecut" '/!/ {printf"%d %s\n",e,$5}'` — always pass the loop variable with `-v`
- Bug: using `$ecut` without `-v` in awk defaults to `$0` (entire line), producing garbage
- Removes `calc-ecut.dat ecut.*` at start (clean slate)
- Default ecut values: 20 30 40 50 60 70 80 100 120

### run_kpoint.sh
- Correct awk: `awk -v k="$k" '/!/ {printf"%d %s\n",k,$5}'`
- Fixed ecutwfc = 60 (update after ecut convergence)
- k-grid: `$k $k $k 0 0 0`

### run_smearing.sh
- Correct awk: `awk -v sfx="$sf" -v se="$se" '/!/ {printf"%-6s %1.3f %s\n",sfx,se,$5}'`
- Nested loops: smearing types × degauss values

### run_ev_spin.sh
- Scales lattice: `a=$(echo "base_a * $scale" | bc -l)` etc.
- Volume calc: `V=$(echo "$a * $b * $c" | bc -l)`
- For cubic: `V=$($a * $a * $a)`

---

## Plot Scripts

All `plot_*.py` use **hardcoded data arrays** (not reading from files). Update the data list with actual results from the cluster.

### plot_ev.py
Uses `scipy.optimize.curve_fit` for Birch-Murnaghan 3rd-order EOS. Requires `scipy`.

---

## Material-Specific Notes

| Material | Space | Atoms (Mn:N) | Cores (np) | Cell params | Notes |
|----------|-------|-------------|------------|-------------|-------|
| MnN | Rocksalt | 8:8 (8 total in primitive) | 8 | cubic 4.137386 | |
| Mn2N | Orthorhombic | 8:4 (12 total) | 8 | 4.390708 × 4.872469 × 5.622921 | Most complex structure, slowest |
| Mn3N2 | Tetragonal | 6:4 (10 total) | 8 | 2.8626 × 2.8626 × 12.050708 | |
| Mn4N | Anti-perovskite (cubic) | 4:1 (5 total) | 4 | 3.985013 (cubic) | Fastest, reference material |

---

## Common Issues

1. **Approximated coordinates:** `generate_all.py` truncates coordinates. Always verify against `.poscar`.
2. **Spin-polarized:** All runs use `nspin=2` with `starting_magnetization(1)=0.7`. Non-spin runs give different energies.
3. **SCF convergence failures:** Some ecut/kpoint values may not converge (no `!` line in output). These values are skipped.
4. **`tmp/` collisions:** All calculations for a material share the `tmp/` outdir. Running ecut and kpoint simultaneously will corrupt wavefunction files. Run sequentially.
5. **`np` value:** Use `-np 4` for small cells (≤5 atoms), `-np 8` for larger cells.
6. **Ecut vs kpoint precedence:** Always run ecut **first** to determine converged ecutwfc, then use that for kpoint runs.

---

## Quick Commands

```bash
# Check all tmux sessions
sshpass -p 'sun@2026' ssh sunraj@10.194.16.11 "tmux ls"

# Attach to a session
sshpass -p 'sun@2026' ssh -t sunraj@10.194.16.11 "tmux attach -t Mn2N_ecut"

# Detach: Ctrl+B, then D

# Copy data file back
sshpass -p 'sun@2026' scp sunraj@10.194.16.11:/scratch/sunraj/Material/calc-ecut.dat Mn2N/

# Kill a tmux session
sshpass -p 'sun@2026' ssh sunraj@10.194.16.11 "tmux kill-session -t Mn2N_ecut"
```
