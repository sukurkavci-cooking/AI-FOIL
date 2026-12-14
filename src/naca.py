"""
AI-FOIL - Adim 27
Tekrar kullanilabilir NACA 4-haneli kanat profili ureticisi.
"""

import numpy as np


def parse_naca4(code):
    """'4412' gibi 4 haneli kodu (m, p, t) oranlarina cevirir."""
    code = str(code).strip()
    m = int(code[0]) / 100.0   # maksimum camber (orn. '4' -> 0.04)
    p = int(code[1]) / 10.0    # camber konumu   (orn. '4' -> 0.40)
    t = int(code[2:]) / 100.0  # maksimum kalinlik (orn. '12' -> 0.12)
    return m, p, t


def generate_naca4(code, chord=1.0, n_points=200, closed_te=False):
    """
    Verilen NACA 4-haneli kod icin ust ve alt yuzey koordinatlarini uretir.
    Tum diziler hucum kenarindan (LE, x=0) arka kenara (TE, x=c) dogrudur.
    """
    m, p, t = parse_naca4(code)

    # Cosine spacing (LE ve TE civarinda daha sik nokta)
    beta = np.linspace(0.0, np.pi, n_points)
    x_c = 0.5 * (1.0 - np.cos(beta))
    x = x_c * chord

    # closed_te=False -> -0.1015 (acik arka kenar)
    # closed_te=True  -> -0.1036 (keskin / kapali arka kenar)
    a4 = -0.1036 if closed_te else -0.1015
    yt = 5.0 * t * chord * (
        0.2969 * np.sqrt(x_c)
        - 0.1260 * x_c
        - 0.3516 * x_c**2
        + 0.2843 * x_c**3
        + a4 * x_c**4
    )

    # Camber hatti: NACA 0012 gibi simetrik profillerde m=0 oldugu icin sifir kalir
    yc = np.zeros_like(x)
    dyc_dx = np.zeros_like(x)

    if m > 0 and p > 0:
        for i in range(n_points):
            if x_c[i] < p:
                yc[i] = (m / p**2) * (2 * p * x_c[i] - x_c[i]**2) * chord
                dyc_dx[i] = (2 * m / p**2) * (p - x_c[i])
            else:
                yc[i] = (m / (1 - p)**2) * (1 - 2 * p + 2 * p * x_c[i] - x_c[i]**2) * chord
                dyc_dx[i] = (2 * m / (1 - p)**2) * (p - x_c[i])

    theta = np.arctan(dyc_dx)

    x_upper = x - yt * np.sin(theta)
    y_upper = yc + yt * np.cos(theta)
    x_lower = x + yt * np.sin(theta)
    y_lower = yc - yt * np.cos(theta)

    return x_upper, y_upper, x_lower, y_lower


if __name__ == "__main__":
    print("AI-FOIL | NACA 4-DIGIT GENERATOR TEST")
    print("-" * 62)
    for code in ["0012", "2412", "4412"]:
        m, p, t = parse_naca4(code)
        xu_open, yu_open, xl_open, yl_open = generate_naca4(code, closed_te=False)
        xu_shut, yu_shut, xl_shut, yl_shut = generate_naca4(code, closed_te=True)

        gap_open = np.hypot(xu_open[-1] - xl_open[-1], yu_open[-1] - yl_open[-1]) * 1000
        gap_shut = np.hypot(xu_shut[-1] - xl_shut[-1], yu_shut[-1] - yl_shut[-1]) * 1000

        print(
            f"NACA {code} (m={m:.2f}, p={p:.1f}, t={t:.2f}) | "
            f"Open TE: {gap_open:.3f} mm | Closed TE: {gap_shut:.6f} mm"
        )
    print("-" * 62)