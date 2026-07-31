# Submission Log

## Cluster Selection
- **MMPD** (sunraj@10.194.16.11): workq, default cluster based on previous workflow
- **RNarasimha** (metshub@rnarasimha.serc.iisc.ac.in): alternative

## Job Records

### 2026-06-30 — Cluster Selection
- **Cluster:** MMPD (10.194.16.11) — workq
- **RNarasimha:** unreachable (SSH connection timed out)
- **MMPD queue:** 8 running, 0 queued; 692/768 cores free across nodes 1-3
- **Decision:** Submit all 12 jobs to MMPD workq, 4 cores each

### First run failures (fixed)
- **All atoms**: CRASHED — `fixed occupations + LSDA needs tot_magnetization`  
  Fix: changed `starting_magnetization` → `tot_magnetization`
- **V bulk + others**: CRASHED — pseudo_dir without quotes, QE used default path  
  Fix: all pseudo_dir now properly quoted with absolute path
- **Mo bulk**: Files not uploaded (scp interruption)  
  Fix: created and packaged all Mo files

### 2026-06-30 — Second submission (after fixes)
| Job ID | Element | Type | Submitted | Status |
|--------|---------|------|-----------|--------|
| 4469 | Mn | atom scf | 2026-06-30 | R |
| 4470 | Fe | atom scf | 2026-06-30 | R |
| 4471 | Cr | atom scf | 2026-06-30 | R |
| 4472 | V | atom scf | 2026-06-30 | R |
| 4473 | Mo | atom scf | 2026-06-30 | R |
| 4474 | N | atom scf | 2026-06-30 | R |
| 4475 | C | atom scf | 2026-06-30 | R |
| 4476 | Mn | bulk vc-relax+scf | 2026-06-30 | E (killed - cleanup) |
| 4477 | Fe | bulk vc-relax+scf | 2026-06-30 | E (killed - cleanup) |
| 4478 | Cr | bulk vc-relax+scf (AFM) | 2026-06-30 | E (killed - cleanup) |
| 4479 | V | bulk vc-relax+scf | 2026-06-30 | E (killed - cleanup) |
| 4480 | Mo | bulk vc-relax+scf | 2026-06-30 | E (killed - cleanup) |

### 2026-06-30 — Third submission (clean slate)
Issues fixed: killed ghost processes, cleaned all output files, fresh start.

| Job ID | Element | Type | Submitted | Status |
|--------|---------|------|-----------|--------|
| 4481 | Mn | atom scf | 2026-06-30 11:36 | E (walltime issue) |
| 4482 | Fe | atom scf | 2026-06-30 11:36 | E |
| 4483 | Cr | atom scf | 2026-06-30 11:36 | E |
| 4484 | V | atom scf | 2026-06-30 11:36 | E |
| 4485 | Mo | atom scf | 2026-06-30 11:36 | E |
| 4486 | N | atom scf | 2026-06-30 11:36 | E |
| 4487 | C | atom scf | 2026-06-30 11:36 | E |
| 4488 | Mn | bulk vc-relax+scf (FCC FM) | 2026-06-30 11:36 | E |
| 4489 | Fe | bulk vc-relax+scf (BCC FM) | 2026-06-30 11:36 | E |
| 4490 | Cr | bulk vc-relax+scf (BCC AFM) | 2026-06-30 11:36 | E |
| 4491 | V | bulk vc-relax+scf (BCC NM) | 2026-06-30 11:36 | E |
| 4492 | Mo | bulk vc-relax+scf (BCC NM) | 2026-06-30 11:36 | E |
|--------|---------|------|-----------|--------|

### 2026-06-30 — Fourth submission (walltime added)
Root cause of 3rd failure: PBS scripts had no `-l walltime=`, default was too short. Added `walltime=12:00:00` for atoms, `24:00:00` for bulks.

| Job ID | Element | Type | Submitted | Status |
|--------|---------|------|-----------|--------|
| 4500 | Mn | atom scf | 2026-06-30 ~11:50 | R (running) |
| 4501 | Fe | atom scf | 2026-06-30 ~11:50 | R |
| 4502 | Cr | atom scf | 2026-06-30 ~11:50 | R |
| 4503 | V | atom scf | 2026-06-30 ~11:50 | R |
| 4504 | Mo | atom scf | 2026-06-30 ~11:50 | R |
| 4505 | N | atom scf | 2026-06-30 ~11:50 | R |
| 4506 | C | atom scf | 2026-06-30 ~11:50 | R |
| 4507 | Mn | bulk vc-relax+scf (FCC FM) | 2026-06-30 ~11:50 | R |
| 4508 | Fe | bulk vc-relax+scf (BCC FM) | 2026-06-30 ~11:50 | R |
| 4509 | Cr | bulk vc-relax+scf (BCC AFM) | 2026-06-30 ~11:50 | R |
| 4510 | V | bulk vc-relax+scf (BCC NM) | 2026-06-30 ~11:50 | R |
| 4511 | Mo | bulk vc-relax+scf (BCC NM) | 2026-06-30 ~11:50 | R |
