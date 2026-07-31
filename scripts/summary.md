# Summary: All Compounds

---

## Mn3C (Pbnm, 16 atoms, 4 FU)

### Issues Faced
1. **Magnetic collapse with FM starting guess**: SCF repeatedly collapsed to 0.35 μB. Fixed by pinning `tot_magnetization=8.4`.
2. **Slow first SCF**: ~22h for first 6 SCF iterations on 8 cores (qreg_1day_small).
3. **Restart needed**: Killed at 24h wall and resubmitted with `restart_mode='restart'`.
4. **IEEE floating-point crash (STOP 3)**: Numerical crash at BFGS step 16 during cleanup.
5. **Parallelization inefficiency**: 144 k-points with `nosym=.true.` on 8 cores. Added `-nk 4`.

### Elastic Constants (MMPD, 24 strain SCFs, conv_thr=1e-4)
- **C11 = 602 GPa, C22 = 490 GPa, C33 = 558 GPa**
- **C44 = 219 GPa, C55 = 139 GPa, C66 = 229 GPa**
- **C12 = 156 GPa, C13 = 204 GPa, C23 = 153 GPa**
- K_V = 297 GPa, G_V = 193 GPa, K/G = 1.54 (brittle)
- All Born stability criteria PASS

### Key Lessons
- `tot_magnetization` is essential to prevent FM collapse for Mn3C
- Restart from converged charge density works well (2-3 iters/step after first SCF)
- `-nk` helps with k-point parallelization (144 kpts)

---

## Mn6C (28 atoms, 4 FU)

### Issues Faced
1. **Crashed first run**: Error in diagonalization (cdiaghg) — recovered with restart.
2. **Catastrophically slow node**: Second run on rnarasimha (506525) did only 10 SCF iters in 24h — suspected slow/shared node.
3. **MMPD MPI version mismatch**: QE 7.3.1 compiled with OpenMPI 5.0.3, run with mpirun 5.0.6 → 6% CPU utilization (44 min compute out of 12h wall).
4. **PBS_O_WORKDIR issue on MMPD**: Set to `/home/sunraj` instead of the working directory — had to use absolute `cd` path.

### Current State
- Running on MMPD (4421, R ~12h), but very slow due to MPI overhead
- Gaussian smearing, from_scratch, -nk 4 -ndiag 2
- Good magnetic moments (-5.2/36.6 μB) but impractically slow

### Key Lessons
- MMPD is unusable for production QE due to MPI version mismatch
- `PBS_O_WORKDIR` behavior differs between clusters (rnarasimha = qsub dir, MMPD = home)
- Always test MPI performance before submitting long jobs

---

## Mn7C3 (40 atoms, 4 FU)

### Issues Faced
1. **CG SCF convergence failure**: 300 iterations at 4.5e-5 Ry, never below 1e-5 (506191).
2. **Davidson diagonalizer crash**: `cdiaghg: problems computing cholesky` — numerical instability with david.
3. **PMIX UNREACHABLE**: Cluster-level MPI error on ssdnode2/node17. Not fixable with MCA flags — only mitigation is resubmitting to a different node.
4. **Corrupted restart**: Restart from david crash charge density poisoned CG — magnetic collapse to 0.6 μB.
5. **Gaussian + tot_mag=8.0 still collapsed**: abs mag 84 μB → 8.7 μB. Constraint preserved total but individual moments collapsed (~0.3 μB/atom).

### Current State
- Running (507239, R ~13h), SCF iter 36, acc 1.5e-4 Ry
- Wrong magnetic state — need different approach
- Options: remove tot_mag, raise tot_mag to ~20-30, switch back to MP smearing

### Key Lessons
- 40-atom cell with 24 k-points is intrinsically hard to converge
- Restarting from a bad charge density can poison subsequent calculations
- `tot_magnetization` alone cannot prevent per-atom magnetic collapse
- PMIX errors are node-specific — resubmit to different nodes
- CG works but slowly for large magnetic cells
