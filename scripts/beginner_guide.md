# DFT & Elastic Constants Calculation Guide
## A Comprehensive Workflow for Quantum ESPRESSO

This guide outlines the step-by-step physical principles, mathematical formulations, execution procedures, and cluster-specific configurations required to calculate the elastic constants ($C_{ij}$) and polycrystalline moduli of crystal systems using Quantum ESPRESSO (`pw.x`).

---

## 1. Workflow Overview

Calculating elastic constants involves a sequence of high-precision Density Functional Theory (DFT) calculations:

```mermaid
graph TD
    A[Initial POSCAR/Structure] --> B[Variable-Cell Relaxation vc-relax]
    B --> C[Extract Equilibrium Cell & Coordinates]
    C --> D[Generate Strained Configurations]
    D --> E[Run SCF Stress Calculations nosym=true]
    E --> F[Parse Stress Tensor vs. Strain Delta]
    F --> G[Fit C_ij Coefficients & Check Born Stability]
    G --> H[Calculate Polycrystalline Moduli B, G, E, nu]
```

---

## 2. Phase 1: Variable-Cell Relaxation (`vc-relax`)

The structure must be in its absolute equilibrium state at zero pressure before applying strains.

### Input Setup (`vcrelax.in`)
* **Calculation Type:** `calculation = 'vc-relax'`
* **Symmetry:** Keep symmetry enabled to reduce the k-point grid size during relaxation.
* **Pseudopotentials:** Use high-quality PAW or USPP pseudopotentials. PBEsol is recommended for solid-state lattice constants and elastic properties.
* **Cutoffs:** A kinetic energy cutoff (`ecutwfc`) of **80 Ry** is standard for transition-metal carbides.
* **Smearing:** Use Methfessel-Paxton (`mp`) or Marzari-Vanderbilt (`mv`) smearing with a width (`degauss`) of **0.02 Ry** for metallic systems.
* **Convergence Thresholds:**
  * SCF: `conv_thr = 1.0D-5` to `1.0D-6` Ry.
  * Ionic Force: `forc_conv_thr = 1.0D-4` Ry/bohr.
  * Cell Pressure: `press_conv_thr = 0.5` kbar.

> [!WARNING]
> **Directory Collisions:** Quantum ESPRESSO defaults to writing temporary grid and wave-function files to `./tmp/`. If two processes run in the same directory or share the same relative `outdir`, they will corrupt each other's data. **Always run each compound inside its own unique subdirectory with isolated outdir paths.**

### Critical Cluster Executions
* **Stack Size Limits (SERC/MMPD):** Large unit cells with high core counts require significant memory stack allocations during parallel matrix diagonalization. Without setting stack limits, jobs will crash with a **Segmentation Fault (Signal 11)** during SCF cycles. Always set this before execution:
  ```bash
  ulimit -s unlimited
  ```
* **SERC (`rnarasimha`) PBS Template:**
  ```bash
  #!/bin/bash
  #PBS -N relax_Cr23C6
  #PBS -l select=1:ncpus=48:mpiprocs=48
  #PBS -l walltime=12:00:00
  #PBS -q qssd_1day_small
  #PBS -j oe
  #PBS -o vcrelax.log

  module load codes/QuantEspre-7.2
  export OMP_NUM_THREADS=1
  ulimit -s unlimited

  cd /localscratch/metshub/JYOTI/sunraj/Cr_carbides/Cr23C6
  mpirun -np 48 pw.x -nk 4 -in vcrelax.in > vcrelax.out 2>&1
  ```
* **MMPD Local TMUX Execution:**
  ```bash
  tmux new-session -d -s Cr3C2_relax
  tmux send-keys -t Cr3C2_relax "cd /scratch/sunraj/Cr/Cr3C2" Enter
  tmux send-keys -t Cr3C2_relax "mpirun -np 16 /apps/software/q-e-qe-7.3.1/bin/pw.x -nk 2 < vcrelax.in > vcrelax.out 2>&1" Enter
  ```

---

## 3. Phase 2: Extracting Relaxed Geometry

Once the log file contains `=------------------------------------------------------------------------------=` followed by `JOB DONE.`, extract the final parameters:

1. **Cell Vectors:** Find the final `CELL_PARAMETERS (angstrom)` block at the end of the log file.
2. **Coordinates:** Find the final `ATOMIC_POSITIONS (crystal)` block.

---

## 4. Phase 3: Applying Strains

To calculate the elastic constants, apply small strains ($\delta$) to the equilibrium cell vectors. Standard strains used are:
$$\delta \in \{-0.010, -0.005, 0.005, 0.010\}$$

### Deformation Matrices by Crystal System

