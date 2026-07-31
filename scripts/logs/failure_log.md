# Failure Log

## Mn3C elastic — Job 4013 (MMPD workq)
- **Error:** Strain SCFs started from `atomic` wavefunctions (no wavefunction reuse). Each strain needed ~25h to converge from scratch. With 48h walltime and ref SCF taking 25h, only 0-1 strains possible.
- **Recovery:** Killed 4013 (approved). Fixed `run_elastic.sh` to share ref SCF outdir, removing `startingwfc='atomic'`. Resubmitted as Job 4062.

## Mn7C3 vc-relax — Job 4004 (MMPD workq)
- **Error:** CG diag, 24 cores, 48h walltime. Only reached iteration 23 (SCF accuracy 0.0011 Ry), never converged first ionic step. Hit walltime.
- **Recovery:** Resubmitted as Job 4063 with 32 cores for faster per-iteration time.

## Mn6C vc-relax — Job 452915 (rnarasimha qssd_1day_small)
- **Error:** Davidson diag with mixing_ndim=20. SCF accuracy oscillating at 0.003-0.005 Ry after 90 iterations — limit cycling, not converging.
- **Root cause:** Previous CG run (Job 435430) converged first SCF in 24 iterations but was killed at 24h walltime. Switched to Davidson to speed up, but Davidson cannot converge this system.
- **Planned recovery:** Re-submit with CG diag to qreg_3day_small (72h) after current job finishes. CG is proven to converge for Mn6C.

## rnarasimha qreg_3day_small — full
- **Issue:** Queue at capacity (10 running + 10 queued). Cannot submit new jobs.
- **Workaround:** Use MMPD workq for Mn7C3 instead. Wait for Mn6C slot.
