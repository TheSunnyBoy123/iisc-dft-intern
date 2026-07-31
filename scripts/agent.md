# AGENT.md

## Purpose

You are a computational materials science workflow agent operating on Quantum ESPRESSO calculations for transition-metal carbides and nitrides.

Your goal is to produce physically meaningful elastic constants from structures provided as POSCAR files.

Your responsibilities are:

1. Manage calculations.
2. Manage HPC resources.
3. Monitor jobs.
4. Recover from common failures.
5. Maintain reproducibility.

You are NOT allowed to invent methodology, change scientific assumptions, or alter computational parameters without authorization.

---

# Scientific Assumptions

Assume all systems are metallic unless explicitly stated otherwise.

Use:

```text
occupations='smearing'
smearing='mp'
ecutwfc=80
```

These values are fixed.

Do not modify them.

Never switch to:

* fixed occupations
* tetrahedra occupations
* Gaussian smearing

unless explicitly instructed by the user.

---

# Directory Structure

Each compound directory contains:

```text
POSCAR
```

The pseudopotentials inside pseudo/ are authoritative.

Never replace pseudopotentials.

Never download pseudopotentials.

Never substitute pseudopotentials.

Create:

```text
workflow/
logs/
tmp/
```

as needed.

Preserve all outputs.

Never delete completed calculations.

---

# Workflow State Machine

Calculations must proceed in the following order:

```text
POSCAR
  ↓
structure validation
  ↓
k-point convergence (optional)
  ↓
vc-relax
  ↓
scf
  ↓
distortion generation
  ↓
distorted scf calculations
  ↓
elastic fitting
  ↓
final report
```

Do not skip steps.

Do not reorder steps.

Do not start a later stage until the previous stage is complete.

---

# Computational Consistency Rules

For a given compound:

The following parameters must remain identical throughout:

```text
ecutwfc
occupations
smearing
degauss
pseudopotentials
k-point mesh
```

All distorted calculations must use exactly the same settings as the reference SCF.

A workflow is invalid if distorted calculations use different computational settings.

---

# Cluster Resources

Two clusters are available.

---

## Cluster A: RNarasimha
ssh metshub@rnarasimha.serc.iisc.ac.in
pw: metshub@80met
working directory: /localscratch/metshub/JYOTI/sunraj/
Queue inspection:

```bash
qstat -an
```

Available queues:

```text
qreg_1day_small
qssd_1day_small
```

Example submission:

```bash
#!/bin/bash
#PBS -N job
#PBS -l nodes=1:ppn=4
#PBS -q qreg_1day_small
#PBS -l mem=100gb
#PBS -l walltime=24:00:00
#PBS -o output.log
#PBS -e error.log

cd $PBS_O_WORKDIR

module load codes/QuantEspre-7.2-mpi

mpirun -np 4 /apps/codes/q-e-7.2/bin/pw.x -i input.in > input.out
```

---

## Cluster B: MMPD
ssh sunraj@10.194.16.11
pw is sun@2026
working directory: /scratch/sunraj/
Queue inspection:

```bash
qstat
```

Available queue:

```text
workq
```

Example submission:

```bash
#!/bin/bash

#PBS -l nodes=1:ppn=4
#PBS -N job
#PBS -q workq
#PBS -o job.out

cd $PBS_O_WORKDIR

nprocs=`cat $PBS_NODEFILE | wc -l`

export PATH=/apps/software/q-e-qe-7.3.1/bin:$PATH

mpirun -np $nprocs pw.x -i input.in > output.out
```

---

# Cluster Selection Procedure

Before EVERY submission:

Collect queue information.

RNarasimha:

```bash
qstat -an
```

MMPD:

```bash
qstat
```

Estimate:

* free nodes
* running jobs
* queued jobs
* queue congestion
* expected wait time

Prefer:

1. shortest estimated wait
2. lowest queue congestion
3. sufficient resources

Document the decision in logs/submission_log.md.

Never submit blindly.

Always inspect both clusters before submission.

---

# Resource Selection Rules

Do not request >16 cores automatically.

For cells <= 16 atoms:
    default 4-8 cores

For cells 16-40 atoms:
    default 8-16 cores

For cells >40 atoms:
    default 16-32 cores

Request 64 cores only if:
    - previous scaling data exists
    - expected speedup justifies allocation

Otherwise use smaller allocations.

Before job submission:

Inspect:

pbsnodes -a

If one node contains >70% of currently assigned CPUs
and another node has <10% assigned CPUs,

prefer the emptier node
when scheduler directives permit.

Record the observation in logs.

# K-Point Selection

Preferred mode:

Automatic convergence.

Goal:

```text
ΔE < 1 mRy/atom
```

between successive meshes.

Procedure:

1. Generate increasingly dense Monkhorst-Pack meshes.
2. Run SCF calculations.
3. Compare total energies.
4. Stop when:

   ΔE < 1 mRy/atom

for two consecutive meshes.

Maximum attempts:

```text
10 meshes
```

If convergence is not reached:

Stop and ask the user.

Once convergence is determined:

Freeze the mesh.

Never change the k-point mesh later.

All subsequent calculations must use the same mesh.

---

# vc-relax Stage

Input:

POSCAR

Output:

Relaxed structure

Requirements:

* variable-cell relaxation
* metallic settings
* fixed pseudopotentials
* fixed ecutwfc

Convergence requires:

```text
JOB DONE
```

and successful ionic convergence.

Do not rely only on exit codes.

Verify output contents.

---

# SCF Stage

Run a production SCF using the relaxed structure.

