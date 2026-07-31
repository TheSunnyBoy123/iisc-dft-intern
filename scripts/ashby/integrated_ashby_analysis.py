import pandas as pd
import numpy as np
import matplotlib.pyplot as plt
from mpl_toolkits.mplot3d import Axes3D
import re

# ==========================================================
# Matrix bulk moduli (GPa)
# ==========================================================
Bulk_modulus = {
    "ferrite": 170.0,
    "austenite": 180.0,
}

# ==========================================================
# Database
# Compound,Type,Structure,B,G,E,nu,Pugh,Hv,AU,Ecoh,Ef,d_Fer,d_Aus
# ==========================================================

data = [
["Mn4N","Nitride","Cubic",242.80,105.47,276.92,0.312,2.30,8.50,0.01,5.60,-0.46,0.333,0.102],
["MnN","Nitride","Tetragonal",387.12,127.93,340.20,0.330,3.03,6.35,0.28,6.99,-0.64,0.027,0.163],
["Mn3N2","Nitride","Tetragonal",330.12,125.70,332.48,0.322,2.63,7.93,0.42,6.48,-0.54,0.065,0.049],
["Mn2N","Nitride","Orthorhombic",197.49,123.16,305.72,0.241,1.60,16.04,0.70,6.37,-0.70,0.206,0.153],
["FeN","Nitride","Cubic",439.30,72.00,204.80,0.422,6.10,-0.06,1.08,8.91,-0.48,0.011,0.079],
["Fe2N","Nitride","Orthorhombic",330.60,67.50,189.70,0.404,4.90,0.66,1.72,8.75,-0.27,0.077,0.142],
["Fe3N","Nitride","Hexagonal",192.70,40.00,112.30,0.403,4.81,-0.25,0.69,8.81,-0.31,0.257,0.042],
["MoN","Nitride","Hexagonal",407.17,283.47,678.61,0.197,1.44,31.34,0.08,8.42,-1.15,0.405,0.044],
["Mo2N","Nitride","Tetragonal",337.16,161.56,416.68,0.290,2.09,13.56,0.49,8.00,-1.09,0.190,0.063],
["CrN","Nitride","Cubic",224.20,100.04,261.14,0.305,2.24,8.51,0.89,7.20,-0.60,0.313,0.254],
["V8N","Nitride","Tetragonal",193.22,50.45,137.17,0.359,3.83,1.12,0.21,6.58,-1.37,0.239,0.247],
["Mn5C2","Carbide","Monoclinic",344.31,126.94,334.83,0.319,2.71,7.57,0.57,6.42,-2.06,0.295,0.465],
["Mn3C","Carbide","Orthorhombic",295.17,189.95,469.21,0.235,1.55,22.71,0.18,6.17,-1.80,0.231,0.135],
["Mn6C","Carbide","Cubic",215.24,101.36,262.82,0.296,2.12,9.35,0.06,5.46,-1.11,0.491,0.204],
["Fe2C","Carbide","Orthorhombic",182.70,36.30,102.10,0.407,5.04,-0.53,11.91,9.12,-1.95,0.065,0.048],
["Fe3CO","Carbide","Orthorhombic",298.10,73.60,204.00,0.386,4.05,1.81,1.56,9.08,-1.56,0.332,0.030],
["Fe3CH","Carbide","Hexagonal",319.10,149.50,388.20,0.297,2.13,12.41,0.20,8.81,-1.29,0.004,0.098],
["Fe5C2","Carbide","Monoclinic",297.10,97.00,262.30,0.353,3.06,4.84,0.79,9.12,-1.75,0.215,0.240],
["MoC","Carbide","Hexagonal",313.16,240.50,572.92,0.191,1.30,33.15,0.04,8.85,-3.55,0.006,0.080],
["Mo2C","Carbide","Orthorhombic",292.09,137.14,357.05,0.302,2.13,11.69,0.17,8.38,-2.79,0.144,0.099],
["Cr23C6","Carbide","Cubic",320.63,163.01,418.93,0.285,1.97,14.84,0.01,6.06,-1.31,0.510,0.383],
["Cr3C2","Carbide","Orthorhombic",348.04,192.07,489.25,0.274,1.81,18.62,0.15,7.13,-2.46,0.341,0.025],
["Cr3C","Carbide","Orthorhombic",350.11,188.17,481.34,0.279,1.86,17.71,0.15,6.38,-1.65,0.157,0.164],
["V2CO","Carbide","Orthorhombic",269.10,36.06,102.16,0.416,7.46,-1.45,16.72,7.86,-3.18,0.130,0.075],
["V2CT","Carbide","Trigonal",271.84,163.58,409.62,0.252,1.66,18.78,0.02,7.86,-3.18,0.052,0.048],
["V8C7","Carbide","Cubic",208.00,212.63,480.61,0.130,0.98,44.20,0.18,8.45,-3.82,0.066,0.120],
["V6C5","Carbide","Trigonal",394.50,126.00,341.60,0.340,2.99,5.90,2.68,7.24,-3.90,0.084,0.101],
]

