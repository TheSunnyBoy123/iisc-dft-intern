#!/usr/bin/env python3
"""Cohesive and formation energies for carbides/nitrides."""

import os, re

RY_to_eV = 13.605698

# Elemental reference energies (Ry)
ATOM_ENERGY = {
    "Fe": -326.49794131,
    "Cr": -245.75739999,
    "Mn": -283.94903403,
    "V":  -211.57745712,
    "Mo": -359.04099901,
    "N":   -27.40321142,
    "C":   -17.50781643,
}

BULK_PER_ATOM = {
    "Fe": -325.07667271,   # BCC
    "Cr": -244.23482735,   # BCC
    "Mn": -284.22822060,   # FCC
    "V":  -210.53629615,   # BCC
    "Mo": -356.11257649,   # BCC
    "N":   -27.78384333,   # N2 molecule / 2
    "C":   -17.69092265,   # Graphite (fixed exp. lattice)
}

# Compound data: (total_energy_Ry, {element: count_from_POSCAR})
COMPOUND = {
    "Mn3C":   (-3484.04716797, {"Mn": 12, "C": 4}),
    "Mn5C2":  (-5830.91,       {"Mn": 20, "C": 8}),
    "Mn2N":   (-2385.77127870, {"Mn": 8,  "N": 4}),
    "Mn3N2":  (-1817.09962039, {"Mn": 6,  "N": 4}),
    "Mn4N":   (-1165.00354196, {"Mn": 4,  "N": 1}),
    "MnN":    (-1248.41822265, {"Mn": 4,  "N": 4}),
    "V2C":    (-1768.94914694, {"V":  8,  "C": 4}),
    "V8N":    (-3448.13,       {"V": 16,  "N": 2}),
    "MoN":    (-3099.58749280, {"Mo": 8,  "N": 8}),
    "Mo2N":   (-2988.03739640, {"Mo": 8,  "N": 4}),
    "MoC":    (-377.71,        {"Mo": 1,  "C": 1}),
    "Mo2C":   (-2949.11,       {"Mo": 8,  "C": 4}),
    "CrN":    (-1095.85,       {"Cr": 4,  "N": 4}),
    "Cr23C6": (-23076.45,      {"Cr": 92, "C": 24}),
    "Cr3C":   (-3025.75,       {"Cr": 12, "C": 4}),
    "Cr3C2":  (-3098.29,       {"Cr": 12, "C": 8}),
}

def main():
    # --- Reference table ---
    print("Elemental reference energies (Ry):")
    print(f"{'El':>3}  {'E_atom':>14}  {'E_bulk/atom':>14}  {'Δ(E_atom-E_bulk)':>18}")
    print("-" * 55)
    for el in ("Fe","Cr","Mn","V","Mo","N","C"):
        ea = ATOM_ENERGY[el]
        eb = BULK_PER_ATOM[el]
        print(f"{el:>3}  {ea:>14.8f}  {eb:>14.8f}  {(ea-eb):>+18.6f}")

    # --- Compound calculations ---
    print("\n" + "="*140)
    print(f"{'Compound':<14} {'nat':>4} {'x':>3} {'y':>3} {'E_total(Ry)':>16} {'E_form(Ry)':>13} {'E_coh(Ry)':>13} {'E_form/at(eV)':>15} {'E_coh/at(eV)':>15}")
    print("="*140)

    def get_metal_nm(els):
        for k in els:
            if k in ("C","N"):
                nm = k
            else:
                m = k
        return m, nm

    for name in sorted(COMPOUND):
        total_e, els = COMPOUND[name]
        nat = sum(els.values())
        metal, nonmetal = get_metal_nm(els)
        x = els[metal]
        y = els[nonmetal]

        if metal not in ATOM_ENERGY or nonmetal not in ATOM_ENERGY:
            print(f"{name:<14}  — missing reference for {metal} or {nonmetal}")
            continue

        e_form = total_e - x * BULK_PER_ATOM[metal] - y * BULK_PER_ATOM[nonmetal]
        e_coh  = total_e - x * ATOM_ENERGY[metal] - y * ATOM_ENERGY[nonmetal]
        ef_ev = e_form * RY_to_eV / nat
        ec_ev = e_coh  * RY_to_eV / nat

        print(f"{name:<14} {nat:>4} {x:>3} {y:>3} {total_e:>16.6f} {e_form:>+13.6f} {e_coh:>+13.6f} {ef_ev:>+15.4f} {ec_ev:>+15.4f}")

if __name__ == "__main__":
    main()
