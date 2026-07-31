import os

PSEUDO = "/localscratch/metshub/JYOTI/sunraj/MoC/pseudo"
QE = "pw.x"
DOS = "dos.x"
PROJ = "projwfc.x"
MPI = "mpirun -np 4"

BASE = "/localscratch/metshub/JYOTI/sunraj"

COMPOUNDS = {
    "MoN": {
        "nat": 16,
        "ntyp": 2,
        "cell": [
            [2.843285484, -4.924714918, 0.0],
            [2.843285484,  4.924714918, 0.0],
            [0.0,          0.0,         5.625109821],
        ],
        "positions": [
            ("Mo", 0.5105163750, 0.4894836250, 0.4923836363),
            ("Mo", 0.0210327500, 0.5105163750, 0.9923836363),
            ("Mo", 0.4894836250, 0.9789672500, 0.9923836363),
            ("Mo", 0.5105163750, 0.0210327500, 0.4923836363),
            ("Mo", 0.9789672500, 0.4894836250, 0.4923836363),
            ("Mo", 0.4894836250, 0.5105163750, 0.9923836363),
            ("Mo", 0.0000000000, 0.0000000000, 0.4863608587),
            ("Mo", 0.0000000000, 0.0000000000, 0.9863608587),
            ("N",  0.8333495078, 0.1666504922, 0.7470925689),
            ("N",  0.6666990155, 0.8333495078, 0.2470925689),
            ("N",  0.1666504922, 0.3333009845, 0.2470925689),
            ("N",  0.8333495078, 0.6666990155, 0.7470925689),
            ("N",  0.3333009845, 0.1666504922, 0.7470925689),
            ("N",  0.1666504922, 0.8333495078, 0.2470925689),
            ("N",  0.6666666667, 0.3333333333, 0.2222165256),
            ("N",  0.3333333333, 0.6666666667, 0.7222165256),
        ],
        "kpts_scf": [6, 6, 6],
        "kpts_nscf": [12, 12, 12],
        "pseudo_Mo": "Mo.pbesol-spn-kjpaw_psl.1.0.0.UPF",
        "pseudo_X": "N.pbesol-n-kjpaw_psl.1.0.0.UPF",
        "mass_X": 14.007,
    },
    "MoC": {
        "nat": 2,
        "ntyp": 2,
        "cell": [
            [1.445920609, -2.504407958, 0.0],
            [1.445920609,  2.504407958, 0.0],
            [0.0,          0.0,         2.807216625],
        ],
        "positions": [
            ("Mo", 0.0, 0.0, 0.0),
            ("C",  0.3333333333, 0.6666666667, 0.5),
        ],
        "kpts_scf": [12, 12, 12],
        "kpts_nscf": [24, 24, 24],
        "pseudo_Mo": "Mo.pbesol-spn-kjpaw_psl.1.0.0.UPF",
        "pseudo_X": "C.pbesol-n-kjpaw_psl.1.0.0.UPF",
        "mass_X": 12.011,
    },
}


def cell_str(cell):
    return "\n".join(f"  {v[0]:20.14f}  {v[1]:20.14f}  {v[2]:20.14f}" for v in cell)


def pos_str(positions):
    return "\n".join(f"{s}   {x:.10f}  {y:.10f}  {z:.10f}" for s, x, y, z in positions)


def gen_scf(name, c):
    matdir = os.path.join(BASE, name)
    pseudo_dir = os.path.join(matdir, "pseudo")
    outdir = os.path.join(matdir, "tmp")

    species = f"""ATOMIC_SPECIES
Mo  95.940  {c['pseudo_Mo']}
{name[2]}   {c['mass_X']}  {c['pseudo_X']}"""

    kpts = " ".join(str(k) for k in c["kpts_scf"])

    return f"""&CONTROL
    calculation   = 'scf'
    pseudo_dir    = '{pseudo_dir}/'
    outdir        = '{outdir}/'
    prefix        = '{name}_dos'
    forc_conv_thr = 1.0D-4
    etot_conv_thr = 1.0D-6
    disk_io       = 'low'
/
&SYSTEM
    ibrav         = 0
    nat           = {c['nat']}
    ntyp          = {c['ntyp']}
    ecutwfc       = 80
    occupations   = 'smearing'
    smearing      = 'mv'
    degauss       = 0.02
/
&ELECTRONS
    conv_thr         = 1.0D-8
    mixing_beta      = 0.15
    mixing_mode      = 'local-TF'
    electron_maxstep = 250
    diagonalization  = 'david'
/
{species}
K_POINTS (automatic)
{kpts} 0 0 0
CELL_PARAMETERS (angstrom)
{cell_str(c['cell'])}
ATOMIC_POSITIONS (crystal)
{pos_str(c['positions'])}
"""


