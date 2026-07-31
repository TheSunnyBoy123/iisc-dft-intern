"""
generate_plots.py
Generates all figures required by dft_results_presentation.tex
Run: python generate_plots.py
Output: PNG files in the current directory (or specify --outdir)
"""

import argparse
import numpy as np
import matplotlib
matplotlib.use("Agg")
import matplotlib.pyplot as plt
import matplotlib.patches as mpatches
from matplotlib.colors import LinearSegmentedColormap
import os

# ── CLI ──────────────────────────────────────────────────────────────────────
parser = argparse.ArgumentParser()
parser.add_argument("--outdir", default=".", help="Output directory for PNGs")
parser.add_argument("--dpi",    default=200, type=int)
args = parser.parse_args()
os.makedirs(args.outdir, exist_ok=True)

def savefig(name):
    path = os.path.join(args.outdir, name)
    plt.savefig(path, dpi=args.dpi, bbox_inches="tight")
    plt.close()
    print(f"  Saved: {path}")

# ── Shared style ─────────────────────────────────────────────────────────────
NAVY   = "#1B3A6B"
TEAL   = "#028090"
CORAL  = "#E05A4E"
GOLD   = "#E8A838"
SAGE   = "#6B9E8C"
LGRAY  = "#E8EDF2"
DGRAY  = "#4A5568"

plt.rcParams.update({
    "font.family":      "DejaVu Sans",
    "axes.spines.top":  False,
    "axes.spines.right":False,
    "axes.grid":        True,
    "grid.color":       LGRAY,
    "grid.linewidth":   0.7,
    "axes.labelsize":   10,
    "xtick.labelsize":  9,
    "ytick.labelsize":  9,
    "axes.titlesize":   11,
    "axes.titleweight": "bold",
})

# ── Data ─────────────────────────────────────────────────────────────────────
compounds = {
    "MoN": {
        "color": NAVY,
        "cij": {"C11":714.3, "C12":192.3, "C13":256.7,
                "C33":849.8, "C44":320.6, "C66":260.9},
        "B0": 420.1,
    },
    "MoC": {
        "color": TEAL,
        "cij": {"C11":661.9, "C12":221.2, "C13":181.7,
                "C33":901.2, "C44":275.2, "C66":220.4},
        "B0": 380.3,
    },
    r"Mo$_2$C": {
        "color": SAGE,
        "cij": {"C11":496.9, "C12":247.6, "C13":238.3,
                "C22":549.8, "C23":175.6, "C33":535.4,
                "C44":177.0, "C55":213.7, "C66":225.4},
        "B0": 322.8,
    },
    r"Mo$_2$N": {
        "color": GOLD,
        "cij": {"C11":662.9, "C12":136.0, "C13":212.5,
                "C33":586.6, "C44":116.9, "C66":161.1},
        "B0": 293.9,
    },
    "CrN": {
        "color": CORAL,
        "cij": {"C11":442.96, "C12":114.82, "C44":71.04},
        "B0": 224.2,
    },
}

# ── Helper: single-compound elastic bar ──────────────────────────────────────
def elastic_bar(name, cij_dict, color, filename):
    labels = list(cij_dict.keys())
    values = list(cij_dict.values())
    x = np.arange(len(labels))

    fig, ax = plt.subplots(figsize=(6, 3.4))
    bars = ax.bar(x, values, color=color, width=0.55, zorder=3,
                  edgecolor="white", linewidth=0.8)

    # value labels on top
    for bar, val in zip(bars, values):
        ax.text(bar.get_x() + bar.get_width()/2, bar.get_height() + 8,
                f"{val:.0f}", ha="center", va="bottom", fontsize=8, color=DGRAY)

    ax.set_xticks(x)
    ax.set_xticklabels(labels, fontsize=9)
    ax.set_ylabel("GPa")
    ax.set_title(f"{name}  —  Elastic Constants $C_{{ij}}$")
    ax.set_ylim(0, max(values) * 1.18)
    ax.yaxis.grid(True, zorder=0)
    ax.set_axisbelow(True)
    plt.tight_layout()
    savefig(filename)

# ── 1–5: Per-compound elastic constant bar charts ────────────────────────────
print("Generating per-compound elastic bar charts …")

elastic_bar("MoN",    compounds["MoN"]["cij"],          NAVY,  "mon_elastic_bar.png")
elastic_bar("MoC",    compounds["MoC"]["cij"],          TEAL,  "moc_elastic_bar.png")
elastic_bar("Mo₂N",   compounds[r"Mo$_2$N"]["cij"],     GOLD,  "mo2n_elastic_bar.png")
elastic_bar("Mo₂C",   compounds[r"Mo$_2$C"]["cij"],     SAGE,  "mo2c_elastic_bar.png")
elastic_bar("CrN",    compounds["CrN"]["cij"],          CORAL, "crn_elastic_bar.png")

# ── 6: Bulk modulus comparison (horizontal bar) ───────────────────────────────
print("Generating B0 comparison bar …")

b0_names  = ["MoN", "MoC", "Mo₂C", "Mo₂N", "CrN"]
b0_values = [420.1, 380.3, 322.8, 293.9, 224.2]
b0_colors = [NAVY, TEAL, SAGE, GOLD, CORAL]

