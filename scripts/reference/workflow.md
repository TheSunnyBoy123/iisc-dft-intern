# QE Elastic Workflow Reference

## Overview

Full workflow: POSCAR → vc-relax → SCF → 24 strained SCFs → elastic fit

## Cluster Setup

### MMPD (`10.194.16.11`)
```
user: sunraj
pass: sun@2026
scratch: /scratch/sunraj/<COMPOUND>/
queue: workq
mpi: /apps/openmpi/5.0.5/bin/mpirun
qe:  /apps/software/q-e-qe-7.3.1/bin/pw.x
```

### RNarasimha (`rnarasimha.serc.iisc.ac.in`)
```
user: metshub
pass: metshub@80met
scratch: /localscratch/metshub/JYOTI/sunraj/
queues: qreg_1day_small, qssd_1day_small
```

## Fixed Parameters (agent.md)
```
ecutwfc  = 80
occupations = 'smearing'
smearing = 'mp'
degauss  = 0.02
```

## Recommended k-points

| Cell size | Suggested mesh |
|-----------|---------------|
| ≤ 8 atoms | 6×6×6 or 8×8×8 |
| 8–16 atoms | 4×4×4 or 6×6×6 |
| 16–40 atoms | 4×4×4 or 4×4×2 |
| > 40 atoms | 2×2×2 or 3×3×3 |

Run k-point convergence if uncertain: `ΔE < 1 mRy/atom`.

## MPI Flags

Always use:
```
-np <N> -nk 2 -ndiag 1
```

- `-nk 2`: 2 k-point pools (band parallelization)
- `-ndiag 1`: serial diagonalization per pool (fast for small systems)
- `--oversubscribe`: allow overcommitting CPUs on shared nodes

## Core Count

| Cell atoms | Cores |
|------------|-------|
| ≤ 16 | 4–8 |
| 16–40 | 8–16 |
| > 40 | 16–32 |

## conv_thr

Use `1.0D-4` for fast elastic workflows (stress-strain fitting is robust to
loose convergence). Use `1.0D-8` for production single-point energies.

## Strain Amplitudes

```
±0.5%, ±1.0%  (4 amplitudes × 6 strain types = 24 SCFs)
```

Strain types: xx, yy, zz, xy, xz, yz

## Step-by-step

1. **Upload** POSCAR + pseudopotentials to cluster scratch dir
2. **Submit vc-relax** → extracts relaxed cell + positions
3. **Submit SCF** → reference energy E₀
4. **Submit elastic** → generates 24 strained inputs, runs SCFs, fits constants

## Output Files

```
relaxed_params.dat        — relaxed cell vectors + atomic positions
scf_energy.dat            — E₀ (Ry)
strain_data.dat           — raw strain/stress/energy data
elastic_constants.json    — fitted results (JSON)
elastic_constants.dat     — fitted results (plain text)
elastic_workflow.log      — run log
```

## Upload & Submit

```bash
sshpass -p "sun@2026" scp <files> sunraj@10.194.16.11:/scratch/sunraj/<COMPOUND>/
sshpass -p "sun@2026" ssh sunraj@10.194.16.11 \
  "cd /scratch/sunraj/<COMPOUND> && qsub workflow/submit_vcrelax.pbs"
```

Check queue:
```bash
sshpass -p "sun@2026" ssh sunraj@10.194.16.11 "qstat -an"
```
