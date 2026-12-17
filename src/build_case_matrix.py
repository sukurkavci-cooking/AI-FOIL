"""
AI-FOIL - Adim 31
27 vakalik deney matrisini (3 kanat x 9 hucum acisi) olusturur
ve data/processed/case_matrix.csv dosyasina kaydeder.
"""

import numpy as np
import pandas as pd

from calculations import calculate_reynolds
from naca import parse_naca4

# Calisma plani sabitleri
AIRFOILS = ["0012", "2312", "2412", "4312", "4412"]
ALPHAS_DEG = [-4, -2, 0, 2, 4, 6, 8, 10, 12]   # 9 aci -> 3 x 9 = 27 vaka
CHORD = 1.0                                    # m
REYNOLDS = 500000                              # 5 x 10^5

# ANSYS Fluent varsayilan deniz seviyesi hava ozellikleri
RHO = 1.225        # kg/m^3
MU = 1.7894e-5     # Pa.s (kg / m.s)

# Re = (rho * U * c) / mu  -->  U = (Re * mu) / (rho * c)
u_inf = (REYNOLDS * MU) / (RHO * CHORD)

rows = []

for code in AIRFOILS:
    m, p, t = parse_naca4(code)
    dm_file = f"data/processed/fluent/naca{code}_c1m_closedTE_designmodeler.txt"
    selig_file = f"data/processed/fluent/naca{code}_c1m_closedTE_selig.dat"

    for alpha in ALPHAS_DEG:
        alpha_rad = np.radians(alpha)
        u_x = u_inf * np.cos(alpha_rad)
        u_y = u_inf * np.sin(alpha_rad)

        rows.append({
            "case_id": f"naca{code}_a{alpha:+03d}",
            "airfoil": f"NACA {code}",
            "naca_code": code,
            "m": m,
            "p": p,
            "t": t,
            "chord_m": CHORD,
            "alpha_deg": float(alpha),
            "Re": REYNOLDS,
            "rho_kg_m3": RHO,
            "mu_pa_s": MU,
            "U_inf_m_s": round(u_inf, 6),
            "u_x_m_s": round(float(u_x), 6),
            "u_y_m_s": round(float(u_y), 6),
            "geometry_designmodeler": dm_file,
            "geometry_selig": selig_file,
        })

df = pd.DataFrame(rows)
csv_path = "data/processed/case_matrix.csv"
df.to_csv(csv_path, index=False)

# Kendi calculations.py fonksiyonumuzla Reynolds saglamasi yapalim
re_check = calculate_reynolds(RHO, u_inf, CHORD, MU)

print("AI-FOIL | 27-VAKA DENEY MATRISI")
print("-" * 58)
print(f"Toplam vaka  : {len(df)} (3 profil x 9 hucum acisi)")
print(f"Hiz (U_inf)  : {u_inf:.4f} m/s")
print(f"Re saglamasi : {re_check:,.1f} (hedef: {REYNOLDS:,})")
print(f"Kaydedildi   : {csv_path}")
print("-" * 58)
print(df[["case_id", "airfoil", "alpha_deg", "u_x_m_s", "u_y_m_s"]].head(6).to_string(index=False))
