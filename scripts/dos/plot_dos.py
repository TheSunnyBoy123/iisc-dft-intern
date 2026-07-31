import numpy as np
import matplotlib
matplotlib.use("Agg")
import matplotlib.pyplot as plt
import os

plt.rcParams.update({
    "font.family": "DejaVu Sans",
    "axes.spines.top": False,
    "axes.spines.right": False,
    "axes.grid": True,
    "grid.alpha": 0.3,
    "axes.labelsize": 12,
    "xtick.labelsize": 11,
    "ytick.labelsize": 11,
    "axes.titlesize": 13,
    "axes.titleweight": "bold",
    "figure.dpi": 150,
})

NAVY  = "#1B3A6B"
TEAL  = "#028090"
CORAL = "#E05A4E"
GOLD  = "#E8A838"
SAGE  = "#6B9E8C"


def read_total_dos(filepath):
    data = np.loadtxt(filepath)
    energy = data[:, 0]
    dos = data[:, 1]
    return energy, dos


def read_pdos(filepath):
    data = np.loadtxt(filepath)
    energy = data[:, 0]
    pdos = data[:, 1]
    return energy, pdos


def read_projwfc_atom_files(prefix, outdir="."):
    files = sorted([f for f in os.listdir(outdir) if f.startswith(prefix) and f.endswith(".pdos_atm#")])
    data = {}
    for f in files:
        path = os.path.join(outdir, f)
        d = np.loadtxt(path)
        energy = d[:, 0]
        cols = d.shape[1]
        summed = np.sum(d[:, 1:cols], axis=1) if cols > 2 else d[:, 1]
        label = f.replace(".pdos_atm#", " atm#").replace("_dos", "")
        data[label] = (energy, summed)
    return data


def find_projwfc_files(basedir, prefix):
    all_files = os.listdir(basedir)
    atom_files = sorted([f for f in all_files if f.startswith(prefix) and "pdos_atm#" in f])
    return atom_files


def sum_pdos_by_orbital(atom_files, basedir, orbital_l):
    energy_sum = None
    total = None
    for f in atom_files:
        path = os.path.join(basedir, f)
        d = np.loadtxt(path)
        if energy_sum is None:
            energy_sum = d[:, 0]
            total = np.zeros(len(energy_sum))

        if f.endswith(f"_dos.pdos_atm#{orbital_l}"):
            total += d[:, 1]
    return energy_sum, total


def read_pdos_ang(prefix, basedir, species, ang):
    all_atom_files = sorted([f for f in os.listdir(basedir)
                             if f.startswith(prefix) and "pdos_atm#" in f])
    summed = None
    energy = None
    for f in all_atom_files:
        path = os.path.join(basedir, f)
        d = np.loadtxt(path)
        if energy is None:
            energy = d[:, 0]
            summed = np.zeros(len(energy))
        atom_label = f.split("#")[0].rstrip("_")

        atom_species = atom_label.split("_")[-1]
        if atom_species != species:
            continue

        ang_idx = {"s": 1, "p": 2, "d": 3}.get(ang)
        if ang_idx is None:
            continue

        header_lines = []
        with open(path) as fh:
            for line in fh:
                if line.startswith("#"):
                    header_lines.append(line)
                else:
                    break

        if len(header_lines) >= 2:
            cols_line = header_lines[-1]
            parts = cols_line.split()
            col_map = {}
            col_idx = 1
            i = 0
            while i < len(parts):
                if parts[i] == "E":
                    col_map["E"] = 0
                    i += 1
                elif parts[i] == "ldos":
                    states = parts[i + 1]
                    i += 2
                    for ch in states:
                        col_map[f"l={col_idx-1}"] = col_idx
                        col_idx += 1
                elif parts[i] == "dos":
                    i += 1
                else:
                    i += 1

        try:
            ix = col_map.get(f"l={ang_idx-1}")
            if ix is not None:
                summed += d[:, ix]
        except (IndexError, KeyError, TypeError):
            pass

    return energy, summed


def load_projwfc_data(basedir, prefix):
    all_files = sorted([f for f in os.listdir(basedir)
                        if f.startswith(prefix) and "pdos_atm#" in f])
    if not all_files:
        return None

    atom_dos = {}
    for f in all_files:
        path = os.path.join(basedir, f)
        d = np.loadtxt(path)
        energy = d[:, 0]
        total_col = np.sum(d[:, 1:], axis=1) if d.shape[1] > 2 else d[:, 1]
        atom_dos[f] = (energy, total_col)

    return atom_dos


