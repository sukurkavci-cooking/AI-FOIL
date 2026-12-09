"""
AI-FOIL
Step 26 - NACA 4412 Geometry Validation

Reads data/processed/naca4412_coordinates.csv and checks it against the
NACA 4412 definition. Saves a check plot to results/naca4412_validation.png.

Run from the project root:
    python src/validate_geometry.py
"""

from pathlib import Path

import numpy as np
import pandas as pd
import matplotlib
matplotlib.use("Agg")              # save plot to file, do not open a window
import matplotlib.pyplot as plt

from naca import naca4_from_code, parse_naca4

PROJECT_ROOT = Path(__file__).resolve().parent.parent
CSV_PATH = PROJECT_ROOT / "data" / "processed" / "naca4412_coordinates.csv"
PLOT_PATH = PROJECT_ROOT / "results" / "naca4412_validation.png"

AIRFOIL_CODE = "4412"
CHORD = 1.0
N_PER_SURFACE = 200

# Tolerances (fractions of chord)
TOL_BOUNDS = 0.002       # x may leave [0, c] slightly: normal for cambered NACA
TOL_THICKNESS = 0.002    # +/- 0.2 % chord
TOL_CAMBER = 0.001       # +/- 0.1 % chord
TOL_CAMBER_POS = 0.02    # +/- 2 % chord
TOL_REFERENCE = 1e-9     # CSV vs freshly generated coordinates


results = []


def check(name, passed, detail=""):
    """Store and print one check result."""
    results.append(passed)
    status = "PASS" if passed else "FAIL"
    print(f"[{status}] {name}" + (f"  ->  {detail}" if detail else ""))


print("AI-FOIL | GEOMETRY VALIDATION (Step 26)")
print("-" * 60)

# ---------------------------------------------------------------- 1. file
if not CSV_PATH.exists():
    raise FileNotFoundError(f"File not found: {CSV_PATH}")
df = pd.read_csv(CSV_PATH)
print(f"File: {CSV_PATH.relative_to(PROJECT_ROOT)}")

check("Columns are x_m, y_m, surface",
      list(df.columns) == ["x_m", "y_m", "surface"], str(list(df.columns)))

x = df["x_m"].to_numpy()
y = df["y_m"].to_numpy()
upper = df[df["surface"] == "Upper"]
lower = df[df["surface"] == "Lower"]

# ---------------------------------------------------------------- 2. basic
check("All values finite", bool(np.isfinite(x).all() and np.isfinite(y).all()))
check("Point count",
      len(df) == 2 * N_PER_SURFACE - 1
      and len(upper) == N_PER_SURFACE and len(lower) == N_PER_SURFACE - 1,
      f"total={len(df)}, upper={len(upper)}, lower={len(lower)}")
check("Ordering: all Upper rows first, then Lower",
      (df["surface"].iloc[:len(upper)] == "Upper").all())

check("Chordwise bounds (with tolerance)",
      x.min() >= -TOL_BOUNDS * CHORD and x.max() <= (1 + TOL_BOUNDS) * CHORD,
      f"x from {x.min():.6f} to {x.max():.6f} m")

# ---------------------------------------------------------------- 3. LE / TE
le_x, le_y = upper["x_m"].iloc[-1], upper["y_m"].iloc[-1]
check("Leading edge at (0, 0)", abs(le_x) < 1e-12 and abs(le_y) < 1e-12,
      f"LE = ({le_x:.2e}, {le_y:.2e})")

te_up = upper[["x_m", "y_m"]].iloc[0].to_numpy()
te_lo = lower[["x_m", "y_m"]].iloc[-1].to_numpy()
te_gap = np.linalg.norm(te_up - te_lo)
print(f"       Trailing-edge gap: {te_gap*1000:.3f} mm "
      f"({te_gap/CHORD*100:.3f} % chord)  [open TE: expected for -0.1015 "
      f"coefficient]")
check("Trailing-edge gap small (< 0.5 % chord)", te_gap < 0.005 * CHORD)

# ---------------------------------------------------------------- 4. continuity
step = np.hypot(np.diff(x), np.diff(y))
check("Continuity: no jumps between consecutive points",
      step.max() < 0.03 * CHORD and step.min() > 0,
      f"segment length {step.min():.2e} .. {step.max():.4f} m")