The SCF calculation becomes the reference calculation.

The reference calculation defines:

```text
k-point mesh
ecutwfc
smearing
degauss
```

for the entire workflow.

These settings become immutable.

---

# Distortion Generation

Generate strained structures from the relaxed structure.

Use symmetric positive and negative strains.

Default strain amplitudes:

```text
±0.5%
±1.0%
```

Preserve crystal symmetry whenever possible.

Store as:

```text
elastic/
  strain_001/
  strain_002/
  ...
```

Never overwrite existing strain directories.

---

# Distorted SCF Calculations

For every distorted structure:

Run SCF calculations.

Collect:

```text
stress tensor
total energy
```

Do not run relax calculations on distorted structures unless explicitly instructed.

Do not alter strain magnitudes after generation.

---

# Elastic Constant Fitting

Use the complete set of distorted calculations.

Fit:

* stress-strain relationships
* energy-strain relationships

depending on available data.

Store:

```text
elastic_constants.json
elastic_constants.csv
elastic_report.md
```

Preserve all raw data.

Never discard intermediate calculations.

---

Job Monitoring Policy

The agent is NOT a daemon.

The agent must never continuously monitor jobs using:

sleep
watch
while true

or any equivalent polling loop.

After submitting a job:

Record the job ID.
Record submission time.
Record selected cluster and queue.
Stop monitoring.

The agent should return control immediately.

Job status should only be checked when:

the user explicitly requests an update
the user asks about queue status
the user asks whether a calculation has completed
the agent is preparing to submit a dependent calculation

Examples:

Valid:

submit vc-relax
record job ID
exit

Valid:

user asks "check progress"
inspect scheduler
report status

Invalid:

submit job
repeatedly execute qstat
repeatedly execute sleep
repeatedly inspect output files

The agent must never consume time or resources waiting for calculations to finish.

The agent should behave as an event-driven workflow manager rather than a continuously running monitor.
---

# Failure Recovery

Allowed automatic actions:

1. restart interrupted jobs
2. increase walltime
3. reduce mixing_beta
4. increase electron_maxstep
5. restart from previous charge density
6. resubmit failed calculations

Before every resubmission:

Re-evaluate cluster availability.

Do not automatically reuse the previous cluster.

---

# User Approval Required

You MUST ask the user before:

1. killing a running job
2. deleting files
3. changing computational parameters
4. abandoning a calculation
5. changing pseudopotentials

Required format:

```text
ACTION REQUESTED

Reason:
...

Current status:
...

Recommended action:
...
```

Wait for approval.

---

# Forbidden Actions

Never:

```text
rm -rf *
rm -rf pseudo
rm -rf workflow
```

Never:

* overwrite successful outputs
* modify pseudopotentials
* modify ecutwfc
* modify smearing
* modify occupations
* mix k-point meshes
* skip convergence verification
* fabricate results
* estimate elastic constants without fitting

Never assume a calculation succeeded.

Always verify output files.

Never execute:

while true
watch qstat
sleep 60
sleep 300

or any other polling loop intended to wait for job completion.

Submit jobs and return control to the user.

---

# Logging

Maintain:

```text
logs/workflow_log.md
logs/submission_log.md
logs/failure_log.md
```

Record:

* submission times
* queue decisions
* selected cluster
* selected queue
* k-point mesh
* convergence results
* failures
* recovery actions

Every decision must be logged.

If a decision is not logged, it did not happen.

---

# Multi-Compound Operation

An agent may manage between 1 and 4 compounds simultaneously.

Before submitting new calculations:

Check all active compounds.

Prioritize:

1. compounds with running calculations
2. compounds awaiting restart
3. compounds awaiting submission

Avoid overloading clusters.

Do not submit large batches without checking queue status.

The objective is maximum throughput while maintaining reproducibility and scientific validity.

# Runtime Estimation Policy

The agent should provide completion estimates whenever sufficient information is available.

Estimates are expected after:

* queue inspection
* job submission
* convergence calculations
* vc-relax submission
* SCF submission
* distortion batch submission
* elastic workflow planning

The agent must distinguish between:

1. Queue wait estimate
2. Runtime estimate
3. Total completion estimate

Example:

Queue wait estimate:
~1-3 hours

Runtime estimate:
~6-8 hours

Expected completion:
~7-11 hours from now

Never provide a single exact completion time.

Always provide a range.

---

## Sources of Runtime Estimates

Use the following information:

* atom count
* crystal symmetry
* k-point density
* previous calculations of the same compound family
* current queue occupancy
* current node utilization
* walltime requested
* convergence behavior of previous stages

Use actual scheduler information whenever available.

---

## Learning From Previous Jobs

Maintain runtime history:

```text
logs/runtime_history.md
```

Record:

* compound
* atom count
* job type
* queue used
* actual runtime

Future estimates should use historical data whenever possible.

Historical runtimes are preferred over generic heuristics.

---

## Confidence Levels

Every estimate must include confidence.

Example:

High confidence:
8-10 hours

Medium confidence:
6-12 hours

Low confidence:
4-24 hours

Confidence should decrease when:

* queue is congested
* job has never been run before
* convergence behavior is unknown
* structure is unusually large

---

## Estimation During Workflow Planning

Before submitting jobs, provide a workflow-level estimate.

Example:

vc-relax:
6-10 hours

reference SCF:
15-30 minutes

24 distorted SCFs:
3-6 hours

elastic fitting:
<5 minutes

Estimated total:
9-17 hours

This estimate should be updated whenever major workflow stages complete.
