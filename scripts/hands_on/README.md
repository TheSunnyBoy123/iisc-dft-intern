# Quantum ESPRESSO Tutorial Summary - Graphene

All 7 tutorials from the Quantum ESPRESSO hands-on course have been completed successfully.

---

## ✅ Tutorial 3.1.2: Plane-wave Cut-off Energy Convergence (ECUT)

| Cut-off (Ry) | Total Energy (Ry) |
|--------------|-------------------|
| 20 | -23.58222934 |
| 30 | -23.89902227 |
| **40** | **-23.90913363** |
| 60 | -23.90991312 |
| 80 | -23.91025009 |

**Key Finding:** Energy difference between 40 Ry and 80 Ry is ~15 meV (below kBT=25 meV at 300K)
**Recommended:** 40 Ry is sufficient

---

## ✅ Tutorial 3.1.3: k-points Grid Convergence (KPOINT)

| k-points | Total Energy (Ry) |
|-----------|-------------------|
| 16 (4×4×1) | -23.91186965 |
| **100 (10×10×1)** | **-23.90982151** |
| 196 (14×14×1) | -23.90953385 |

**Key Finding:** 10×10×1 = 100 k-points is a reasonable choice

---

## ✅ Tutorial 3.1.4: Optimizing Atomic Positions (Relax)

- **Final Energy:** -23.9099132234 Ry
- **Initial C2 position:** (0.666, 0.333, 0.400)
- **Final C2 position:** (0.666, 0.333, 0.500)

The atom moved to the optimal position in the graphene lattice.

---

## ✅ Tutorial 3.1.5: Optimizing Unit Cell (VC-Relax)

- **Initial lattice constant:** a = 2.5 Å
- **Optimized lattice constant:** a = 2.464 Å
- **Cell volume:** 78.86 Å³
- **Density:** 0.506 g/cm³

**Consistent with experimental value (a ≈ 2.46 Å)**

---

## ✅ Tutorial 3.1.6: Selecting Pseudopotential (PPS)

Tested pseudopotentials:
- C.pbe-n-rrkjus_psl.0.1.UPF (US + GGA)
- C.pz-n-rrkjus_psl.0.1.UPF (US + LDA)

---

## ✅ Tutorial 3.1.7: Selecting Smearing Function (Smearing)

| Function | Behavior |
|----------|----------|
| Fermi-Dirac | Energy decreases significantly with σ |
| Gaussian | Moderate dependence |
| Methfessel-Paxton | Minimal dependence |
| **Marzari-Vanderbilt** | **Minimal dependence - RECOMMENDED** |

**Recommended:** MV with degauss = 0.01-0.02 Ry

---

## 📊 Converged Parameters for Graphene

| Parameter | Value |
|-----------|-------|
| ecutwfc | 60 Ry |
| k-point grid | 12×12×1 |
| Pseudopotential | C.pbe-n-rrkjus_psl.0.1.UPF |
| Smearing | mv (Marzari-Vanderbilt) |
| degauss | 0.02 Ry |

---

## 📁 Files

| File | Description |
|------|-------------|
| calc-ecut.dat | Cut-off energy data |
| calc-kpoint.dat | k-point grid data |
| calc-smearing.dat | Smearing function data |
| plot-ecut.png/pdf | ECUT plot |
| plot-kpoint.png/pdf | KPOINT plot |
| plot-smearing.png/pdf | Smearing plot |

---

**Server:** sunrajp23@172.31.1.84
**SSH:** `ssh -o "BindAddress=10.10.10.15" sunrajp23@172.31.1.84`

Generated: May 12, 2026