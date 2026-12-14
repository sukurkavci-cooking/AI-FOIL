"""
AI-FOIL - Adim 26
NACA 4412 CSV dosyasini okuyup temel geometri kontrollerini yapar.
"""

import numpy as np
import pandas as pd

# 1. Step 25'te urettigimiz CSV dosyasini oku
csv_path = "data/processed/naca4412_coordinates.csv"
df = pd.read_csv(csv_path)

# Ust ve alt yuzeyleri ayir
upper = df[df["surface"] == "Upper"]
lower = df[df["surface"] == "Lower"]

print("AI-FOIL | NACA 4412 GEOMETRI DOGRULAMA")
print("-" * 45)
print(f"Toplam nokta : {len(df)} (Upper: {len(upper)}, Lower: {len(lower)})")
print(f"Eksik (NaN)  : {df.isna().sum().sum()}")
print(f"x araligi    : {df['x_m'].min():.6f} .. {df['x_m'].max():.6f} m")

# 2. Hucum kenari (LE) ve arka kenar (TE) kontrolu
# Upper TE -> LE sirali oldugu icin son satir LE'dir
le_x = upper["x_m"].iloc[-1]
le_y = upper["y_m"].iloc[-1]
print(f"Leading edge : ({le_x:.2e}, {le_y:.2e}) m")

# TE gap: Upper'in ilk noktasi ile Lower'in son noktasi arasi mesafe
dx_te = upper["x_m"].iloc[0] - lower["x_m"].iloc[-1]
dy_te = upper["y_m"].iloc[0] - lower["y_m"].iloc[-1]
te_gap_mm = np.hypot(dx_te, dy_te) * 1000
print(f"TE acikligi  : {te_gap_mm:.3f} mm")

# 3. Kalinlik ve kambur (camber) kontrolu
# Iki yuzeyi ortak bir x izgara uzerine interpole et
xs = np.linspace(0.001, 0.999, 1000)
u_sorted = upper.sort_values("x_m")
l_sorted = lower.sort_values("x_m")

yu = np.interp(xs, u_sorted["x_m"], u_sorted["y_m"])
yl = np.interp(xs, l_sorted["x_m"], l_sorted["y_m"])

upper_above_lower = bool((yu > yl).all())
max_thickness_pct = (yu - yl).max() * 100
camber_line = (yu + yl) / 2
max_camber_pct = camber_line.max() * 100
camber_pos_pct = xs[camber_line.argmax()] * 100

print(f"Ust > Alt    : {upper_above_lower}")
print(f"Max kalinlik : {max_thickness_pct:.2f} % (hedef: 12.00 %)")
print(f"Max camber   : {max_camber_pct:.2f} % (hedef: 4.00 %)")
print(f"Camber yeri  : {camber_pos_pct:.1f} % chord (hedef: 40.0 %)")
print("-" * 45)