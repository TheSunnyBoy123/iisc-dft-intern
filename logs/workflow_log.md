# Workflow Log

## Current Objective
Obtain correct ground-state reference energy for bulk bcc Cr for cohesive-energy calculations of Cr carbides/nitrides.

## Status
- **Cr**: vc-relax nspin=1 (Job 4371, MMPD) — running, expect 20-40 min on 4 cores, 10×10×10 k-mesh
- **V**: atom converged at -211.57927687 Ry after fixing convergence (Job 4363)
- **Mo**: nspin=1 diagnostic converged at -358.67204331 Ry (Job 4364)
- **V/Mo atoms**: both still need nspin=1 runs for consistent reference with non-magnetic bulk

## Pending
1. Wait for Cr vc-relax (4371) to finish
2. Run nspin=2 SCF at relaxed Cr structure to verify no lower magnetic state
3. Update cohesive_energy.py with correct references
4. Recompute all Cr compound formation energies