columns=["Compound","Type","Structure","B","G","E","nu","Pugh","Hv","AU","Ecoh","Ef","d_Fer","d_Aus"]

df=pd.DataFrame(data,columns=columns)

df["Bmis_Fer"]=100*np.abs(df["B"]-Bulk_modulus["ferrite"])/Bulk_modulus["ferrite"]
df["Bmis_Aus"]=100*np.abs(df["B"]-Bulk_modulus["austenite"])/Bulk_modulus["austenite"]

TYPE_COLORS={"Nitride":"#1f77b4","Carbide":"#d62728"}
STRUCTURE_MARKERS={"Cubic":"o","Tetragonal":"s","Orthorhombic":"^","Hexagonal":"D","Trigonal":"P","Monoclinic":"X"}


def format_label(name):
    m=re.match(r"^(.*C)([OT])$",name)
    if m:
        b,t=m.groups()
        return rf"${b}^{{{t}}}$"
    return name


def autocrop(path, pad=20):
    from PIL import Image
    im = Image.open(path).convert("RGB")
    arr = np.array(im.convert("L"))
    mask = arr < 250
    rows = np.where(mask.any(axis=1))[0]
    cols = np.where(mask.any(axis=0))[0]
    if rows.size == 0 or cols.size == 0:
        return
    top, bottom = max(rows.min() - pad, 0), min(rows.max() + pad, arr.shape[0])
    left, right = max(cols.min() - pad, 0), min(cols.max() + pad, arr.shape[1])
    im.crop((left, top, right, bottom)).save(path)


def ashby_plot_3d(bulk, lattice, ecoh, title, outfile):
    fig = plt.figure(figsize=(11, 8.5))
    ax = fig.add_axes(
        [0.03, 0.07, 0.72, 0.86],
        projection="3d"
    )

    for _, r in df.iterrows():
        if pd.isna(r[bulk]) or pd.isna(r[lattice]) or pd.isna(r[ecoh]):
            continue

        ax.scatter(
            r[bulk],
            r[lattice],
            r[ecoh],
            s=140,
            marker=STRUCTURE_MARKERS[r["Structure"]],
            c=TYPE_COLORS[r["Type"]],
            edgecolors="black",
            linewidths=0.8,
            depthshade=False
        )

        ax.text(
            r[bulk],
            r[lattice],
            r[ecoh] + 0.05,
            format_label(r["Compound"]),
            fontsize=7.5,
            ha="left",
            va="bottom",
            bbox=dict(boxstyle="round,pad=0.1", fc="white", ec="none", alpha=0.65)
        )

    ax.set_xlabel("Bulk modulus mismatch (%)", fontsize=12, labelpad=14)
    ax.set_ylabel("Lattice mismatch (%)", fontsize=12, labelpad=14)

    ax.zaxis.set_rotate_label(False)
    ax.set_zlabel("Cohesive energy (eV/atom)", fontsize=12, labelpad=20, rotation=90)
    ax.tick_params(axis='z', pad=6)
    ax.tick_params(axis='x', pad=2)
    ax.tick_params(axis='y', pad=2)

    ax.set_title(title, fontsize=15, pad=12)

    ax.view_init(elev=28, azim=-60)
    ax.set_box_aspect((1.25, 1.0, 1.0))

    fig.savefig(outfile, dpi=600, facecolor="white")
    plt.close(fig)

    autocrop(outfile, pad=25)


