from pymatgen.core import Lattice, Structure
from pymatgen.core.surface import SlabGenerator

a = 3.523153

bulk = Structure(
    Lattice.cubic(a),
    ["Ni","Ni","Ni","Ni"],
    [
        [0,0,0],
        [0,0.5,0.5],
        [0.5,0,0.5],
        [0.5,0.5,0]
    ]
)

slabgen = SlabGenerator(
    bulk,
    miller_index=(1,1,1),
    min_slab_size=15.0,
    min_vacuum_size=16.0,
    center_slab=True,
    primitive=False,
)

slabs = slabgen.get_slabs()

slab = slabs[0]

print("Atoms:", len(slab))
print(slab.lattice.matrix)
print(slab.lattice)

slab.to(filename="Ni111_slab.cif")