Let the equilibrium cell matrix be $\mathbf{A}_0$ (where rows represent lattice vectors $\vec{a}_1, \vec{a}_2, \vec{a}_3$). The deformed cell matrix is $\mathbf{A} = \mathbf{A}_0 (\mathbf{I} + \boldsymbol{\epsilon})$, where $\boldsymbol{\epsilon}$ is the strain tensor.

#### A. Cubic System
Only two strain modes are needed:
1. **Uniaxial Strain `xx`** (fits $C_{11}, C_{12}$):
   $$\boldsymbol{\epsilon} = \begin{pmatrix} \delta & 0 & 0 \\ 0 & 0 & 0 \\ 0 & 0 & 0 \end{pmatrix} \implies \vec{a}_1' = \vec{a}_1(1+\delta), \quad \vec{a}_2' = \vec{a}_2, \quad \vec{a}_3' = \vec{a}_3$$
2. **Shear Strain `xy`** (fits $C_{44}$):
   $$\boldsymbol{\epsilon} = \begin{pmatrix} 0 & \delta/2 & 0 \\ \delta/2 & 0 & 0 \\ 0 & 0 & 0 \end{pmatrix} \implies \vec{a}_1' = \vec{a}_1, \quad \vec{a}_2' = \vec{a}_2 + \delta \vec{a}_1, \quad \vec{a}_3' = \vec{a}_3$$

#### B. Hexagonal System
Three strain modes are needed:
1. **Uniaxial Strain `xx`** (fits $C_{11}, C_{12}, C_{13}$):
   $$\vec{a}_1' = \vec{a}_1(1+\delta), \quad \vec{a}_2' = \vec{a}_2(1+\delta), \quad \vec{a}_3' = \vec{a}_3$$
2. **Uniaxial Strain `zz`** (fits $C_{33}, C_{13}$):
   $$\vec{a}_1' = \vec{a}_1, \quad \vec{a}_2' = \vec{a}_2, \quad \vec{a}_3' = \vec{a}_3(1+\delta)$$
3. **Shear Strain `xz`** (fits $C_{44}$):
   $$\vec{a}_1' = \vec{a}_1, \quad \vec{a}_2' = \vec{a}_2, \quad \vec{a}_3' = \vec{a}_3 + \delta \vec{a}_1$$

#### C. Orthorhombic System
Six strain modes are needed to extract all 9 independent constants:
1. **Strain `xx`**: $\vec{a}_1' = \vec{a}_1(1+\delta)$
2. **Strain `yy`**: $\vec{a}_2' = \vec{a}_2(1+\delta)$
3. **Strain `zz`**: $\vec{a}_3' = \vec{a}_3(1+\delta)$
4. **Strain `yz`**: $\vec{a}_3' = \vec{a}_3 + \delta \vec{a}_2$
5. **Strain `xz`**: $\vec{a}_3' = \vec{a}_3 + \delta \vec{a}_1$
6. **Strain `xy`**: $\vec{a}_2' = \vec{a}_2 + \delta \vec{a}_1$

> [!IMPORTANT]
> **No Symmetry (`nosym = .true.`):** Symmetry must be disabled in the system namelist of all strained SCF calculations. If symmetry is enabled, the code will find different space groups and different k-point grids for different strains, creating numerical discontinuities and noise that ruin the fits.

---

## 5. Phase 4: Running Strained SCF Calculations

For each strain mode and delta value, run a Self-Consistent Field (SCF) calculation.

1. **Enable Stress Tensor Calculation:** Set `tstress = .true.` in the `&CONTROL` namelist.
2. **Parallelization & Core Pools (`-nk` flag):** Splitting k-points into pools using the `-nk` flag decreases communication overhead.
   * On MMPD (16-core processes): use `-nk 2`.
   * On SERC (48-core processes): use `-nk 4`.
3. **I/O Management:** Since we run many configuration files, clean up each temporary run directory immediately after the job finishes to avoid filling up the cluster scratch disk:
   ```bash
   rm -rf ./tmp/tmp_[tag]/
   ```

---

## 6. Phase 5: Parsing and Fitting Elastic Constants ($C_{ij}$)

### Parsing the Stress Tensor
From the output files, locate the total stress tensor:
```
          total stress  (Ry/bohr**3)                  (kbar)     P=   ...
  -0.12345678   0.00000000   0.00000000       -18.150000    0.000000    0.000000
   0.00000000  -0.05678901   0.00000000         0.000000   -8.350000    0.000000
   0.00000000   0.00000000  -0.09876543         0.000000    0.000000  -14.530000
```
1. Extract the stress in **kbar** (the second set of three columns).
2. Convert kbar to **GPa** by dividing by **10** ($1\text{ GPa} = 10\text{ kbar}$).

