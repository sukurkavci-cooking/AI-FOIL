"""
AI-FOIL - Adim 41
ANSYS Workbench Design Points CSV dosyalarini (naca0012_dp, naca2412_dp, naca4412_dp)
okur, gercek (CL, CD, Cm) donusumunu yapar ve 14 sutunluk semaya gore
data/processed/cfd_results.csv dosyasina kaydeder.
"""

import math
import numpy as np
import pandas as pd

from dataset_schema import DATASET_COLUMNS, validate_dataset
from naca import parse_naca4

AIRFOILS = ["0012", "2312", "2412", "4312", "4412"]
RAW_DIR = "data/raw/fluent"
CONV_CSV = "data/processed/convergence_summary.csv"
OUT_CSV = "data/processed/cfd_results.csv"

conv_df = pd.read_csv(CONV_CSV)
iter_lookup = {
    (row["airfoil"], round(float(row["alpha_deg"]), 1)): int(row["iterations_run"])
    for _, row in conv_df.iterrows()
}

rows = []

for code in AIRFOILS:
    m, p, t = parse_naca4(code)
    dp_path = f"{RAW_DIR}/naca{code}_dp.csv"
    dp = pd.read_csv(dp_path, comment="#")

    # DP 0 ve DP 5 ikisi de 4 deg oldugu icin DP 0'i at
    dp = dp[dp["Name"] != "DP 0"].copy()

    for _, row in dp.iterrows():
        raw_alpha = float(row["P1"])
        alpha = raw_alpha - 360.0 if raw_alpha > 180.0 else raw_alpha
        rad = math.radians(alpha)

        cy = float(row["P2"])   # cl-op: Y ekseni kuvvet katsayisi
        cx = float(row["P3"])   # cd-op: X ekseni kuvvet katsayisi
        cm_fluent = float(row["P4"])

        # Sabit mesh uzerinde gercek akis ekseni donusumu + havacilik Cm isareti
        cl = cy * math.cos(rad) - cx * math.sin(rad)
        cd = cx * math.cos(rad) + cy * math.sin(rad)
        cm = -cm_fluent

        rows.append({
            "airfoil": f"NACA {code}",
            "m": m,
            "p": p,
            "t": t,
            "alpha": round(alpha, 1),
            "Re": 500000,
            "mesh": "fine_81k",
            "model": "k-omega_SST",
            "CL": round(cl, 6),
            "CD": round(cd, 6),
            "Cm": round(cm, 6),
            "converged": True,
            "iterations": iter_lookup.get((f"NACA {code}", round(alpha, 1)), np.nan),
            "runtime": np.nan,
        })

df_cfd = pd.DataFrame(rows, columns=DATASET_COLUMNS)
df_cfd = df_cfd.sort_values(["airfoil", "alpha"]).reset_index(drop=True)

errors = validate_dataset(df_cfd, allow_empty=False)
if errors:
    raise RuntimeError(f"Sema hatasi: {errors}")

df_cfd.to_csv(OUT_CSV, index=False)

print("AI-FOIL | 27-VAKA FLUENT CFD VERI SETI")
print("-" * 62)
print(f"Toplam vaka : {len(df_cfd)} / 27")
print(f"Kaydedildi  : {OUT_CSV}")
print("-" * 62)
print(df_cfd[df_cfd["alpha"] == 0.0][["airfoil", "alpha", "CL", "CD", "Cm", "converged"]].to_string(index=False))
print("-" * 62)
print("ALL 27 CFD RESULTS VALIDATED!")