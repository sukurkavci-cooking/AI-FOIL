"""
AI-FOIL - Adim 33
27 vakayi XFOIL 6.99 ile otomatik kosturur, 14 sutunluk veri semasina gore
data/processed/xfoil_results.csv dosyasina kaydeder ve polar grafiklerini cizer.
"""

import os
import shutil
import subprocess
import tempfile
import time

import matplotlib
matplotlib.use("Agg")
import matplotlib.pyplot as plt
import numpy as np
import pandas as pd

from dataset_schema import DATASET_COLUMNS, validate_dataset

XFOIL_EXE = "tools/xfoil/xfoil.exe"
CASE_MATRIX_CSV = "data/processed/case_matrix.csv"
RAW_DIR = "data/raw/xfoil"
OUT_CSV = "data/processed/xfoil_results.csv"
OUT_PLOT = "results/xfoil_polars.png"


def run_xfoil_for_airfoil(selig_file, reynolds, alphas):
    """Tek bir kanat profili icin XFOIL'i arka planda calistirir ve polar okur."""
    pos_alphas = sorted([a for a in alphas if a >= 0])
    neg_alphas = sorted([a for a in alphas if a < 0], reverse=True)

    commands = [
        "PLOP", "G", "",          # Grafik penceresi acilmasini kapat
        "LOAD airfoil.dat",       # Kanat koordinatlarini yukle
        "PPAR", "N 200", "", "",  # Panel sayisini 200 yap
        "PANE",                   # Panelleri olustur
        "OPER",                   # Cozucu menusune gir
        f"VISC {int(reynolds)}",  # Viskoz mod ve Reynolds sayisi (varsayilan Ncrit=9)
        "ITER 200",               # Maksimum iterasyon siniri
        "PACC", "polar.txt", "",  # Sonuclari polar.txt dosyasina biriktir
    ]
    for a in pos_alphas:
        commands.append(f"ALFA {a:g}")
    commands.append("INIT")       # Negatif acilar oncesi sinir tabakayi sifirla
    for a in neg_alphas:
        commands.append(f"ALFA {a:g}")
    commands.extend(["PACC", "", "QUIT"])

    # XFOIL uzun dosya yollarini kesebildigi icin gecici kisa klasorde calistir
    tmp_dir = tempfile.mkdtemp(prefix="xfoil_")
    try:
        shutil.copy(selig_file, os.path.join(tmp_dir, "airfoil.dat"))
        cmd_text = "\n".join(commands) + "\n"

        t0 = time.perf_counter()
        proc = subprocess.run(
            [os.path.abspath(XFOIL_EXE)],
            input=cmd_text,
            text=True,
            cwd=tmp_dir,
            capture_output=True,
            timeout=60,
        )
        elapsed = time.perf_counter() - t0

        polar_path = os.path.join(tmp_dir, "polar.txt")
        if os.path.exists(polar_path):
            with open(polar_path, encoding="ascii") as pf:
                polar_text = pf.read()
        else:
            polar_text = ""
    finally:
        shutil.rmtree(tmp_dir, ignore_errors=True)

    # XFOIL ciktisindan her yakinsayan acinin gercek iterasyon sayisini oku
    iters_map = {}
    last_iter, last_alpha = np.nan, None
    for line in proc.stdout.splitlines():
        tokens = line.split()
        if len(tokens) >= 2 and tokens[0].isdigit() and tokens[1] == "rms:":
            last_iter = int(tokens[0])
        elif line.strip().startswith("a ="):
            last_alpha = round(float(line.split("=")[1].split()[0]), 2)
        elif "Point added to stored polar" in line and last_alpha is not None:
            iters_map[last_alpha] = last_iter

    # polar.txt icindeki 7 sutunlu sayisal satirlari oku: {alpha: (CL, CD, Cm)}
    results = {}
    for line in polar_text.splitlines():
        parts = line.split()
        if len(parts) == 7:
            try:
                a_val = round(float(parts[0]), 2)
                cl_val = float(parts[1])
                cd_val = float(parts[2])
                cm_val = float(parts[4])  # 5. sutun CM (c/4)
                results[a_val] = (cl_val, cd_val, cm_val)
            except ValueError:
                continue

    return results, iters_map, polar_text, elapsed


