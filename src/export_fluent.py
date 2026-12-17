"""
AI-FOIL - Adim 28
NACA 0012, 2412 ve 4412 (closed TE) koordinatlarini
ANSYS DesignModeler, SpaceClaim ve XFOIL (Selig) formatinda kaydeder.
"""

import os
import numpy as np
from naca import generate_naca4

AIRFOILS = ["0012", "2412", "4412", "3412", "2312", "4312"]
CHORD = 1.0
N_POINTS = 200
OUT_DIR = "data/processed/fluent"

os.makedirs(OUT_DIR, exist_ok=True)

print("AI-FOIL | ANSYS & XFOIL GEOMETRI EXPORT")
print("-" * 58)

for code in AIRFOILS:
    # naca.py icindeki fonksiyonumuzu cagir (closed_te=True -> keskin TE)
    xu, yu, xl, yl = generate_naca4(
        code, chord=CHORD, n_points=N_POINTS, closed_te=True
    )

    stem = f"{OUT_DIR}/naca{code}_c1m_closedTE"

    # 1. ANSYS DesignModeler formati: group  point  x  y  z
    # Not: DesignModeler 2025 R1 tek dosyada birlesen 2 egriyi self-intersecting
    # sanabildigi icin ayri _upper.txt ve _lower.txt dosyalari da uretiyoruz.
    def write_dm_file(path, curves):
        with open(path, "w", encoding="ascii", newline="\n") as f:
            f.write(f"# NACA {code}, chord {CHORD} m, closed TE\n")
            f.write("# DesignModeler 3D Curve file. Units: metres.\n")
            f.write("# group point x y z\n")
            for g_id, (xs, ys) in enumerate(curves, start=1):
                for i in range(N_POINTS):
                    f.write(f"{g_id}\t{i+1}\t{xs[i]:.10f}\t{ys[i]:.10f}\t0.0000000000\n")

    dm_path = f"{stem}_designmodeler.txt"
    dm_upper_path = f"{stem}_upper.txt"
    dm_lower_path = f"{stem}_lower.txt"
    write_dm_file(dm_path, [(xu, yu), (xl, yl)])
    write_dm_file(dm_upper_path, [(xu, yu)])
    write_dm_file(dm_lower_path, [(xl, yl)])

    # 2. ANSYS SpaceClaim formati (yedek)
    sc_path = f"{stem}_spaceclaim.txt"
    with open(sc_path, "w", encoding="ascii", newline="\n") as f:
        f.write("3d=true\npolyline=false\n\n")
        for i in range(N_POINTS):
            f.write(f"{xu[i]:.10f} {yu[i]:.10f} 0.0000000000\n")
        f.write("\n")
        for i in range(N_POINTS):
            f.write(f"{xl[i]:.10f} {yl[i]:.10f} 0.0000000000\n")

    # 3. Selig (.dat) formati — XFOIL icin (TE -> Upper -> LE -> Lower -> TE)
    selig_path = f"{stem}_selig.dat"
    with open(selig_path, "w", encoding="ascii", newline="\n") as f:
        f.write(f"NACA {code} (closed TE)\n")
        for i in range(N_POINTS - 1, -1, -1):
            f.write(f" {xu[i]/CHORD:.8f}  {yu[i]/CHORD:.8f}\n")
        for i in range(1, N_POINTS):
            f.write(f" {xl[i]/CHORD:.8f}  {yl[i]/CHORD:.8f}\n")

    te_gap_mm = np.hypot(xu[-1] - xl[-1], yu[-1] - yl[-1]) * 1000
    print(f"NACA {code} | TE gap = {te_gap_mm:.6f} mm")
    print(f"   -> {dm_upper_path}")
    print(f"   -> {dm_lower_path}")
    print(f"   -> {dm_path}")
    print(f"   -> {sc_path}")
    print(f"   -> {selig_path}")

print("-" * 58)
print("Tum dosyalar hazir! (Toplam 15 dosya)")