def species_from_filename(fname):
    try:
        return fname.split("(")[1].split(")")[0]
    except (IndexError, ValueError):
        return None


def ang_from_wfc_filename(fname):
    try:
        part = fname.split("_wfc#")[1]
        return part.split("(")[1].split(")")[0]
    except (IndexError, ValueError):
        return None


def orbital_decomposition(prefix, basedir, species, ang_momentum="d"):
    all_files = sorted([f for f in os.listdir(basedir)
                        if f.startswith(prefix) and "pdos_atm#" in f])

    if not all_files:
        return None, None

    has_wfc_format = any("_wfc#" in f for f in all_files)
    has_atom_sum_format = any(f.endswith("_dos") and "_wfc#" not in f for f in all_files)

    orbital_sum = None
    energy = None

    if has_wfc_format:
        for f in all_files:
            sp = species_from_filename(f)
            if sp != species:
                continue
            ang = ang_from_wfc_filename(f)
            if ang != ang_momentum:
                continue
            path = os.path.join(basedir, f)
            d = np.loadtxt(path)
            if energy is None:
                energy = d[:, 0]
                orbital_sum = np.zeros(len(energy))
            orbital_sum += d[:, 1]

    elif has_atom_sum_format:
        ang_order = {"s": 1, "p": 2, "d": 3, "f": 4}
        idx = ang_order.get(ang_momentum, 3)
        for f in all_files:
            sp = species_from_filename(f)
            if sp != species:
                continue
            path = os.path.join(basedir, f)
            d = np.loadtxt(path)
            if energy is None:
                energy = d[:, 0]
                orbital_sum = np.zeros(len(energy))
            if d.shape[1] > idx:
                orbital_sum += d[:, idx]
    else:
        return None, None

    if energy is None or orbital_sum is None:
        return None, None

    return energy, orbital_sum


