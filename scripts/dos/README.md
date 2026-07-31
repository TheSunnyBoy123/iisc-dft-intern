# DOS Analysis: MoN vs MoC

## Workflow

### 1. Generate QE input files
```bash
python gen_dos_workflow.py
```
Creates `inputs/MoN/` and `inputs/MoC/` with SCF, NSCF, dos.x, and projwfc.x input files.

### 2. Run DOS calculations on cluster
```bash
qsub run_all_dos.sh
```
(Adjust paths in the script and `gen_dos_workflow.py` for your cluster.)

Runs:
- SCF → NSCF (denser k-grid) → `dos.x` (total DOS) → `projwfc.x` (projected DOS)

### 3. Plot results
```bash
python plot_dos.py
```
Generates figures in `figures/`:
- `total_dos_comparison.png` — MoN vs MoC total DOS
- `pdos_MoN.png` / `pdos_MoC.png` — Partial DOS per compound
- `mo_d_comparison.png` — Mo-d states compared
- `np_cp_comparison.png` — N-p vs C-p states
- `pdos_comparison_panel.png` — Side-by-side comparison

### 4. Test locally with mock data
```bash
python plot_dos.py --mock
```
Generates synthetic DOS data and runs the full plotting pipeline for testing.
