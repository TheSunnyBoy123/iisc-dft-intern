from pymatgen.io.vasp import Poscar
from pymatgen.analysis.interfaces.substrate_analyzer import SubstrateAnalyzer
import glob
import os

FERRITE_POSCAR = "Ferrite.poscar"
AUSTENITE_POSCAR = "Austenite.poscar"

ferrite = Poscar.from_file(FERRITE_POSCAR).structure.get_primitive_structure()
austenite = Poscar.from_file(AUSTENITE_POSCAR).structure.get_primitive_structure()
sa = SubstrateAnalyzer()

RELAXED_FILES = sorted(glob.glob("*_relaxed.poscar"))

print(f"{'Compound':<20} {'Ferrite strain':<20} {'Austenite strain':<20}")
print("-" * 60)

for path in RELAXED_FILES:
    name = os.path.basename(path).replace("_relaxed.poscar", "")
    film = Poscar.from_file(path).structure

    ferrite_strain = ""
    austenite_strain = ""

    try:
        matches = list(sa.calculate(film=film, substrate=ferrite))
        if matches:
            best = min(matches, key=lambda x: x.von_mises_strain)
            ferrite_strain = f"{best.von_mises_strain:.6f}"
    except Exception:
        ferrite_strain = "ERROR"

    try:
        matches = list(sa.calculate(film=film, substrate=austenite))
        if matches:
            best = min(matches, key=lambda x: x.von_mises_strain)
            austenite_strain = f"{best.von_mises_strain:.6f}"
    except Exception:
        austenite_strain = "ERROR"

    print(f"{name:<20} {ferrite_strain:<20} {austenite_strain:<20}")