def main():
    basedir_mon = "/localscratch/metshub/JYOTI/sunraj/MoN"
    basedir_moc = "/localscratch/metshub/JYOTI/sunraj/MoC"

    if not os.path.exists(basedir_mon) or not os.path.exists(basedir_moc):
        print(f"Data directories not found.")
        print(f"Expected: {basedir_mon} and {basedir_moc}")
        print("Run the DOS calculations first, or adjust the paths below.")
        basedir_mon = "."
        basedir_moc = "."

    results_dir = "figures"
    os.makedirs(results_dir, exist_ok=True)

    # ----- Load Total DOS -----
    dos_mon_file = os.path.join(basedir_mon, "MoN_dos.dos")
    dos_moc_file = os.path.join(basedir_moc, "MoC_dos.dos")

    if not (os.path.exists(dos_mon_file) and os.path.exists(dos_moc_file)):
        print(f"Total DOS files not found. Generating mock data for testing.")
        gen_mock_data(basedir_mon, basedir_moc)
        dos_mon_file = os.path.join(basedir_mon, "MoN_dos.dos")
        dos_moc_file = os.path.join(basedir_moc, "MoC_dos.dos")

    e_mon, dos_mon = read_total_dos(dos_mon_file)
    e_moc, dos_moc = read_total_dos(dos_moc_file)

    # ----- Find Fermi level -----
    fermi_mon_file = os.path.join(basedir_mon, "scf.out")
    fermi_moc_file = os.path.join(basedir_moc, "scf.out")

    ef_mon = find_fermi(fermi_mon_file, "MoN")
    ef_moc = find_fermi(fermi_moc_file, "MoC")

    print(f"Fermi levels: MoN = {ef_mon:.4f} eV, MoC = {ef_moc:.4f} eV")

    # ----- Shift to Ef = 0 -----
    e_mon_shifted = e_mon - ef_mon
    e_moc_shifted = e_moc - ef_moc

    # ----- 1. Total DOS comparison -----
    fig, ax = plt.subplots(figsize=(8, 5))
    ax.plot(e_mon_shifted, dos_mon, color=NAVY, linewidth=1.2, label="MoN")
    ax.plot(e_moc_shifted, dos_moc, color=TEAL, linewidth=1.2, label="MoC")
    ax.axvline(0, color="gray", linestyle="--", linewidth=0.8, alpha=0.7)
    ax.set_xlim(-15, 10)
    ax.set_xlabel("E - E$_F$ (eV)")
    ax.set_ylabel("DOS (states/eV/cell)")
    ax.set_title("Total DOS: MoN vs MoC")
    ax.legend(fontsize=11)
    plt.tight_layout()
    fig.savefig(os.path.join(results_dir, "total_dos_comparison.png"), dpi=150, bbox_inches="tight")
    plt.close()
    print("Saved total_dos_comparison.png")

    # ----- DOS at Fermi level -----
    def dos_at_ef(energy, dos):
        idx = np.argmin(np.abs(energy))
        return dos[idx]

    dos_ef_mon = dos_at_ef(e_mon_shifted, dos_mon)
    dos_ef_moc = dos_at_ef(e_moc_shifted, dos_moc)
    print(f"\nDOS at Ef: MoN = {dos_ef_mon:.3f}, MoC = {dos_ef_moc:.3f}")

    # ----- Valence band width -----
    def vb_width(energy, dos, threshold=0.05):
        max_dos = np.max(dos)
        thresh = threshold * max_dos
        occ = energy <= 0
        vb_region = dos[occ] > thresh
        if np.any(vb_region):
            vb_edges = energy[occ][vb_region]
            return vb_edges[-1] - vb_edges[0]
        return 0.0

    vbw_mon = vb_width(e_mon_shifted, dos_mon)
    vbw_moc = vb_width(e_moc_shifted, dos_moc)
    print(f"Valence band width: MoN = {vbw_mon:.2f} eV, MoC = {vbw_moc:.2f} eV")

    # ----- Band center of occupied states -----
    def band_center(energy, dos):
        occ = energy <= 0
        if not np.any(occ):
            return 0.0
        e_occ = energy[occ]
        d_occ = dos[occ]
        return np.trapezoid(e_occ * d_occ, e_occ) / np.trapezoid(d_occ, e_occ)

    bc_mon = band_center(e_mon_shifted, dos_mon)
    bc_moc = band_center(e_moc_shifted, dos_moc)
    print(f"Band center (occupied): MoN = {bc_mon:.2f} eV, MoC = {bc_moc:.2f} eV")

    # ----- 2. Partial DOS comparison -----
    pdos_mon = load_projwfc_data(basedir_mon, "MoN_dos")
    pdos_moc = load_projwfc_data(basedir_moc, "MoC_dos")

    if pdos_mon and pdos_moc:
        # Sum Mo-d per atom
        e_mo_d_mon, mo_d_mon = orbital_decomposition("MoN_dos", basedir_mon, "Mo", "d")
        e_n_p_mon, n_p_mon = orbital_decomposition("MoN_dos", basedir_mon, "N", "p")

        e_mo_d_moc, mo_d_moc = orbital_decomposition("MoC_dos", basedir_moc, "Mo", "d")
        e_c_p_moc, c_p_moc = orbital_decomposition("MoC_dos", basedir_moc, "C", "p")

        # per-atom normalization
        n_mo_mon = 8
        n_n_mon = 8
        n_mo_moc = 1
        n_c_moc = 1

        mo_d_mon /= n_mo_mon
        n_p_mon /= n_n_mon
        mo_d_moc /= n_mo_moc
        c_p_moc /= n_c_moc

        e_mo_d_mon_s = e_mo_d_mon - ef_mon
        e_n_p_mon_s = e_n_p_mon - ef_mon
        e_mo_d_moc_s = e_mo_d_moc - ef_moc
        e_c_p_moc_s = e_c_p_moc - ef_moc

        # ---- Mo-d + N/C-p on same plot per compound ----
        for label, comp_name, e_mo, dos_mo, e_x, dos_x, e_tot, dos_tot, color in [
            ("MoN", "MoN", e_mo_d_mon_s, mo_d_mon, e_n_p_mon_s, n_p_mon,
             e_mon_shifted, dos_mon, NAVY),
            ("MoC", "MoC", e_mo_d_moc_s, mo_d_moc, e_c_p_moc_s, c_p_moc,
             e_moc_shifted, dos_moc, TEAL),
        ]:
            fig, ax = plt.subplots(figsize=(8, 5))
            ax.fill_between(e_tot, dos_tot, alpha=0.15, color=color, label="Total DOS")
            ax.plot(e_mo, dos_mo, color=color, linewidth=1.5, label="Mo-d")
            ax.plot(e_x, dos_x, color=CORAL, linewidth=1.5, label=f"{'N' if comp_name=='MoN' else 'C'}-p")
            ax.axvline(0, color="gray", linestyle="--", linewidth=0.8, alpha=0.7)
            ax.set_xlim(-15, 10)
            ax.set_xlabel("E - E$_F$ (eV)")
            ax.set_ylabel("PDOS (states/eV/atom)")
            ax.set_title(f"{comp_name}: Partial DOS")
            ax.legend(fontsize=11)
            plt.tight_layout()
            fig.savefig(os.path.join(results_dir, f"pdos_{comp_name}.png"), dpi=150, bbox_inches="tight")
            plt.close()
            print(f"Saved pdos_{comp_name}.png")

        # ---- Mo-d comparison: MoN vs MoC ----
        fig, ax = plt.subplots(figsize=(8, 5))
        ax.plot(e_mo_d_mon_s, mo_d_mon, color=NAVY, linewidth=1.3, label="MoN: Mo-d")
        ax.plot(e_mo_d_moc_s, mo_d_moc, color=TEAL, linewidth=1.3, label="MoC: Mo-d")
        ax.axvline(0, color="gray", linestyle="--", linewidth=0.8, alpha=0.7)
        ax.set_xlim(-15, 10)
        ax.set_xlabel("E - E$_F$ (eV)")
        ax.set_ylabel("PDOS (states/eV/atom)")
        ax.set_title("Mo-d Projected DOS: MoN vs MoC")
        ax.legend(fontsize=11)
        plt.tight_layout()
        fig.savefig(os.path.join(results_dir, "mo_d_comparison.png"), dpi=150, bbox_inches="tight")
        plt.close()
        print("Saved mo_d_comparison.png")

        # ---- N-p vs C-p comparison ----
        fig, ax = plt.subplots(figsize=(8, 5))
        ax.plot(e_n_p_mon_s, n_p_mon, color=NAVY, linewidth=1.3, label="MoN: N-p")
        ax.plot(e_c_p_moc_s, c_p_moc, color=TEAL, linewidth=1.3, label="MoC: C-p")
        ax.axvline(0, color="gray", linestyle="--", linewidth=0.8, alpha=0.7)
        ax.set_xlim(-15, 10)
        ax.set_xlabel("E - E$_F$ (eV)")
        ax.set_ylabel("PDOS (states/eV/atom)")
        ax.set_title("N-p vs C-p Projected DOS")
        ax.legend(fontsize=11)
        plt.tight_layout()
        fig.savefig(os.path.join(results_dir, "np_cp_comparison.png"), dpi=150, bbox_inches="tight")
        plt.close()
        print("Saved np_cp_comparison.png")

        # ---- Overlay Mo-d + N-p + C-p all together ----
        fig, (ax1, ax2) = plt.subplots(1, 2, figsize=(14, 5), sharey=False)

        ax1.plot(e_mo_d_mon_s, mo_d_mon, color=NAVY, linewidth=1.5, label="Mo-d")
        ax1.fill_between(e_n_p_mon_s, n_p_mon, alpha=0.4, color=CORAL, label="N-p")
        ax1.axvline(0, color="gray", linestyle="--", linewidth=0.8, alpha=0.7)
        ax1.set_xlim(-15, 10)
        ax1.set_xlabel("E - E$_F$ (eV)")
        ax1.set_ylabel("PDOS (states/eV/atom)")
        ax1.set_title("MoN")
        ax1.legend(fontsize=10)

        ax2.plot(e_mo_d_moc_s, mo_d_moc, color=NAVY, linewidth=1.5, label="Mo-d")
        ax2.fill_between(e_c_p_moc_s, c_p_moc, alpha=0.4, color=GOLD, label="C-p")
        ax2.axvline(0, color="gray", linestyle="--", linewidth=0.8, alpha=0.7)
        ax2.set_xlim(-15, 10)
        ax2.set_xlabel("E - E$_F$ (eV)")
        ax2.set_title("MoC")
        ax2.legend(fontsize=10)

        plt.tight_layout()
        fig.savefig(os.path.join(results_dir, "pdos_comparison_panel.png"), dpi=150, bbox_inches="tight")
        plt.close()
        print("Saved pdos_comparison_panel.png")

        # ----- Quantitative measures -----
        # Overlap integral in occupied region
        def overlap_in_occupied(e_a, dos_a, e_b, dos_b):
            e_min = max(np.min(e_a), np.min(e_b))
            e_max = 0
            npts = 2000
            e_grid = np.linspace(e_min, e_max, npts)
            a_interp = np.interp(e_grid, e_a, dos_a)
            b_interp = np.interp(e_grid, e_b, dos_b)
            return np.trapezoid(np.minimum(a_interp, b_interp), e_grid)

        overlap_mon = overlap_in_occupied(e_mo_d_mon_s, mo_d_mon,
                                            e_n_p_mon_s, n_p_mon)
        overlap_moc = overlap_in_occupied(e_mo_d_moc_s, mo_d_moc,
                                            e_c_p_moc_s, c_p_moc)
        print(f"\nMo-d / X-p overlap in occupied region:")
        print(f"  MoN: {overlap_mon:.3f}")
        print(f"  MoC: {overlap_moc:.3f}")

        # Center of Mo-d occupied band
        def center_occ(e, dos):
            occ = e <= 0
            if not np.any(occ):
                return 0
            eo = e[occ]
            do_ = dos[occ]
            return np.trapezoid(eo * do_, eo) / np.trapezoid(do_, eo)

        c_mo_mon = center_occ(e_mo_d_mon_s, mo_d_mon)
        c_mo_moc = center_occ(e_mo_d_moc_s, mo_d_moc)
        c_x_mon = center_occ(e_n_p_mon_s, n_p_mon)
        c_x_moc = center_occ(e_c_p_moc_s, c_p_moc)

        print(f"\nOccupied band centers (below Ef):")
        print(f"  MoN: Mo-d = {c_mo_mon:.2f} eV, N-p = {c_x_mon:.2f} eV")
        print(f"  MoC: Mo-d = {c_mo_moc:.2f} eV, C-p = {c_x_moc:.2f} eV")

        # Antibonding occupation: DOS above Ef for Mo-d
        def dos_above(e, dos, window=(0, 5)):
            sel = (e >= window[0]) & (e <= window[1])
            return np.trapezoid(dos[sel], e[sel])

        antibond_mon = dos_above(e_mo_d_mon_s, mo_d_mon)
        antibond_moc = dos_above(e_mo_d_moc_s, mo_d_moc)
        print(f"\nAntibonding Mo-d occupation (0 to 5 eV above Ef):")
        print(f"  MoN: {antibond_mon:.3f}")
        print(f"  MoC: {antibond_moc:.3f}")

    # Print summary
    print("\n" + "="*60)
    print("DOS ANALYSIS SUMMARY")
    print("="*60)
    print(f"{'Quantity':<35} {'MoN':>10} {'MoC':>10}")
    print("-"*60)
    print(f"{'DOS at Ef (states/eV/cell)':<35} {dos_ef_mon:>10.3f} {dos_ef_moc:>10.3f}")
    print(f"{'Valence band width (eV)':<35} {vbw_mon:>10.2f} {vbw_moc:>10.2f}")
    print(f"{'Band center occupied (eV)':<35} {bc_mon:>10.2f} {bc_moc:>10.2f}")
    if pdos_mon and pdos_moc:
        print(f"{'Mo-d center occupied (eV)':<35} {c_mo_mon:>10.2f} {c_mo_moc:>10.2f}")
        print(f"{'X-p center occupied (eV)':<35} {c_x_mon:>10.2f} {c_x_moc:>10.2f}")
        print(f"{'Mo-d/X-p overlap in occ. region':<35} {overlap_mon:>10.3f} {overlap_moc:>10.3f}")
        print(f"{'Antibonding Mo-d (0-5 eV above Ef)':<35} {antibond_mon:>10.3f} {antibond_moc:>10.3f}")
    print("="*60)

    print(f"\nAll figures saved in {results_dir}/")


