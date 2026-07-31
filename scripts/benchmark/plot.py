import pandas as pd
import matplotlib.pyplot as plt
import numpy as np

# ============================================================
# COMBINED BENCHMARK DATA
# ============================================================

data = {
    "MPI": [
        1,
        4, 8, 16, 16, 16, 8, 16, 8,
        8, 4, 2, 4, 2, 16
    ],

    "OMP": [
        1,
        1, 1, 1, 1, 1, 2, 2, 4,
        2, 4, 8, 4, 8, 1
    ],

    "NK": [
        1,
        1, 1, 1, 2, 4, 2, 2, 2,
        1, 1, 1, 2, 2, 8
    ],

    "TIME": [
        2009,
        1086, 646, 426, 338, 310, 571, 333, 576,
        381, 638, 1146, 584, 1036, 191
    ]
}

df = pd.DataFrame(data)

# ============================================================
# Remove Duplicate Configurations
# Keep Best Timing if Duplicate Exists
# ============================================================

df = (
    df.groupby(["MPI", "OMP", "NK"], as_index=False)
    .agg({"TIME": "min"})
)

# ============================================================
# Derived Quantities
# ============================================================

df["TOTAL_CORES"] = df["MPI"] * df["OMP"]

df["LABEL"] = (
    df["MPI"].astype(str) + " MPI × " +
    df["OMP"].astype(str) + " OMP | NK=" +
    df["NK"].astype(str)
)

# ============================================================
# Baseline
# ============================================================

baseline = df.loc[
    (df["MPI"] == 1) &
    (df["OMP"] == 1) &
    (df["NK"] == 1)
].iloc[0]

baseline_time = baseline["TIME"]
baseline_cores = baseline["TOTAL_CORES"]

# ============================================================
# Speedup & Efficiency
# ============================================================

df["SPEEDUP"] = baseline_time / df["TIME"]

df["EFFICIENCY"] = (
    df["SPEEDUP"] /
    (df["TOTAL_CORES"] / baseline_cores)
)

# ============================================================
# Sort Data
# ============================================================

df = df.sort_values(
    by=["NK", "TOTAL_CORES", "OMP"]
)

# ============================================================
# Print Summary
# ============================================================

print("\n================================================")
print("COMBINED QE BENCHMARK SUMMARY")
print("================================================\n")

print(df.to_string(index=False))

# ============================================================
# Plot Style
# ============================================================

plt.rcParams.update({
    "font.size": 13,
    "axes.grid": True,
    "grid.alpha": 0.35,
    "lines.linewidth": 2
})

# ============================================================
# Figure 1 : Configuration Comparison
# ============================================================

plt.figure(figsize=(14,6))

bars = plt.bar(
    df["LABEL"],
    df["TIME"]
)

# Highlight best configuration
best = df.loc[df["TIME"].idxmin()]
best_idx = list(df.index).index(best.name)

bars[best_idx].set_hatch('//')

# Annotate bars
for i, val in enumerate(df["TIME"]):

    plt.text(
        i,
        val + 20,
        str(val),
        ha='center',
        rotation=90,
        fontsize=9
    )

plt.ylabel("Wall Time (s)")
plt.title("QE Benchmark: Configuration Comparison")
plt.xticks(rotation=30, ha='right')

plt.tight_layout()
plt.savefig("configuration_comparison.png", dpi=300)

# ============================================================
# Figure 2 : Strong Scaling
# ============================================================

plt.figure(figsize=(9,6))

for nk in sorted(df["NK"].unique()):

    subset = (
        df[df["NK"] == nk]
        .sort_values("TOTAL_CORES")
    )

    plt.plot(
        subset["TOTAL_CORES"],
        subset["TIME"],
        marker='o',
        label=f'NK = {nk}'
    )

plt.scatter(
    best["TOTAL_CORES"],
    best["TIME"],
    s=140,
    zorder=5
)

plt.annotate(
    f'Best\n{best["LABEL"]}',
    (best["TOTAL_CORES"], best["TIME"]),
    textcoords="offset points",
    xytext=(10,-20)
)