fig, ax = plt.subplots(figsize=(6, 3.4))
y = np.arange(len(b0_names))
bars = ax.barh(y, b0_values, color=b0_colors, height=0.55,
               edgecolor="white", linewidth=0.8, zorder=3)

for bar, val in zip(bars, b0_values):
    ax.text(bar.get_width() + 5, bar.get_y() + bar.get_height()/2,
            f"{val:.1f} GPa", va="center", fontsize=9, color=DGRAY)

ax.set_yticks(y)
ax.set_yticklabels(b0_names, fontsize=10)
ax.set_xlabel("$B_0$ (GPa)")
ax.set_title("Bulk Modulus $B_0$ — All Compounds")
ax.set_xlim(0, 520)
ax.xaxis.grid(True, zorder=0)
ax.set_axisbelow(True)
plt.tight_layout()
savefig("b0_comparison_bar.png")

# ── 7: Cij heatmap ────────────────────────────────────────────────────────────
print("Generating Cij heatmap …")

all_labels = ["C11","C12","C13","C22","C23","C33","C44","C55","C66"]
row_names  = ["MoN", "MoC", "Mo₂N", "Mo₂C", "CrN"]
row_keys   = ["MoN", "MoC", r"Mo$_2$N", r"Mo$_2$C", "CrN"]

matrix = np.full((len(row_names), len(all_labels)), np.nan)
for i, key in enumerate(row_keys):
    for j, lbl in enumerate(all_labels):
        val = compounds[key]["cij"].get(lbl, np.nan)
        matrix[i, j] = val

# custom colormap: white → navy
cmap_base = LinearSegmentedColormap.from_list(
    "navy_white", ["#FFFFFF", "#C8D8F0", TEAL, NAVY], N=256)

fig, ax = plt.subplots(figsize=(8, 3.2))
masked = np.ma.masked_invalid(matrix)
im = ax.imshow(masked, cmap=cmap_base, aspect="auto", vmin=0, vmax=950)

# grey out NaN cells
nan_cmap = matplotlib.colors.ListedColormap(["#D0D0D0"])
nan_mask = np.isnan(matrix).astype(float)
nan_mask[nan_mask == 0] = np.nan
ax.imshow(nan_mask, cmap=nan_cmap, aspect="auto")

# value annotations
for i in range(matrix.shape[0]):
    for j in range(matrix.shape[1]):
        if not np.isnan(matrix[i, j]):
            txt_color = "white" if matrix[i, j] > 500 else DGRAY
            ax.text(j, i, f"{matrix[i,j]:.0f}",
                    ha="center", va="center", fontsize=7.5,
                    color=txt_color, fontweight="bold")
        else:
            ax.text(j, i, "—", ha="center", va="center",
                    fontsize=8, color="#AAAAAA")

ax.set_xticks(range(len(all_labels)))
ax.set_xticklabels(["$"+l+"$" for l in all_labels], fontsize=9)
ax.set_yticks(range(len(row_names)))
ax.set_yticklabels(row_names, fontsize=10)
ax.set_title("Elastic Constants $C_{ij}$ (GPa) — All Compounds", pad=10)

cbar = fig.colorbar(im, ax=ax, fraction=0.025, pad=0.02)
cbar.set_label("GPa", fontsize=9)
plt.tight_layout()
savefig("cij_heatmap.png")

# ── 8: Volume deviation bar ───────────────────────────────────────────────────
print("Generating volume deviation bar …")

dev_names  = ["MoN", "MoC", "Mo₂N", "Mo₂C", "CrN"]
dev_values = [0.00, -1.83, -1.69, -1.77, -8.36]

fig, ax = plt.subplots(figsize=(6, 3.4))
x = np.arange(len(dev_names))
bar_colors = [TEAL if v >= 0 else CORAL for v in dev_values]
bars = ax.bar(x, dev_values, color=bar_colors, width=0.55,
              edgecolor="white", linewidth=0.8, zorder=3)

for bar, val in zip(bars, dev_values):
    ypos = val - 0.25 if val < 0 else val + 0.1
    ax.text(bar.get_x() + bar.get_width()/2, ypos,
            f"{val:.2f}%", ha="center",
            va="top" if val < 0 else "bottom",
            fontsize=9, color=DGRAY)

ax.axhline(0, color=DGRAY, linewidth=0.9, zorder=4)
ax.set_xticks(x)
ax.set_xticklabels(dev_names, fontsize=10)
ax.set_ylabel(r"$\Delta V / V_{\rm ref}$ (%)")
ax.set_title("Unit-Cell Volume Deviation vs Materials Project")
ax.set_ylim(-10.5, 2.0)
ax.yaxis.grid(True, zorder=0)
ax.set_axisbelow(True)

pos_patch = mpatches.Patch(color=TEAL,  label="Overestimate")
neg_patch = mpatches.Patch(color=CORAL, label="Underestimate")
ax.legend(handles=[pos_patch, neg_patch], fontsize=8, framealpha=0.7)

plt.tight_layout()
savefig("volume_deviation_bar.png")

print("\nAll 8 plots generated successfully.")