os.makedirs(RAW_DIR, exist_ok=True)
os.makedirs("results", exist_ok=True)
cases = pd.read_csv(CASE_MATRIX_CSV, dtype={"naca_code": str})

rows = []

for code, group in cases.groupby("naca_code", sort=False):
    first = group.iloc[0]
    alphas = group["alpha_deg"].tolist()

    polar_dict, iters_map, raw_text, total_time = run_xfoil_for_airfoil(
        first["geometry_selig"], first["Re"], alphas
    )

    with open(f"{RAW_DIR}/naca{code}_re5e5_polar.txt", "w", encoding="ascii") as f:
        f.write(raw_text)

    avg_time = round(total_time / len(alphas), 4)

    for alpha in sorted(alphas):
        key = round(float(alpha), 2)
        if key in polar_dict:
            cl, cd, cm = polar_dict[key]
            conv = True
            iters = iters_map.get(key, np.nan)
        else:
            # Kural M4: Yakinsamayan vakayi silme, converged=False kaydet!
            cl, cd, cm = np.nan, np.nan, np.nan
            conv = False
            iters = np.nan

        rows.append({
            "airfoil": first["airfoil"],
            "m": first["m"],
            "p": first["p"],
            "t": first["t"],
            "alpha": float(alpha),
            "Re": int(first["Re"]),
            "mesh": "xfoil_pane200",
            "model": "XFOIL_6.99_Ncrit9",
            "CL": cl,
            "CD": cd,
            "Cm": cm,
            "converged": conv,
            "iterations": iters,
            "runtime": avg_time,
        })

df_xfoil = pd.DataFrame(rows, columns=DATASET_COLUMNS)
errors = validate_dataset(df_xfoil, allow_empty=False)
if errors:
    raise RuntimeError(f"Sema hatasi: {errors}")

df_xfoil.to_csv(OUT_CSV, index=False)

# 3 panelli polar grafigi (CL, CD, Cm vs alpha)
fig, axes = plt.subplots(1, 3, figsize=(14, 4.5))
for name, sub in df_xfoil[df_xfoil["converged"] == True].groupby("airfoil"):
    sub = sub.sort_values("alpha")
    axes[0].plot(sub["alpha"], sub["CL"], "o-", label=name)
    axes[1].plot(sub["alpha"], sub["CD"], "o-", label=name)
    axes[2].plot(sub["alpha"], sub["Cm"], "o-", label=name)

titles = [
    ("CL", "Lift (CL vs alpha)"),
    ("CD", "Drag (CD vs alpha)"),
    ("Cm (c/4)", "Moment (Cm vs alpha)"),
]
for ax, (ylabel, title) in zip(axes, titles):
    ax.set_xlabel("alpha (deg)")
    ax.set_ylabel(ylabel)
    ax.set_title(title)
    ax.grid(True, alpha=0.4)
    ax.legend()

fig.suptitle("AI-FOIL | XFOIL 6.99 Reference Polars (Re = 5e5, Closed TE, Ncrit = 9)")
fig.tight_layout()
fig.savefig(OUT_PLOT, dpi=200, bbox_inches="tight")

print("AI-FOIL | XFOIL 6.99 KARSILASTIRMA KOSULARI")
print("-" * 62)
print(f"Yakinsayan : {int(df_xfoil['converged'].sum())} / {len(df_xfoil)} vaka")
print(f"CSV kayit  : {OUT_CSV}")
print(f"Grafik     : {OUT_PLOT}")
print("-" * 62)
print(
    df_xfoil[df_xfoil["alpha"] == 0.0][
        ["airfoil", "alpha", "CL", "CD", "Cm", "converged", "iterations"]
    ].to_string(index=False)
)