def topsis(df, criteria, weights, benefit, name):
    X = df[criteria].copy()
    valid = ~X.isna().any(axis=1)
    X = X.loc[valid]
    compounds = df.loc[valid, "Compound"]

    X = X.to_numpy(dtype=float)
    X = X / np.sqrt((X**2).sum(axis=0))

    weights = np.asarray(weights)
    weights = weights / weights.sum()

    X *= weights

    ideal_best = np.zeros(len(criteria))
    ideal_worst = np.zeros(len(criteria))

    for i in range(len(criteria)):
        if benefit[i]:
            ideal_best[i] = X[:, i].max()
            ideal_worst[i] = X[:, i].min()
        else:
            ideal_best[i] = X[:, i].min()
            ideal_worst[i] = X[:, i].max()

    d_plus = np.sqrt(((X - ideal_best)**2).sum(axis=1))
    d_minus = np.sqrt(((X - ideal_worst)**2).sum(axis=1))

    score = d_minus / (d_plus + d_minus)

    ranking = pd.DataFrame({
        "Compound": compounds.values,
        f"{name}_TOPSIS": score
    })

    ranking = ranking.sort_values(
        f"{name}_TOPSIS",
        ascending=False
    ).reset_index(drop=True)

    ranking["Rank"] = np.arange(1, len(ranking)+1)

    return ranking


def plot_topsis(rank_df, score_col, title, filename):
    rank_df = rank_df.sort_values(score_col)

    formatted_labels = [format_label(c) for c in rank_df["Compound"]]

    plt.figure(figsize=(8, 6))

    bars = plt.barh(
        range(len(rank_df)),
        rank_df[score_col]
    )

    plt.yticks(range(len(rank_df)), formatted_labels, fontsize=10)

    plt.xlabel("TOPSIS Score", fontsize=12)
    plt.title(title, fontsize=14)

    plt.tight_layout()
    plt.savefig(filename, dpi=600)
    plt.show()


# ==========================================================
# Generate 3D Ashby plots
# ==========================================================

ashby_plot_3d(
    "Bmis_Fer",
    "d_Fer",
    "Ecoh",
    "Ferrite Matrix",
    "Ashby3D_Ferrite.png",
)

ashby_plot_3d(
    "Bmis_Aus",
    "d_Aus",
    "Ecoh",
    "Austenite Matrix",
    "Ashby3D_Austenite.png",
)

# ==========================================================
# TOPSIS analysis
# ==========================================================

ferrite_rank = topsis(
    df,
    criteria=[
        "Ecoh",
        "Bmis_Fer",
        "d_Fer",
        "Ef"
    ],
    weights=[
        0.30,
        0.25,
        0.25,
        0.20,
    ],
    benefit=[
        True,
        True,
        True,
        False,
    ],
    name="Ferrite"
)

print("Ferrite matrix TOPSIS ranking:")
print(ferrite_rank)

austenite_rank = topsis(
    df,
    criteria=[
        "Ecoh",
        "Bmis_Aus",
        "d_Aus",
        "Ef"
    ],
    weights=[
        0.30,
        0.25,
        0.25,
        0.20,
    ],
    benefit=[
        True,
        True,
        True,
        False,
    ],
    name="Austenite"
)

print("\nAustenite matrix TOPSIS ranking:")
print(austenite_rank)

# ==========================================================
# TOPSIS bar charts with formatted labels
# ==========================================================

plot_topsis(
    ferrite_rank,
    "Ferrite_TOPSIS",
    "Ferrite Strengthening Ranking",
    "Ferrite_TOPSIS.png"
)

plot_topsis(
    austenite_rank,
    "Austenite_TOPSIS",
    "Austenite Strengthening Ranking",
    "Austenite_TOPSIS.png"
)