plt.xlabel("Total Cores")
plt.ylabel("Wall Time (s)")
plt.title("QE Strong Scaling Benchmark")

plt.legend()

plt.tight_layout()
plt.savefig("strong_scaling.png", dpi=300)

# ============================================================
# Figure 3 : Parallel Speedup
# ============================================================

plt.figure(figsize=(9,6))

for nk in sorted(df["NK"].unique()):

    subset = (
        df[df["NK"] == nk]
        .sort_values("TOTAL_CORES")
    )

    plt.plot(
        subset["TOTAL_CORES"],
        subset["SPEEDUP"],
        marker='o',
        label=f'NK = {nk}'
    )

# Ideal scaling line
ideal_x = np.linspace(
    baseline_cores,
    df["TOTAL_CORES"].max(),
    100
)

ideal_y = ideal_x / baseline_cores

plt.plot(
    ideal_x,
    ideal_y,
    linestyle='--',
    linewidth=2,
    label='Ideal Scaling'
)

plt.xlabel("Total Cores")
plt.ylabel("Speedup")
plt.title("QE Parallel Speedup")

plt.legend()

plt.tight_layout()
plt.savefig("speedup.png", dpi=300)

# ============================================================
# Figure 4 : Parallel Efficiency
# ============================================================

plt.figure(figsize=(9,6))

for nk in sorted(df["NK"].unique()):

    subset = (
        df[df["NK"] == nk]
        .sort_values("TOTAL_CORES")
    )

    plt.plot(
        subset["TOTAL_CORES"],
        subset["EFFICIENCY"],
        marker='o',
        label=f'NK = {nk}'
    )

plt.axhline(
    1.0,
    linestyle='--',
    linewidth=1
)

plt.xlabel("Total Cores")
plt.ylabel("Parallel Efficiency")
plt.title("QE Parallel Efficiency")

plt.legend()

plt.tight_layout()
plt.savefig("efficiency.png", dpi=300)

# ============================================================
# Figure 5 : OpenMP Scaling at Fixed 16 Cores
# ============================================================

fixed16 = df[df["TOTAL_CORES"] == 16]

plt.figure(figsize=(8,6))

plt.plot(
    fixed16["OMP"],
    fixed16["TIME"],
    marker='o'
)

for _, row in fixed16.iterrows():

    plt.annotate(
        f'MPI={row["MPI"]}, NK={row["NK"]}',
        (row["OMP"], row["TIME"]),
        textcoords="offset points",
        xytext=(5,5),
        fontsize=10
    )

plt.xlabel("OMP Threads")
plt.ylabel("Wall Time (s)")
plt.title("Effect of OpenMP at Fixed 16 Cores")

plt.tight_layout()
plt.savefig("omp_scaling.png", dpi=300)

# ============================================================
# Figure 6 : NK Scaling at Fixed 16 Cores
# ============================================================

fixed16 = fixed16.sort_values("NK")

plt.figure(figsize=(8,6))

plt.plot(
    fixed16["NK"],
    fixed16["TIME"],
    marker='o'
)

for _, row in fixed16.iterrows():

    plt.annotate(
        f'{row["MPI"]}MPI×{row["OMP"]}OMP',
        (row["NK"], row["TIME"]),
        textcoords="offset points",
        xytext=(5,5),
        fontsize=10
    )

plt.xlabel("NK")
plt.ylabel("Wall Time (s)")
plt.title("Effect of K-Point Parallelization at 16 Cores")

plt.tight_layout()
plt.savefig("nk_scaling.png", dpi=300)

# ============================================================
# Final Summary
# ============================================================

print("\n================================================")
print("BEST CONFIGURATION")
print("================================================\n")

print(best[[
    "MPI",
    "OMP",
    "NK",
    "TOTAL_CORES",
    "TIME"
]])

print("\n================================================")
print("PLOTS GENERATED")
print("================================================")
print(" - configuration_comparison.png")
print(" - strong_scaling.png")
print(" - speedup.png")
print(" - efficiency.png")
print(" - omp_scaling.png")
print(" - nk_scaling.png")