# Handoff: Ni Surface Relaxation & Convergence Workflow

This directory contains Quantum Espresso (QE) calculation inputs and structure files for Ni slab surfaces (`Ni(100)`, `Ni(110)`, and `Ni(111)`) with a 10 Å vacuum spacer to compute surface relaxation and energies.

---

## 1. Cluster Environment Reference

* **HPC Host:** `metshub@rnarasimha.serc.iisc.ac.in`
* **Password:** `metshub@80met`
* **Scheduler:** PBS / Torque
* **Queue:** `qreg_1day_small` (24-hour limit)
* **QE Binary:** `/apps/codes/q-e-7.2/bin/pw.x`
* **Remote Workspace Directory:** `/localscratch/metshub/JYOTI/SurfaceEnergy/Ni/`
* **Pseudopotential Path:** `/localscratch/metshub/JYOTI/PseudoPotentials/pseudos/Ni.pbe-spn-kjpaw_psl.1.0.0.UPF`
  * *Note: Do not use the path `/localscratch/metjyo/...` found in some scripts, as it throws permission-denied errors.*

---

## 2. Slab Calculation Directories & Specifications

| Slab Orientation | Atoms | K-points Grid | Remote Path on Cluster |
|---|---|---|---|
| **Ni(100)** | TBD | TBD | `/localscratch/metshub/JYOTI/SurfaceEnergy/Ni/100/vac_10A/` |
| **Ni(110)** | 18 | `11 9 1 0 0 0` | `/localscratch/metshub/JYOTI/SurfaceEnergy/Ni/110/vac_10A/` |
| **Ni(111)** | 10 | `11 11 1 0 0 0` | `/localscratch/metshub/JYOTI/SurfaceEnergy/Ni/111/vac_10A/` |

---

## 3. Current Execution Status

Both calculations have now officially terminated without converging.

### Ni(111) - Finished (Non-converged)
- **Restart Run 2 (Job 347394):** Resubmitted with `restart_mode = 'restart'`, `electron_maxstep = 2000`, and updated append redirection `>>`. Run completed at 07:35:36 on June 8, 2026, after hitting the **2000 SCF iteration limit** without converging (final estimated accuracy: **`318.93 Ry`**). 
- **Total geometry steps completed:** 1 (Ionic Step 0 converged in 288 iterations in the initial run; Ionic Step 1 has not converged and has failed to converge in both restart runs).

### Ni(110) - Finished (Non-converged)
- **Restart Run 2 (Job 347395):** Resubmitted with `restart_mode = 'restart'`, `electron_maxstep = 2000`, and updated append redirection `>>`.
- **Termination Details:** Terminated due to walltime exhaustion (24 hours exceeded) at 02:39 on June 9, 2026, on `node17`. It completed **~1838 iterations** of its SCF loop but did not converge (final estimated accuracy was **`90.17 Ry`**).
- **Total geometry steps completed:** 1 (Ionic Step 0 converged in 938 iterations in the initial run; Ionic Step 1 has not converged and has failed to converge in both restart runs).

### Ni(100) - Pending
- Input files are prepared locally (`relax_100.in`), but the calculation has not yet been set up or run on the cluster.

---

## 4. Description of the Convergence Plot (`scf_accuracy.png`)

The convergence plot (`scf_accuracy.png`) plots the **estimated SCF accuracy (Ry)** on a logarithmic y-scale against the **SCF iteration number** for both surfaces.

* **Target Threshold:** The horizontal red dashed line shows the target convergence threshold of **`1e-4 Ry`** ($10^{-4}$ Ry). Both jobs must get below this line to complete an SCF step.
* **Wild Oscillations (Charge Sloshing):** Both curves show severe charge and spin density oscillations. Instead of trending downward, the accuracy oscillates wildly in the range of `1 Ry` to `300 Ry`.
* **Ni(111) Curve:** Shows the continuation of BFGS Step 1. It starts around `100 Ry` and oscillates intensely. The curve ends abruptly at iteration **2000** (final value `318.93 Ry`) due to reaching the `electron_maxstep` limit.
* **Ni(110) Curve:** Also in BFGS Step 1. It shows similar oscillatory behavior, fluctuating between `3 Ry` and `100 Ry`. The curve ends at ~1838 iterations due to the 24-hour walltime limit (final value `90.17 Ry`).
* **Physics Behind the Trend:** For metallic magnetic slab geometries (like Ni), the long-wavelength density fluctuations cannot be easily screened by traditional mixing. This causes "sloshing" where charge density sloshes back and forth between slab layers, preventing convergence.

---

## 5. Key Problems & Bottlenecks

1. **Charge and Spin Sloshing (SCF Non-Convergence):**
   Metallic magnetic slab calculations (Ni) suffer from severe charge and spin density oscillations in the SCF cycle. Even with `mixing_beta = 0.1` and `mixing_mode = 'local-TF'`, the SCF loop fails to converge and hits the 2000 iteration limit.
2. **Log Redirection Overwrite:**
   Redirection in `job.sh` has been updated to `>>` to append outputs during restart, preventing checkpoint log deletion.
3. **Local DNS/VPN Connection Drops:**
   Connection to the cluster (`rnarasimha`) occasionally fails with `Could not resolve hostname`. This happens when the local system drops the institute's VPN routes.

---

## 6. Immediate Action Items for the Next Agent

1. **Re-run / Resubmit Slabs with optimized mixing:**
   Since expanding the limit to 2000 steps still failed to achieve convergence, the mixing parameters must be modified.
   - For Ni(111): Try modifying `mixing_beta` or using a different mixing mode, then resubmit from scratch.
   - For Ni(110): Update input files with new parameters and resubmit from scratch.
2. **Setup Ni(100):**
   Copy `relax_100.in` to the cluster, create a corresponding script, and submit it.

---

## 7. Developed Helper Scripts on Local

Automated monitoring scripts are located in the local configuration/artifacts directory (`/Users/sunraj/.gemini/antigravity-cli/brain/de664263-d5a7-43d9-82a8-ea38f3dd785f/scratch/`):
- `plot_new.py`: Connects via SSH to fetch active `qe_relax.out` files and generates the local convergence plot `scf_accuracy.png`.
- `parse_qstat.py`: Inspects current PBS queue occupancy and calculates our position/waiting time.
