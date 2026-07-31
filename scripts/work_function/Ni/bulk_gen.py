from pymatgen.core import Lattice, Structure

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