def find_fermi(scf_file, label):
    if not os.path.exists(scf_file):
        print(f"  WARNING: {scf_file} not found, using Ef = 0 for {label}")
        return 0.0
    with open(scf_file) as f:
        for line in f:
            if "the Fermi energy is" in line:
                parts = line.strip().split()
                for i, p in enumerate(parts):
                    try:
                        val = float(p)
                        if abs(val) < 100:
                            return val
                    except ValueError:
                        continue
    print(f"  WARNING: Could not find Fermi level in {scf_file}, using 0")
    return 0.0


def gen_mock_data(basedir_mon, basedir_moc):
    os.makedirs(basedir_mon, exist_ok=True)
    os.makedirs(basedir_moc, exist_ok=True)

    np.random.seed(42)

    ef_mon = 4.5
    ef_moc = 4.0

    e = np.linspace(-15, 10, 2501)

    dos_mon = gaussian_broadened_dos(e, ef_mon, [
        (-12, 1.0, 0.8), (-8, 2.5, 1.5), (-4, 1.5, 1.0),
        (2, 0.8, 0.6), (5, 1.2, 0.7),
    ])
    dos_moc = gaussian_broadened_dos(e, ef_moc, [
        (-11, 0.8, 0.7), (-7, 2.0, 1.8), (-3, 1.2, 1.2),
        (3, 0.6, 0.5), (6, 1.0, 0.6),
    ])

    np.savetxt(os.path.join(basedir_mon, "MoN_dos.dos"),
               np.column_stack([e, dos_mon, np.zeros_like(e), np.zeros_like(e)]),
               header="Energy(ev)  DOS  Integral(DOS)  Integral(-DOS)", comments="# ")
    np.savetxt(os.path.join(basedir_moc, "MoC_dos.dos"),
               np.column_stack([e, dos_moc, np.zeros_like(e), np.zeros_like(e)]),
               header="Energy(ev)  DOS  Integral(DOS)  Integral(-DOS)", comments="# ")

    for label, dos, ef in [("MoN", dos_mon, ef_mon), ("MoC", dos_moc, ef_moc)]:
        base = basedir_mon if label == "MoN" else basedir_moc
        prefix = f"{label}_dos"
        gen_mock_pdos(prefix, base, ef)

    with open(os.path.join(basedir_mon, "scf.out"), "w") as f:
        f.write(f"!    total energy              = -1000.000 Ry\n")
        f.write(f"     the Fermi energy is     {ef_mon:12.6f} eV\n")
    with open(os.path.join(basedir_moc, "scf.out"), "w") as f:
        f.write(f"!    total energy              = -800.000 Ry\n")
        f.write(f"     the Fermi energy is     {ef_moc:12.6f} eV\n")

    return ef_mon, ef_moc