def gen_nscf(name, c):
    matdir = os.path.join(BASE, name)
    outdir = os.path.join(matdir, "tmp")
    kpts = " ".join(str(k) for k in c["kpts_nscf"])

    return f"""&CONTROL
    calculation   = 'nscf'
    pseudo_dir    = '{matdir}/pseudo/'
    outdir        = '{outdir}/'
    prefix        = '{name}_dos'
    forc_conv_thr = 1.0D-4
    etot_conv_thr = 1.0D-6
    disk_io       = 'low'
/
&SYSTEM
    ibrav         = 0
    nat           = {c['nat']}
    ntyp          = {c['ntyp']}
    ecutwfc       = 80
    occupations   = 'smearing'
    smearing      = 'mv'
    degauss       = 0.02
    nbnd          = {c['nat'] * 8}
/
&ELECTRONS
    conv_thr         = 1.0D-8
    mixing_beta      = 0.15
    mixing_mode      = 'local-TF'
    electron_maxstep = 250
    diagonalization  = 'david'
/
K_POINTS (automatic)
{kpts} 0 0 0
"""


def gen_dos(name, c):
    matdir = os.path.join(BASE, name)
    outdir = os.path.join(matdir, "tmp")
    prefix = f"{name}_dos"

    return f"""&DOS
    prefix     = '{prefix}'
    outdir     = '{outdir}/'
    fildos     = '{prefix}.dos'
    DeltaE     = 0.01
    degauss    = 0.02
/
"""


def gen_projwfc(name, c):
    matdir = os.path.join(BASE, name)
    outdir = os.path.join(matdir, "tmp")
    prefix = f"{name}_dos"
    X = name[2]

    return f"""&PROJWFC
    prefix     = '{prefix}'
    outdir     = '{outdir}/'
    filproj    = '{prefix}.pdos'
    DeltaE     = 0.01
    degauss    = 0.02
/
"""


def main():
    os.makedirs("inputs", exist_ok=True)

    for name, c in COMPOUNDS.items():
        inpdir = f"inputs/{name}"
        os.makedirs(inpdir, exist_ok=True)

        # SCF
        with open(f"{inpdir}/scf.in", "w") as f:
            f.write(gen_scf(name, c))

        # NSCF
        with open(f"{inpdir}/nscf.in", "w") as f:
            f.write(gen_nscf(name, c))

        # dos.x
        with open(f"{inpdir}/dos.in", "w") as f:
            f.write(gen_dos(name, c))

        # projwfc.x
        with open(f"{inpdir}/projwfc.in", "w") as f:
            f.write(gen_projwfc(name, c))

        print(f"Generated inputs for {name} in {inpdir}/")

    # PBS master script
    with open("run_all_dos.sh", "w") as f:
        f.write("""#!/bin/bash
#PBS -N Mo_MC_DOS
#PBS -l select=1:ncpus=4:mpiprocs=4
#PBS -l walltime=12:00:00
#PBS -q qreg_1day_small
#PBS -j oe
#PBS -o dos_workflow.log

module load codes/QuantEspre-7.2
export OMP_NUM_THREADS=1

BASE=/localscratch/metshub/JYOTI/sunraj

run_compound() {
    local NAME=$1
    local INP_DIR=$2
    local MATDIR=$BASE/$NAME

    mkdir -p $MATDIR/pseudo $MATDIR/tmp

    # Copy pseudopotentials if needed
    for pp in Mo.pbesol-spn-kjpaw_psl.1.0.0.UPF C.pbesol-n-kjpaw_psl.1.0.0.UPF N.pbesol-n-kjpaw_psl.1.0.0.UPF; do
        [ -f $MATDIR/pseudo/$pp ] || cp $BASE/MoC/pseudo/$pp $MATDIR/pseudo/
    done

    echo "=== $NAME: SCF ==="
    mpirun -np 4 pw.x -in $INP_DIR/scf.in > $MATDIR/scf.out
    grep -q "JOB DONE" $MATDIR/scf.out || { echo "SCF failed for $NAME"; return 1; }

    echo "=== $NAME: NSCF ==="
    mpirun -np 4 pw.x -in $INP_DIR/nscf.in > $MATDIR/nscf.out
    grep -q "JOB DONE" $MATDIR/nscf.out || { echo "NSCF failed for $NAME"; return 1; }

    echo "=== $NAME: Total DOS ==="
    mpirun -np 4 dos.x -in $INP_DIR/dos.in > $MATDIR/dos.out
    grep -q "JOB DONE" $MATDIR/dos.out || { echo "dos.x failed for $NAME"; return 1; }

    echo "=== $NAME: Projected DOS ==="
    mpirun -np 4 projwfc.x -in $INP_DIR/projwfc.in > $MATDIR/projwfc.out
    grep -q "JOB DONE" $MATDIR/projwfc.out || { echo "projwfc.x failed for $NAME"; return 1; }

    echo "=== $NAME completed ==="
}

SCRIPT_DIR=$(cd "$(dirname "$0")" && pwd)

run_compound "MoN" "$SCRIPT_DIR/inputs/MoN"
run_compound "MoC" "$SCRIPT_DIR/inputs/MoC"

echo "=== All DOS calculations complete ==="
""")
    os.chmod("run_all_dos.sh", 0o755)

    print("Generated run_all_dos.sh submission script")


if __name__ == "__main__":
    main()
