# Submission Log

## 2026-07-16

### Fe5C2 vc-relax — Job 4927 (MMPD workq)
- **Cluster:** MMPD (selected over RNarasimha: heavily congested vs 4 running, 0 queued on MMPD), ppn=16, -nk 4 -ndiag 2
- **Convergence thresholds (all fixed to 1.0D-4):** `conv_thr=1.0D-4`, `forc_conv_thr=1.0D-4`, `etot_conv_thr=1.0D-4`
- **Note:** First attempts (4907, 4910, 4913, 4917) failed — mpirun missing from compute node PATH; fixed by adding `/usr/local/bin` to PATH. Job 4922 killed and resubmitted as 4927 after user-requested threshold change (1.0D-5 → 1.0D-4).
- **Input:** CG diag, diago_cg_maxiter=40, ecutwfc=80, smearing='mp', degauss=0.02
- **K-mesh:** 4x2x4 (same converged mesh as isostructural Mn5C2)
- **Structure:** Monoclinic, 28 atoms (20 Fe + 8 C), nspin=2, FM Fe +0.7
- **Pseudos:** Fe.pbesol-spn-kjpaw_psl.1.0.0.UPF, C.pbesol-n-kjpaw_psl.1.0.0.UPF
- **Queue status:** Submitted to workq — node1 completely free (0/256 CPUs)
- **No k-point convergence:** skipped per user request (speed priority, Mn5C2 showed 0.039 meV/atom at same mesh)
- **Estimated runtime:** vc-relax ~6-12h
- **Next step:** After vc-relax, submit elastic workflow (elastic.pbs) — 24 strained SCFs + fitting

### Fe3C_H vc-relax — Job 4904 (MMPD workq)
- **Cluster:** MMPD, ppn=8, no explicit walltime
- **Input:** CG diag (`-nk 2 -ndiag 1`), 4x4x4 k-mesh, 8-atom hex cell
- **Status:** Started immediately (node1/1*8, R)
- **Runtime estimate:** 6-12 hours

## 2026-06-17

### Mn3C elastic — Job 4107 (MMPD workq)
- **Cluster:** MMPD, ppn=16, walltime=48h
- **Input:** CG diag, sequential strains, shared outdir for wavefunction reuse
- **Previous:** Jobs 4013, 4062 killed — QE 7.3.1 MPI bug made SCF extremely slow
- **Estimated runtime:** ~4-8 strains per 48h window; may need resubmit for remaining

### Mn7C3 vc-relax — Job 475193 (rnarasimha qreg_3day_small)
- **Cluster:** rnarasimha, ppn=32, walltime=72h
- **Input:** CG diag, mixing_ndim=20, local-TF, disk_io='medium'
- **Queue status:** Q (behind ~9 queued jobs in qreg_3day_small)

### Mn6C vc-relax — Job 475194 (rnarasimha qreg_3day_small)
- **Cluster:** rnarasimha, ppn=32, walltime=72h
- **Input:** CG diag (switched from David), mixing_ndim=20, local-TF, disk_io='medium'
- **Previous:** Job 452915 hit 24h walltime at iter 134, SCF accuracy 0.0021 Ry (Davidson limit-cycle)
- **Queue status:** Q

### Mn3C elastic — Job 4107 (MMPD workq) — duplicate entry, same as above
- **Cluster:** MMPD, ppn=16, walltime=48h
- **File:** Clean run_elastic.sh with CG diag, sequential strains

## Killed Jobs

- **4062** (Mn3C elastic, MMPD): QE 7.3.1 MPI bug — 3.6h/SCF iteration on 8 cores, 0/24 strains converged in 23h
- **4063** (Mn7C3 vcrelax, MMPD): QE 7.3.1 MPI bug — 14h/CG-iteration on 32 cores, only 2 iters in 23h
- Archives saved to /scratch/sunraj/debug_outputs/ and /scratch/sunraj/failed_jobs_info.txt

## 2026-06-23 — All compounds on MMPD

### Decision
rnarasimha saturated (60R+37Q, all nodes 48/48 busy). Switched Mn3C and Mn6C to MMPD
(200/256 free on node1, 0 queued). Kept Mn7C3 on rnarasimha (already running 23h55).

### Mn3C (4173.mmpd)
- FM vc-relax from experimental structure, single Mn +0.7
- `david` changed to `cg` for MMPD compatibility
- 8 cores, workq, 72h walltime
- Started immediately (R 00:00)

### Mn6C (4174.mmpd)
- 28-atom primitive, ferri Mn1/Mn2 split
- CG diag, diago_cg_maxiter=40
- 16 cores, workq, 72h walltime
- Started immediately (R)

### Canceled rnarasimha queue entries
- 506352 (Mn3C_FM_vc, qhm_1day) — deleted
- 506420 (Mn6C_relax, qreg_3day_small) — deleted

## 2026-07-16

### Fe3C_O vc-relax — Job 4902 (MMPD workq)
- **Cluster:** MMPD, ppn=16, -nk 4 -ndiag 2, node1 (completely free)
- **Input:** CG diag, ecutwfc=80, smearing='mp', degauss=0.02, nspin=2, starting_mag(Fe)=0.7
- **K-mesh:** 4x4x3 (reasonable, no convergence — user request for speed)
- **Pseudopotentials:** Fe.pbesol-spn-kjpaw_psl.1.0.0.UPF, C.pbesol-n-kjpaw_psl.1.0.0.UPF
- **Queue status:** submitting now — node1 has 0/256 assigned CPUs
- **Expected runtime:** ~4-8 hours (16-atom ortho, CG diag)
- **Actual runtime:** ~2.1 hours (7608s). BFGS hit nstep=50 limit, energy diff ~1e-6 Ry in final steps. Used Python workflow with /dev/shm SHM, david diag.

### Fe3C_O reference SCF — Job 4939 (MMPD workq)
- **Cluster:** MMPD, ppn=16, -nk 4 -ndiag 2
- **Stage:** reference SCF from relaxed structure
- **Expected runtime:** ~10-20 minutes
- **Actual:** E0 = -3995.45266 Ry, completed quickly

### Fe3C_O elastic — Job 4941 (MMPD workq)
- **Cluster:** MMPD, ppn=16, -nk 4 -ndiag 2
- **Stage:** 24 strain SCFs (±0.5%, ±1.0% for xx,yy,zz,xy,xz,yz) sequential
- **Expected runtime:** ~2-4 hours (strain SCFs from wavefunction reuse)
