#!/usr/bin/env python3
import re, os

SCRIPT_DIR = os.path.dirname(os.path.abspath(__file__))

def parse_params_dat(path):
    with open(path) as f:
        text = f.read()
    blocks = text.split("===")
    data = {}
    i = 1
    while i + 1 < len(blocks):
        name = blocks[i].strip()
        rest = blocks[i + 1]
        cell_lines = []
        pos_lines = []
        in_cell = False
        in_pos = False
        for line in rest.split("\n"):
            if line.startswith("cell:"):
                in_cell = True; in_pos = False; continue
            if line.startswith("positions:"):
                in_cell = False; in_pos = True; continue
            if in_cell and line.strip():
                cell_lines.append([float(x) for x in line.strip().split()])
            if in_pos and line.strip():
                parts = line.strip().split()
                elem = re.sub(r'[0-9+\-]+$', '', parts[0])
                pos_lines.append((elem, float(parts[1]), float(parts[2]), float(parts[3])))
        if cell_lines and pos_lines:
            data[name] = (cell_lines, pos_lines)
        i += 2
    return data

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

# Compounds with relaxed_params.dat (from MMPD)
params_data = parse_params_dat(os.path.join(SCRIPT_DIR, "all_params.dat"))

# FeN
if "FeN" in params_data:
    cell, pos = params_data["FeN"]
    poscar = make_poscar(cell, pos, "Fe4 N4", ["Fe", "N"], [4, 4])
    with open(os.path.join(SCRIPT_DIR, "FeN.poscar"), "w") as f:
        f.write(poscar)
    print("FeN.poscar written (relaxed)")

# Fe2N
if "Fe2N" in params_data:
    cell, pos = params_data["Fe2N"]
    poscar = make_poscar(cell, pos, "Fe8 N4", ["Fe", "N"], [8, 4])
    with open(os.path.join(SCRIPT_DIR, "Fe2N.poscar"), "w") as f:
        f.write(poscar)
    print("Fe2N.poscar written (relaxed)")

# Fe3N
if "Fe3N" in params_data:
    cell, pos = params_data["Fe3N"]
    poscar = make_poscar(cell, pos, "Fe6 N2", ["Fe", "N"], [6, 2])
    with open(os.path.join(SCRIPT_DIR, "Fe3N.poscar"), "w") as f:
        f.write(poscar)
    print("Fe3N.poscar written (relaxed)")

# Fe3C_H
if "Fe3C_H" in params_data:
    cell, pos = params_data["Fe3C_H"]
    poscar = make_poscar(cell, pos, "Fe6 C2", ["Fe", "C"], [6, 2])
    with open(os.path.join(SCRIPT_DIR, "Fe3C_H.poscar"), "w") as f:
        f.write(poscar)
    print("Fe3C_H.poscar written (relaxed)")

# Fe3C_O
if "Fe3C_O" in params_data:
    cell, pos = params_data["Fe3C_O"]
    poscar = make_poscar(cell, pos, "Fe12 C4", ["Fe", "C"], [12, 4])
    with open(os.path.join(SCRIPT_DIR, "Fe3C_O.poscar"), "w") as f:
        f.write(poscar)
    print("Fe3C_O.poscar written (relaxed)")

# Fe2C (from vcrelax.out, no relaxed_params.dat)
fe2c_cell = [
    [2.780687438, -0.000018504, -0.000006159],
    [-0.000028076, 4.234007472, -0.000001416],
    [-0.000009734, -0.000001473, 4.601081067],
]
fe2c_pos = [
    ("Fe", 0.5000618006, 0.2526587430, 0.1527321191),
    ("Fe", 0.5000345739, 0.7473629529, 0.8472849240),
    ("Fe", -0.0000500372, 0.2473285555, 0.6527109056),
    ("Fe", -0.0000463334, 0.7526293290, 0.3472530841),
    ("C", 0.4999456889, 0.5000049141, 0.5000146461),
    ("C", 0.0000543071, 0.0000155055, 0.0000043211),
]
poscar = make_poscar(fe2c_cell, fe2c_pos, "Fe4 C2", ["Fe", "C"], [4, 2])
with open(os.path.join(SCRIPT_DIR, "Fe2C.poscar"), "w") as f:
    f.write(poscar)
print("Fe2C.poscar written (relaxed, from vcrelax.out)")

# Fe5C2 (from vcrelax.out, no relaxed_params.dat)
fe5c2_cell = [
    [0.000015839, 11.377314336, -0.011664219],
    [4.448339535, 0.000005972, -0.000000807],
    [0.000000018, -0.639997142, -4.862976374],
]
fe5c2_pos = [
    ("Fe", 0.9025317938, 0.9146168097, 0.5824674700),
    ("Fe", 0.5975360750, 0.4146256771, 0.9174816414),
    ("Fe", 0.7152761835, 0.0850927225, 0.3076606669),
    ("Fe", 0.7847737757, 0.5850688699, 0.1922406333),
    ("Fe", 0.7847744816, 0.4149281721, 0.6922408243),
    ("Fe", 0.7152764114, 0.9149043273, 0.8076603548),
    ("Fe", 0.9025312331, 0.0853893585, 0.0824659972),
    ("Fe", 0.5975353755, 0.5853657156, 0.4174807805),
    ("Fe", 0.0000016379, 0.4302943263, 0.7499959092),
    ("Fe", 0.0000011103, 0.5697167899, 0.2499938773),
    ("Fe", 0.4024665261, 0.4146278271, 0.5825190975),
    ("Fe", 0.0974661973, 0.9146187761, 0.9175327103),
    ("Fe", 0.2152242653, 0.5850654150, 0.3077536107),
    ("Fe", 0.2847253560, 0.0850869246, 0.1923468833),
    ("Fe", 0.2847257390, 0.9149130463, 0.6923460940),
    ("Fe", 0.2152243756, 0.4149378413, 0.8077521943),
    ("Fe", 0.4024664059, 0.5853661528, 0.0825185373),
    ("Fe", 0.0974656264, 0.0853901799, 0.4175323762),
    ("Fe", 0.4999987519, 0.9303399824, 0.7500057608),
    ("Fe", 0.4999983026, 0.0696515758, 0.2500044553),
    ("C", 0.6134735785, 0.1874795358, 0.5795750138),
    ("C", 0.8866179299, 0.6875319031, 0.9203782783),
    ("C", 0.8866207567, 0.3124722946, 0.4203789373),
    ("C", 0.6134747817, 0.8125132304, 0.0795754642),
    ("C", 0.1133978258, 0.6875346489, 0.5796211783),
    ("C", 0.3865089793, 0.1874817155, 0.9204254498),
    ("C", 0.3865087023, 0.8125133894, 0.4204249458),
    ("C", 0.1133978219, 0.3124727920, 0.0796208580),
]
poscar = make_poscar(fe5c2_cell, fe5c2_pos, "Fe20 C8", ["Fe", "C"], [20, 8])
with open(os.path.join(SCRIPT_DIR, "Fe5C2.poscar"), "w") as f:
    f.write(poscar)
print("Fe5C2.poscar written (relaxed, from vcrelax.out)")

print("\nDone! All relaxed POSCAR files generated in interface/")
