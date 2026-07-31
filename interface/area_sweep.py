from pymatgen.io.vasp import Poscar
from pymatgen.analysis.interfaces.substrate_analyzer import SubstrateAnalyzer
import numpy as np
import matplotlib.pyplot as plt

FERRITE_POSCAR = "Ferrite.poscar"
AUSTENITE_POSCAR = "Austenite.poscar"

ferrite = Poscar.from_file(FERRITE_POSCAR).structure.get_primitive_structure()
austenite = Poscar.from_file(AUSTENITE_POSCAR).structure.get_primitive_structure()
sa = SubstrateAnalyzer()

COMPOUND = "Mn4N_relaxed.poscar"
film = Poscar.from_file(COMPOUND).structure

def sweep(film, substrate, label):
    matches = list(sa.calculate(film=film, substrate=substrate))
    areas = sorted(set(m.match_area for m in matches))
    strains = []
    for a in areas:
        ok = [m for m in matches if m.match_area <= a]
        best = min(ok, key=lambda x: x.von_mises_strain)
        strains.append(best.von_mises_strain)
    return np.array(areas), np.array(strains)

a_f, s_f = sweep(film, ferrite, "Ferrite")
a_a, s_a = sweep(film, austenite, "Austenite")

plt.figure(figsize=(8, 5))
plt.plot(a_f, s_f * 100, "o-", label="Ferrite (BCC)", ms=4)
plt.plot(a_a, s_a * 100, "s-", label="Austenite (FCC)", ms=4)
plt.xlabel("Max match area (Å²)")
plt.ylabel("Best von Mises strain (%)")
plt.title(f"{COMPOUND.replace('_relaxed.poscar', '')} — strain vs area limit")
plt.legend()
plt.grid(ls=":")
plt.tight_layout()
plt.savefig("strain_vs_area.png", dpi=300)
plt.show()

print(f"{'Area limit (Å²)':<16} {'Ferrite strain (%)':<20} {'Austenite strain (%)':<20}")
print("-" * 56)
for a in np.linspace(50, max(max(a_f), max(a_a)), 15):
    sf = min(s_f[a_f <= a]) * 100 if np.any(a_f <= a) else np.nan
    sa_val = min(s_a[a_a <= a]) * 100 if np.any(a_a <= a) else np.nan
    print(f"{a:<16.0f} {sf:<20.4f} {sa_val:<20.4f}")