def gaussian_broadened_dos(e, ef, peaks):
    dos = np.zeros_like(e)
    for pos, amp, width in peaks:
        dos += amp * np.exp(-((e - pos) ** 2) / (2 * width ** 2))
    dos += 0.05 * np.random.randn(len(e))
    dos = np.abs(dos)
    return dos


def gen_mock_pdos(prefix, basedir, ef):
    np.random.seed(42)
    e = np.linspace(-15, 10, 501)
    e_shifted = e - ef

    mo_d = gaussian_broadened_dos(e_shifted, 0.0, [
        (-8, 1.5, 1.2), (-4, 0.8, 0.8), (2, 0.4, 0.6)
    ])
    x_p = gaussian_broadened_dos(e_shifted, 0.0, [
        (-10, 1.2, 0.8), (-6, 0.6, 0.6), (0, 0.3, 0.4)
    ])

    n_mo = 8 if "MoN" in prefix else 1
    n_x = 8 if "MoN" in prefix else 1

    for i in range(n_mo):
        fname = f"{prefix}.pdos_atm#{i+1}(Mo)_dos"
        np.savetxt(os.path.join(basedir, fname),
                   np.column_stack([e, mo_d * 0.3, mo_d * 0.1, mo_d * 0.6, mo_d * 0.0]),
                   header="# E  ldos(s)  ldos(p)  ldos(d)  ldos(f)", comments="# ")

    for i in range(n_x):
        sp = 'N' if 'MoN' in prefix else 'C'
        fname = f"{prefix}.pdos_atm#{(n_mo)+i+1}({sp})_dos"
        np.savetxt(os.path.join(basedir, fname),
                   np.column_stack([e, x_p * 0.1, x_p * 0.8, x_p * 0.1, x_p * 0.0]),
                   header="# E  ldos(s)  ldos(p)  ldos(d)  ldos(f)", comments="# ")


if __name__ == "__main__":
    main()
