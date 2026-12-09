"""
AI-FOIL
Reusable NACA 4-digit airfoil generator.

This module only *computes* coordinates; it does not write files or plot.
Other scripts (validation, Fluent export, dataset generation) import it.

Point ordering (same as data/processed/naca4412_coordinates.csv):
    upper surface: trailing edge -> leading edge
    lower surface: leading edge -> trailing edge (LE point not repeated)
"""

import numpy as np
import pandas as pd

# Standard NACA thickness coefficients.
# The last coefficient controls the trailing edge:
#   -0.1015 -> original NACA definition, small finite (open) trailing edge
#   -0.1036 -> modified definition, sharp (closed) trailing edge
_THICKNESS_COEFFS = (0.2969, -0.1260, -0.3516, 0.2843)
_TE_COEFF_OPEN = -0.1015
_TE_COEFF_CLOSED = -0.1036


def parse_naca4(code):
    """Convert a NACA code such as "4412" into (m, p, t) fractions."""
    code = str(code).strip().upper().replace("NACA", "").strip()
    if len(code) != 4 or not code.isdigit():
        raise ValueError(f"Not a NACA 4-digit code: {code!r}")
    m = int(code[0]) / 100.0   # maximum camber
    p = int(code[1]) / 10.0    # position of maximum camber
    t = int(code[2:]) / 100.0  # maximum thickness
    return m, p, t


def naca4(m, p, t, chord=1.0, n_points=200, closed_te=False):
    """
    Generate a NACA 4-digit airfoil.

    Parameters
    ----------
    m : maximum camber (fraction of chord), e.g. 0.04
    p : chordwise position of maximum camber (fraction), e.g. 0.40
    t : maximum thickness (fraction of chord), e.g. 0.12
    chord : chord length in metres
    n_points : points per surface (cosine spacing)
    closed_te : True -> sharp trailing edge, False -> original open TE

    Returns
    -------
    pandas.DataFrame with columns x_m, y_m, surface
    (upper TE->LE, then lower LE->TE; 2*n_points - 1 rows)
    """
    if not (0 <= m < 0.1 and 0 <= p < 1 and 0 < t < 0.5):
        raise ValueError(f"Unrealistic NACA parameters: m={m}, p={p}, t={t}")
    if m > 0 and p == 0:
        raise ValueError("Cambered airfoil (m > 0) needs p > 0")

    # Cosine spacing: more points near leading and trailing edges
    beta = np.linspace(0.0, np.pi, n_points)
    xc = 0.5 * (1.0 - np.cos(beta))          # x / chord, from 0 to 1

    a0, a1, a2, a3 = _THICKNESS_COEFFS
    a4 = _TE_COEFF_CLOSED if closed_te else _TE_COEFF_OPEN
    yt = 5.0 * t * (a0 * np.sqrt(xc) + a1 * xc + a2 * xc**2
                    + a3 * xc**3 + a4 * xc**4)

    # Camber line and slope (zero for symmetric airfoils)
    yc = np.zeros_like(xc)
    dyc = np.zeros_like(xc)
    if m > 0:
        front = xc < p
        yc = np.where(front,
                      m / p**2 * (2 * p * xc - xc**2),
                      m / (1 - p)**2 * (1 - 2 * p + 2 * p * xc - xc**2))
        dyc = np.where(front,
                       2 * m / p**2 * (p - xc),
                       2 * m / (1 - p)**2 * (p - xc))

    theta = np.arctan(dyc)
    xu = (xc - yt * np.sin(theta)) * chord
    yu = (yc + yt * np.cos(theta)) * chord
    xl = (xc + yt * np.sin(theta)) * chord
    yl = (yc - yt * np.cos(theta)) * chord

    upper = pd.DataFrame({"x_m": xu[::-1], "y_m": yu[::-1], "surface": "Upper"})
    lower = pd.DataFrame({"x_m": xl[1:], "y_m": yl[1:], "surface": "Lower"})
    return pd.concat([upper, lower], ignore_index=True)


def naca4_from_code(code, chord=1.0, n_points=200, closed_te=False):
    """Shortcut: naca4_from_code("4412")."""
    m, p, t = parse_naca4(code)
    return naca4(m, p, t, chord=chord, n_points=n_points, closed_te=closed_te)