### Fitting Equations
According to generalized Hooke's Law:
$$\sigma_{i} = - \sum_{j} C_{ij} \epsilon_{j}$$
Note the negative sign. The slope of stress versus strain yields the negative elastic constant. Plot $\sigma_{i}$ vs. $\delta$ and fit a linear polynomial:
$$C_{ij} = -\frac{d\sigma_i}{d\delta}$$

#### Orthorhombic Fit Mapping
* **Strain `xx` ($\epsilon_1 = \delta$):**
  * $C_{11} = -d\sigma_{xx}/d\delta$
  * $C_{12} = -d\sigma_{yy}/d\delta$
  * $C_{13} = -d\sigma_{zz}/d\delta$
* **Strain `yy` ($\epsilon_2 = \delta$):**
  * $C_{12} = -d\sigma_{xx}/d\delta$
  * $C_{22} = -d\sigma_{yy}/d\delta$
  * $C_{23} = -d\sigma_{zz}/d\delta$
* **Strain `zz` ($\epsilon_3 = \delta$):**
  * $C_{13} = -d\sigma_{xx}/d\delta$
  * $C_{23} = -d\sigma_{yy}/d\delta$
  * $C_{33} = -d\sigma_{zz}/d\delta$
* **Strain `yz` ($\epsilon_4 = \delta$):**
  * $C_{44} = -d\sigma_{yz}/d\delta$
* **Strain `xz` ($\epsilon_5 = \delta$):**
  * $C_{55} = -d\sigma_{xz}/d\delta$
* **Strain `xy` ($\epsilon_6 = \delta$):**
  * $C_{66} = -d\sigma_{xy}/d\delta$

*(For symmetric components like $C_{12}$, average the values obtained from the different strain runs, e.g., $C_{12} = (C_{12,\text{from }xx} + C_{12,\text{from }yy})/2$).*

---

## 7. Phase 6: Born Stability & Polycrystalline Moduli

### Born Stability Criteria
A crystal is mechanically stable if and only if its elastic energy density is positive definite.

* **Cubic:**
  $$C_{11} > |C_{12}|, \quad C_{44} > 0, \quad C_{11} + 2C_{12} > 0$$
* **Hexagonal:**
  $$C_{11} > |C_{12}|, \quad C_{44} > 0, \quad (C_{11} + C_{12})C_{33} > 2C_{13}^2$$
* **Orthorhombic:**
  $$C_{11} > 0, \ C_{22} > 0, \ C_{33} > 0, \ C_{44} > 0, \ C_{55} > 0, \ C_{66} > 0$$
  $$C_{11}+C_{22}-2C_{12} > 0, \quad C_{11}+C_{33}-2C_{13} > 0, \quad C_{22}+C_{33}-2C_{23} > 0$$
  $$C_{11}+C_{22}+C_{33}+2(C_{12}+C_{13}+C_{23}) > 0$$

### Polycrystalline Moduli (Voigt-Reuss-Hill)
The bulk modulus ($B$) and shear modulus ($G$) of a polycrystalline aggregate are bounded by the Voigt (upper bound, uniform strain) and Reuss (lower bound, uniform stress) limits.

#### Voigt Bounds (Orthorhombic)
$$B_V = \frac{C_{11} + C_{22} + C_{33} + 2(C_{12} + C_{13} + C_{23})}{9}$$
$$G_V = \frac{C_{11} + C_{22} + C_{33} - C_{12} - C_{13} - C_{23} + 3(C_{44} + C_{55} + C_{66})}{15}$$

#### Reuss Bounds (Orthorhombic)
Construct the compliance matrix $\mathbf{S} = \mathbf{C}^{-1}$:
$$B_R = \frac{1}{S_{11} + S_{22} + S_{33} + 2(S_{12} + S_{13} + S_{23})}$$
$$G_R = \frac{15}{4(S_{11} + S_{22} + S_{33}) - 4(S_{12} + S_{13} + S_{23}) + 3(S_{44} + S_{55} + S_{66})}$$

#### Hill Averages
$$B_H = \frac{B_V + B_R}{2}, \quad G_H = \frac{G_V + G_R}{2}$$

#### Young's Modulus ($E$) & Poisson's Ratio ($\nu$)
$$E_H = \frac{9 B_H G_H}{3 B_H + G_H}, \quad \nu_H = \frac{3 B_H - 2 G_H}{2(3 B_H + G_H)}$$

---

## 8. Template Script: `run_elastic.sh`

Refer to the verified script `Cr/Cr3C/run_elastic.sh` for `Cr3C` which automates input generation, runs 6 parallel background processes to maximize multi-core cluster utilization, and does the linear regression fit of elastic constants.
