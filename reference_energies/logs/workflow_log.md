# Workflow Log

## Objective
Compute high-quality elemental reference energies for PBESol calculations using the SPN PAW pseudopotentials.

## Elements
- **Bulk**: Mn (FCC FM), Fe (BCC FM), Cr (BCC AFM), V (BCC NM), Mo (BCC NM)
- **Atoms**: Mn, Fe, Cr, V, Mo, N, C

## Settings
- Functional: PBESol
- ecutwfc: 80 Ry (fixed per agent.md)
- conv_thr: 1.0e-5
- mixing_beta: 0.3
- diagonalization: david
- Pseudopotentials: SPN PAW from scripts/pseudo/

## Status (2026-06-30 11:40)
- **All 12 jobs running on MMPD workq** (4481-4492) — third submission after cleanup
- Jobs started at 11:36, running for ~2-4 min so far
- Expected runtime: ~3-30 min per atom (20Å box, ecutwfc=80), ~5-45 min per bulk (vc-relax+scf)
- Estimated completion: ~15-60 min from now (parallel on 4 cores each)

## Known issues (and fixes applied)
1. **starting_magnetization → tot_magnetization**: QE 7.3.1 requires `tot_magnetization` with `occupations='fixed'` + `nspin=2`
2. **pseudo_dir quoting**: QE requires quoted paths when using absolute paths
3. **Ghost processes**: Jobs continued running after file cleanup, causing invisible output. Fixed by `qdel` + clean `rm`
4. **Atom memory**: 20Å box + ecutwfc=80 creates 216³ FFT grid, ~2.6 GB RAM/proc. Cluster has 251 GB/node — sufficient.

## Actions taken
- 2026-06-30: Created directory structure, input files, run scripts, PBS scripts
- 2026-06-30: Checked clusters (MMPD available, RNarasimha unreachable)
- 2026-06-30: Submitted 12 jobs (4469-4480) — first attempt failed (input errors)
- 2026-06-30: Submitted 12 jobs (4481-4492) — third attempt, clean states, currently running
