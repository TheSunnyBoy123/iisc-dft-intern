
import pandas as pd
import numpy as np
import matplotlib.pyplot as plt
from mpl_toolkits.mplot3d import Axes3D
import re

try:
    from adjustText import adjust_text
    HAS_ADJUST_TEXT = True
except ImportError:
    HAS_ADJUST_TEXT = False
    print("Tip: pip install adjustText")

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
["MoN","Nitride","Hexagonal",407.17,283.47,678.61,0.197,1.44,31.34,0.08,8.42,-1.15,0.405,0.044],
["Mo2N","Nitride","Tetragonal",337.16,161.56,416.68,0.290,2.09,13.56,0.49,8.00,-1.09,0.190,0.063],
["CrN","Nitride","Cubic",224.20,100.04,261.14,0.305,2.24,8.51,0.89,7.20,-0.60,0.313,0.254],
["V8N","Nitride","Tetragonal",193.22,50.45,137.17,0.359,3.83,1.12,0.21,6.58,-1.37,0.239,0.247],
["Mn5C2","Carbide","Monoclinic",344.31,126.94,334.83,0.319,2.71,7.57,0.57,6.42,-2.06,0.295,0.465],
["Mn3C","Carbide","Orthorhombic",295.17,189.95,469.21,0.235,1.55,22.71,0.18,6.17,-1.80,np.nan,np.nan],
["MoC","Carbide","Hexagonal",313.16,240.50,572.92,0.191,1.30,33.15,0.04,8.85,-3.55,0.006,0.080],
["Mo2C","Carbide","Orthorhombic",292.09,137.14,357.05,0.302,2.13,11.69,0.17,8.38,-2.79,0.144,0.099],
["Cr23C6","Carbide","Cubic",320.63,163.01,418.93,0.285,1.97,14.84,0.01,6.06,-1.31,0.510,0.383],
["Cr3C2","Carbide","Orthorhombic",348.04,192.07,489.25,0.274,1.81,18.62,0.15,7.13,-2.46,0.341,0.025],
["Cr3C","Carbide","Orthorhombic",350.11,188.17,481.34,0.279,1.86,17.71,0.15,6.38,-1.65,0.157,0.164],
["V2CO","Carbide","Orthorhombic",269.10,36.06,102.16,0.416,7.46,-1.45,16.72,7.86,-3.18,0.130,0.075],
["V2CT","Carbide","Trigonal",271.84,163.58,409.62,0.252,1.66,18.78,0.02,7.86,-3.18,0.052,0.048],
["V8C7","Carbide","Cubic",208.00,212.63,480.61,0.130,0.98,44.20,0.18,8.45,-3.82,0.066,0.120],
["V6C5","Carbide","Trigonal",394.50,126.00,341.60,0.340,2.99,5.90,2.68,np.nan,np.nan,0.084,0.101],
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

def ashby_plot_3d(bulk,lattice,ecoh,title,outfile):
    fig=plt.figure(figsize=(11,9))
    ax=fig.add_subplot(111,projection="3d")

    for _,r in df.iterrows():
        if pd.isna(r[bulk]) or pd.isna(r[lattice]) or pd.isna(r[ecoh]):
            continue

        ax.scatter(
            r[bulk],r[lattice],r[ecoh],
            s=180,
            marker=STRUCTURE_MARKERS[r["Structure"]],
            c=TYPE_COLORS[r["Type"]],
            edgecolors="black"
        )

        ax.text(
            r[bulk],r[lattice],r[ecoh],
            format_label(r["Compound"]),
            fontsize=9
        )

    ax.set_xlabel("Bulk modulus mismatch (%)",fontsize=13)
    ax.set_ylabel("Lattice mismatch (%)",fontsize=13)
    ax.set_zlabel("Cohesive energy (eV/atom)",fontsize=13)
    ax.set_title(title,fontsize=15)

    ax.view_init(elev=28,azim=-60)

    plt.tight_layout()
    plt.savefig(outfile,dpi=600,bbox_inches="tight")
    plt.show()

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
