#!/usr/bin/env python3
import re, sys, os

def parse_vcrelax_out(out_path):
    with open(out_path) as f:
        txt = f.read()

    cell_blocks = re.findall(
        r'CELL_PARAMETERS \(angstrom\)\n((?:\s+[-\d.]+\s+[-\d.]+\s+[-\d.]+\n){3})', txt)
    if not cell_blocks:
        raise ValueError("No CELL_PARAMETERS found")
    cell = [[float(x) for x in row.split()] for row in cell_blocks[-1].strip().split('\n')]

    pos_blocks = re.findall(
        r'ATOMIC_POSITIONS \(crystal\)\n((?:\s*\S+\s+[-\d.]+\s+[-\d.]+\s+[-\d.]+\n)+)', txt)
    if not pos_blocks:
        raise ValueError("No ATOMIC_POSITIONS found")
    positions = []
    for line in pos_blocks[-1].strip().split('\n'):
        parts = line.split()
        elem = re.sub(r'[0-9+\-]+$', '', parts[0])
        positions.append((elem, float(parts[1]), float(parts[2]), float(parts[3])))
    return cell, positions

def relaxed_params_to_poscar(params_path, species_map):
    with open(params_path) as f:
        lines = f.readlines()
    
    cell_lines = []
    pos_lines = []
    in_cell = False
    in_pos = False
    for line in lines:
        if line.startswith('cell:'):
            in_cell = True; in_pos = False; continue
        if line.startswith('positions:'):
            in_cell = False; in_pos = True; continue
        if in_cell:
            cell_lines.append([float(x) for x in line.strip().split()])
        if in_pos:
            parts = line.strip().split()
            elem = re.sub(r'[0-9+\-]+$', '', parts[0])
            pos_lines.append((elem, float(parts[1]), float(parts[2]), float(parts[3])))
    return cell_lines, pos_lines

def make_poscar(cell, positions, formula, elements, counts):
    lines = [formula, "1.0"]
    for vec in cell:
        lines.append(f"  {vec[0]:20.14f}  {vec[1]:20.14f}  {vec[2]:20.14f}")
    lines.append("  ".join(elements))
    lines.append("  ".join(str(c) for c in counts))
    lines.append("direct")
    for elem, x, y, z in positions:
        lines.append(f"    {x:.15f}  {y:.15f}  {z:.15f} {elem}")
    return "\n".join(lines) + "\n"

# compound info: (key, elements, counts, formula)
COMPOUNDS = {
    "FeN":    ("Fe", "N",         [4,4],   "Fe4 N4"),
    "Fe2N":   ("Fe", "N",         [8,4],   "Fe8 N4"),
    "Fe3N":   ("Fe", "N",         [6,2],   "Fe6 N2"),
    "Fe2C":   ("Fe", "C",         [4,2],   "Fe4 C2"),
    "Fe3C_H": ("Fe", "C",         [6,2],   "Fe6 C2"),
    "Fe3C_O": ("Fe", "C",         [12,4],  "Fe12 C4"),
    "Fe5C2":  ("Fe", "C",         [20,8],  "Fe20 C8"),
}

def main():
    out_dir = sys.argv[1] if len(sys.argv) > 1 else "."
    for name, (el1, el2, counts, formula) in COMPOUNDS.items():
        out_path = os.path.join(out_dir, f"{name}.poscar")
        params_path = os.path.join(sys.argv[1] if len(sys.argv) > 1 else ".", f"{name}_relaxed_params.dat")
        
        vcrelax_path = os.path.join(sys.argv[1] if len(sys.argv) > 1 else ".", f"{name}_vcrelax.out")
        
        cell, positions = None, None
        if os.path.exists(params_path) and params_path != os.path.join(out_dir, f"{name}_relaxed_params.dat"):
            print(f"  {name}: using relaxed_params.dat")
            cell, positions = relaxed_params_to_poscar(params_path, None)
        elif os.path.exists(vcrelax_path):
            print(f"  {name}: parsing vcrelax.out")
            cell, positions = parse_vcrelax_out(vcrelax_path)
        else:
            print(f"  {name}: no input found at {vcrelax_path} or {params_path}")
            continue
        
        poscar = make_poscar(cell, positions, formula, [el1, el2], counts)
        with open(out_path, "w") as f:
            f.write(poscar)
        print(f"  -> {out_path}")

if __name__ == "__main__":
    main()
