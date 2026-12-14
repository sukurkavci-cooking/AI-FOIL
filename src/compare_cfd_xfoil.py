"""
AI-FOIL - Adim 42
27 Fluent CFD sonucunu XFOIL 6.99 referanslariyla karsilastirir:
    - results/cfd_vs_xfoil_polars.png
    - results/cfd_drag_polar.png
"""

import matplotlib
matplotlib.use("Agg")
import matplotlib.pyplot as plt
import numpy as np
import pandas as pd

cfd = pd.read_csv("data/processed/cfd_results.csv")
xf = pd.read_csv("data/processed/xfoil_results.csv")

airfoils = ["NACA 0012", "NACA 2412", "NACA 4412"]
colors = {"NACA 0012": "tab:blue", "NACA 2412": "tab:orange", "NACA 4412": "tab:green"}

# 1. Grafik: 3x3 Fluent vs XFOIL Polar Karsilastirmasi
fig, axes = plt.subplots(3, 3, figsize=(14, 11), sharex=True)
metrics = [("CL", "CL"), ("CD", "CD"), ("Cm", "Cm (c/4)")]

for r, name in enumerate(airfoils):
    c_sub = cfd[cfd["airfoil"] == name].sort_values("alpha")
    x_sub = xf[xf["airfoil"] == name].sort_values("alpha")
    col = colors[name]

    for k, (m_col, ylabel) in enumerate(metrics):
        ax = axes[r, k]
        ax.plot(c_sub["alpha"], c_sub[m_col], "o-", color=col, lw=2, label="Fluent (k-w SST, 81k)")
        ax.plot(x_sub["alpha"], x_sub[m_col], "s--", color="black", lw=1.4, alpha=0.75, label="XFOIL 6.99 (Ncrit=9)")
        ax.grid(True, alpha=0.35)
        if r == 0:
            ax.set_title(ylabel, fontweight="bold")
        if k == 0:
            ax.set_ylabel(f"{name}\n{ylabel}", fontweight="bold")
        if r == 2:
            ax.set_xlabel("alpha (deg)")
        if r == 0 and k == 0:
            ax.legend(fontsize=8)

fig.suptitle("AI-FOIL | ANSYS Fluent (k-omega SST, Fine 81k) vs XFOIL 6.99 (Re = 5e5)", fontsize=13, y=0.995)
fig.tight_layout()
fig.savefig("results/cfd_vs_xfoil_polars.png", dpi=200, bbox_inches="tight")
plt.close(fig)

# 2. Grafik: Fluent Drag Polar (CL vs CD) ve Aerodinamik Verim (L/D vs alpha)
fig2, (ax1, ax2) = plt.subplots(1, 2, figsize=(12, 4.8))
for name in airfoils:
    sub = cfd[cfd["airfoil"] == name].sort_values("alpha")
    col = colors[name]
    ax1.plot(sub["CD"], sub["CL"], "o-", color=col, lw=2, label=name)
    ax2.plot(sub["alpha"], sub["CL"] / sub["CD"], "o-", color=col, lw=2, label=name)

ax1.set_xlabel("CD")
ax1.set_ylabel("CL")
ax1.set_title("Drag Polar (CL vs CD) - Fluent")
ax1.grid(True, alpha=0.35)
ax1.legend()

ax2.set_xlabel("alpha (deg)")
ax2.set_ylabel("CL / CD")
ax2.set_title("Aerodynamic Efficiency (L/D vs alpha) - Fluent")
ax2.grid(True, alpha=0.35)
ax2.legend()

fig2.suptitle("AI-FOIL | Fluent 2D Performance Curves (Re = 5e5, Fine 81k)", fontsize=12, y=1.02)
fig2.tight_layout()
fig2.savefig("results/cfd_drag_polar.png", dpi=200, bbox_inches="tight")
plt.close(fig2)

# 3. Terminal Ozeti (Lineer bolge: -4 .. +8 deg)
merged = cfd.merge(xf, on=["airfoil", "alpha"], suffixes=("_cfd", "_xf"))
lin = merged[merged["alpha"] <= 8.0]

print("AI-FOIL | FLUENT vs XFOIL FARK ANALIZI (-4..+8 deg)")
print("-" * 64)
for name in airfoils:
    s = lin[lin["airfoil"] == name]
    mae_cl = np.abs(s["CL_cfd"] - s["CL_xf"]).mean()
    mae_cd = np.abs(s["CD_cfd"] - s["CD_xf"]).mean()
    max_ld = (cfd[cfd["airfoil"] == name]["CL"] / cfd[cfd["airfoil"] == name]["CD"]).max()
    print(f"{name:10s} | MAE(CL)={mae_cl:.4f} | MAE(CD)={mae_cd:.5f} | Max L/D={max_ld:.1f}")
print("-" * 64)
print("Grafikler kaydedildi: results/cfd_vs_xfoil_polars.png, results/cfd_drag_polar.png")