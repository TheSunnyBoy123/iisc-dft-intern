# Cohesive Energy Data

## Elemental Reference Energies (Ry)

| Element | E_atom (Ry) | E_bulk_total (Ry) | nat | E_bulk/atom (Ry) | E_coh (eV) | Status |
|---------|-------------|-------------------|-----|------------------|-------------|--------|
| Fe | -326.49794131 | ? (vc-relax running) | 2 | ? | ? | 🔄 Fe bulk vc-relax FM (was NM) |
| Cr | -245.75739999 | ? (vc-relax running) | 2 | ? | ? | 🔄 Cr bulk vc-relax AFM (was NM) |
| Mn | -283.94903403 | -284.22822060 | 1 | -284.22822060 | +3.80 | ✅ OK |
| V | -211.57747141¹ | -421.07259231 | 2 | -210.53629615 | -14.17 | ❌ E_coh negative (atom SP, bulk NM) |
| Mo | -359.04099901 | -712.22515298 | 2 | -356.11257649 | -39.84 | ❌ E_coh negative (atom SP, bulk NM) |
| N | -27.40321142 | -55.56768666 | 2 | -27.78384333 | +5.18 | ✅ OK (N₂ molecule) |
| C | -17.50781643 | -35.38184530 | 2 | -17.69092265 | +2.49 | ⚠️ Graphite GGA, no vdW |

¹ V atom — job killed before convergence; last iteration energy used, no `!` line.

## Compound Total Energies (Ry)

| Compound | Formula | E_total (Ry) | nat (POSCAR) | Formula units | E_per_fu (Ry) | Status |
|----------|---------|-------------|--------------|---------------|---------------|--------|
| Mn₃C | Mn₁₂C₄ | -3484.04716797 | 16 | 4 | -871.011792 | ✅ |
| Mn₅C₂ | Mn₂₀C₈ | -5830.91 | 28 | 4 | -1457.7275 | ✅ |
| Mn₂N | Mn₈N₄ | -2385.77127870 | 12 | 4 | -596.442820 | ✅ |
| Mn₃N₂ | Mn₆N₄ | -1817.09962039 | 10 | 2 | -908.549810 | ✅ |
| Mn₄N | Mn₄N₁ | -1165.00354196 | 5 | 1 | -1165.003542 | ✅ |
| MnN | Mn₄N₄ | -1248.41822265 | 8 | 4 | -312.104556 | ✅ |
| CrN | Cr₄N₄ | -1095.85 | 8 | 4 | -273.9625 | ✅ (but Cr bulk suspect) |
| Cr₂₃C₆ | Cr₉₂C₂₄ | -23076.45 | 116 | 4 | -5769.1125 | ✅ (but Cr bulk suspect) |
| Cr₃C | Cr₁₂C₄ | -3025.75 | 16 | 4 | -756.4375 | ✅ (but Cr bulk suspect) |
| Cr₃C₂ | Cr₁₂C₈ | -3098.29 | 20 | 4 | -774.5725 | ✅ (but Cr bulk suspect) |
| V₂C | V₈C₄ | -1768.94914694 | 12 | 4 | -442.237287 | ✅ (but V bulk suspect) |
| V₈N | V₁₆N₂ | -3448.13 | 18 | 2 | -1724.065 | ✅ (but V bulk suspect) |
| Mo₂N | Mo₈N₄ | -2988.03739640 | 12 | 4 | -747.009349 | ✅ (but Mo bulk suspect) |
| MoN | Mo₈N₈ | -3099.58749280 | 16 | 8 | -387.448437 | ✅ (but Mo bulk suspect) |
| MoC | Mo₁C₁ | -377.71 | 2 | 2 | -188.855 | ✅ (but Mo bulk suspect) |
| Mo₂C | Mo₈C₄ | -2949.11 | 12 | 4 | -737.2775 | ✅ (but Mo bulk suspect) |

**Notes:**
- E_per_fu = E_total / n_formula_units, where n_fu = nat / (x + y) for M_xX_y
- All Cr/V/Mo compound formation energies depend on bulk references that are currently incorrect
- Mn compounds use correct bulk references and should be reliable

## Status Summary

| Element | Atom | Bulk reference | Next step |
|---------|------|---------------|-----------|
| Fe | ✅ | 🔄 vc-relax FM (was NM) | Check final E and lattice constant |
| Cr | ✅ | 🔄 vc-relax AFM (was NM) | Check final E and magnetic moment |
| Mn | ✅ | ✅ FCC, magnetic | Done |
| V | ⚠️ No ! line | ❌ NM bulk, E_coh wrong | Fix atom or bulk |
| Mo | ✅ but SP | ❌ NM bulk, E_coh wrong | Fix atom or bulk |
| N | ✅ | ✅ N₂ molecule | Done |
| C | ✅ | ✅ Graphite (no vdW) | Done |
