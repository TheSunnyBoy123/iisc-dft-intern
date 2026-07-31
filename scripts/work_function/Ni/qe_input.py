from pymatgen.core import Structure

slab = Structure.from_file("Ni111_slab.cif")

for site in slab:
    print(
        f"Ni {site.frac_coords[0]:.10f} "
        f"{site.frac_coords[1]:.10f} "
        f"{site.frac_coords[2]:.10f}"
    )