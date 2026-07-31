# Work Function Calculation for γ-Mn (001) Surface


For the (001) slab, the surface lattice vectors are:

```
a_surf = a/√2 = 2.7295 Å
```

---

## 2. Slab Geometry


### Cell Dimensions

```fortran
CELL_PARAMETERS (angstrom)
2.7295  0.0000  0.0000
0.0000  2.7295  0.0000
0.0000  0.0000  11.5800
```

  - Interlayer spacing = a_bulk/2 = 1.93 Å
  - Slab thickness: 2 interlayer spacings = 3.86 Å
  - Vacuum thickness: 3 interlayer spacings = 5.79 Å

### Atomic Positions (fractional)

```fortran
ATOMIC_POSITIONS (crystal)
Mn 0.00000000  0.00000000  0.33333333
Mn 0.50000000  0.50000000  0.50000000
Mn 0.00000000  0.00000000  0.66666667
```

The slab is centered in the cell:
- Layer 1 (bottom): z = c/3 = 3.86 Å, atom at surface cell corner
- Layer 2 (middle): z = c/2 = 5.79 Å, atom at surface cell center
- Layer 3 (top): z = 2c/3 = 7.72 Å, atom at surface cell corner


---

## 4. Quantum Espresso pw.x Calculation

### Input File: `mn_slab.in`

```fortran
&CONTROL
    calculation  = 'scf'
    pseudo_dir   = '/scratch/sunraj/Mn_wf/pseudo/'
    outdir       = '/scratch/sunraj/Mn_wf/tmp/'
    prefix       = 'mn_slab'
    verbosity    = 'high'
    tprnfor      = .true.
    tstress      = .true.
    disk_io      = 'low'
    wf_collect   = .false.
/

&SYSTEM
    ibrav        = 0
    nat          = 3
    ntyp         = 1
    ecutwfc      = 70
    ecutrho      = 560
    occupations  = 'smearing'
    smearing     = 'mv'
    degauss      = 0.02
    nosym        = .true.
    noinv        = .true.
/

&ELECTRONS
    conv_thr     = 1.0D-6
    mixing_beta  = 0.3
    electron_maxstep = 200
    diagonalization = 'david'
    startingpot  = 'atomic'
    startingwfc  = 'atomic+random'
/

ATOMIC_SPECIES
Mn 54.938 Mn.pbesol-spn-kjpaw_psl.0.3.1.UPF

ATOMIC_POSITIONS (crystal)
Mn 0.00000000  0.00000000  0.33333333
Mn 0.50000000  0.50000000  0.50000000
Mn 0.00000000  0.00000000  0.66666667

K_POINTS (automatic)
15 15 3 0 0 0

CELL_PARAMETERS (angstrom)
2.7295  0.0000  0.0000
0.0000  2.7295  0.0000
0.0000  0.0000  11.5800
```

### Running pw.x

```bash
mpirun -np 32 /apps/software/q-e-qe-7.3.1/bin/pw.x -input mn_slab.in > mn_slab.out
```


## 5. pp.x: Extracting the Electrostatic Potential
### Input File: `ppinput.in`

```fortran
&INPUTPP
    prefix     = 'mn_slab'
    outdir     = '/scratch/sunraj/Mn_wf/tmp/'
    filplot    = 'reduced.pot'
    plot_num   = 11
/

&PLOT
    iflag        = 3
    output_format = 3
    filepp       = 'reduced.pp'
/
```


### Running pp.x

```bash
cd /scratch/sunraj/Mn_wf
/apps/software/q-e-qe-7.3.1/bin/pp.x -input ppinput.in > ppoutput.out
```

This generates `reduced.pot` containing the potential on a 3D grid.

---

## 6. average.x: Planar Averaging

Average the potential over planes parallel to the surface to get the 1D potential profile along the surface normal.

### Input File: `average.in`

```
1
reduced.pot
1
600
3
3.647
```

| Line | Value | Meaning |
|---|---|---|
| 1 | 1 | Number of files to process |
| 2 | reduced.pot | Input file with 3D potential |
| 3 | 1 | Weight for this file |
| 4 | 600 | Number of slices along c |
| 5 | 3 | Direction: average over a-b plane (parallel to surface) |
| 6 | 3.647 | Averaging window in atomic units (interlayer spacing) |

The 6th line (3.647 au) is the distance between atomic layers in atomic units:
```
a_bulk/2 = 3.86/2 = 1.93 Å = 3.647 au  (1 Å = 1.8897 au)
```

The number of slices (600) comes from: 6 layer-spacings × 100 slices/spacing.

### Running average.x

```bash
cd /scratch/sunraj/Mn_wf
/apps/software/q-e-qe-7.3.1/bin/average.x -input average.in > average.out
```

This produces `avg.dat` with columns:
1. Distance along c (au)
2. Potential averaged over the slice at that point (Ry)
3. Potential further averaged over a sliding window of width 3.647 au (Ry)

---

## 7. Extracting the Vacuum Potential

The vacuum potential is the value of column 3 at the center of the vacuum (farthest from the slab). In our cell, this is at the beginning (z ≈ 0) or end (z ≈ c) of the cell.

Read it from `avg.dat`:

```bash
head -5 avg.dat     # vacuum potential at z ≈ 0
tail -5 avg.dat     # vacuum potential at z ≈ c
```

---

## 8. Calculating the Work Function

```
V_vacuum = 0.7009 Ry  (from avg.dat, column 3 at center of vacuum)
E_Fermi  = 4.9002 eV  (from pw.x output)

Φ = V_vacuum × 13.6058 eV/Ry - E_Fermi  (eV)
  = 0.700854 × 13.6058 - 4.9002
  = 9.5357 - 4.9002
  = 4.64 eV
```

### Check from output files
```bash
grep "Fermi" mn_slab.out
head -1 avg.dat
tail -1 avg.dat
```

---

## 10. Summary of Commands

### Setup
```bash
ssh sunraj@10.194.16.11
# password: sun@2026
ssh node3
mkdir -p /scratch/sunraj/Mn_wf/{pseudo,tmp}
cp /scratch/sunraj/Mn2N/pseudo/Mn.pbesol-spn-kjpaw_psl.0.3.1.UPF /scratch/sunraj/Mn_wf/pseudo/
```

### Step 1: SCF Calculation
```bash
cd /scratch/sunraj/Mn_wf
mpirun -np 32 /apps/software/q-e-qe-7.3.1/bin/pw.x -input mn_slab.in > mn_slab.out 2>&1
```

### Step 2: Potential Calculation
```bash
/apps/software/q-e-qe-7.3.1/bin/pp.x -input ppinput.in > ppoutput.out
```

### Step 3: Planar Average
```bash
/apps/software/q-e-qe-7.3.1/bin/average.x -input average.in > average.out
```

### Step 4: Extract Results
```bash
grep "Fermi" mn_slab.out
head -3 avg.dat
tail -3 avg.dat
```


## Results Summary

| Quantity | Value |
|---|---|
| Fermi energy (E_Fermi) | 4.9002 eV |
| Vacuum potential (V_vacuum) | 0.7009 Ry = 9.5357 eV |
| **Work function (Φ)** | **4.64 eV** |
| k-points | 15×15×3 (675 total) |