# Polygon area (shoelace). TE->upper->LE->lower->TE is counter-clockwise,
# so the signed area must be positive.
area = 0.5 * np.sum(x * np.roll(y, -1) - np.roll(x, -1) * y)
check("Closed contour orientation and area",
      area > 0, f"area = {area:.5f} m^2 (approx. 0.685*t*c^2 = "
      f"{0.685*0.12*CHORD**2:.5f})")

# ---------------------------------------------------------------- 5. shape
# Interpolate both surfaces on a common x grid (sorted by x)
xs = np.linspace(0.001, 0.999, 2000) * CHORD
u_sorted = upper.sort_values("x_m")
l_sorted = lower.sort_values("x_m")
yu = np.interp(xs, u_sorted["x_m"], u_sorted["y_m"])
yl = np.interp(xs, l_sorted["x_m"], l_sorted["y_m"])

check("Upper surface above lower surface everywhere", bool((yu > yl).all()))

m_ref, p_ref, t_ref = parse_naca4(AIRFOIL_CODE)
thickness = (yu - yl).max() / CHORD
camber_line = (yu + yl) / 2
camber = camber_line.max() / CHORD
camber_pos = xs[camber_line.argmax()] / CHORD

check("Maximum thickness",
      abs(thickness - t_ref) < TOL_THICKNESS,
      f"{thickness*100:.3f} % (target {t_ref*100:.1f} %)")
check("Maximum camber",
      abs(camber - m_ref) < TOL_CAMBER,
      f"{camber*100:.3f} % (target {m_ref*100:.1f} %)")
check("Maximum camber position",
      abs(camber_pos - p_ref) < TOL_CAMBER_POS,
      f"{camber_pos*100:.2f} % chord (target {p_ref*100:.0f} %)")

# ---------------------------------------------------------------- 6. reference
ref = naca4_from_code(AIRFOIL_CODE, chord=CHORD, n_points=N_PER_SURFACE)
diff = np.abs(df[["x_m", "y_m"]].to_numpy() - ref[["x_m", "y_m"]].to_numpy())
check("CSV matches NACA 4412 equations (src/naca.py)",
      diff.max() < TOL_REFERENCE, f"max difference = {diff.max():.2e} m")

# ---------------------------------------------------------------- 7. plot
PLOT_PATH.parent.mkdir(parents=True, exist_ok=True)
fig, axes = plt.subplots(2, 1, figsize=(12, 7),
                         gridspec_kw={"height_ratios": [2, 1]})
ax = axes[0]
ax.plot(x, y, "-", lw=1, color="tab:blue", label="CSV contour")
ax.plot(x, y, ".", ms=2, color="tab:blue")
ax.plot(xs, camber_line, "--", color="tab:green", label="Camber line (from CSV)")
ax.plot(le_x, le_y, "o", color="tab:red", label="Leading edge")
ax.plot([te_up[0], te_lo[0]], [te_up[1], te_lo[1]], "o-", color="tab:orange",
        label=f"Trailing edge (gap {te_gap*1000:.2f} mm)")
ax.set_aspect("equal")
ax.set_title(f"NACA {AIRFOIL_CODE} - geometry validation")
ax.set_xlabel("x (m)")
ax.set_ylabel("y (m)")
ax.grid(True)
ax.legend(loc="upper left", bbox_to_anchor=(1.01, 1.0), fontsize=8)

ax = axes[1]
ax.plot(xs / CHORD * 100, (yu - yl) / CHORD * 100, label="Thickness")
ax.plot(xs / CHORD * 100, camber_line / CHORD * 100, label="Camber")
ax.axhline(t_ref * 100, ls=":", color="gray")
ax.axhline(m_ref * 100, ls=":", color="gray")
ax.set_xlabel("x / c (%)")
ax.set_ylabel("% chord")
ax.grid(True)
ax.legend()
fig.tight_layout()
fig.savefig(PLOT_PATH, dpi=200)
print(f"       Plot saved: {PLOT_PATH.relative_to(PROJECT_ROOT)}")

# ---------------------------------------------------------------- summary
print("-" * 60)
print(f"{sum(results)}/{len(results)} checks passed")
if all(results):
    print("ALL VALIDATION CHECKS PASSED!")
else:
    raise SystemExit("Geometry validation FAILED - see [FAIL] lines above.")
