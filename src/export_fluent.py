"""
AI-FOIL
Export NACA 4-digit airfoil geometry for the ANSYS workflow.

Writes three formats into data/processed/fluent/:

  *_designmodeler.txt   DesignModeler: Concept > 3D Curve > "From Coordinates File"
                        columns: group  point  x  y  z   (metres)
                        group 1 = upper surface, group 2 = lower surface,
                        group 3 = trailing-edge line (open TE only).
                        Surfaces are separate curves that share their end
                        points, so LE and TE become sharp vertices that can be
                        used to split edges for meshing.

  *_spaceclaim.txt      SpaceClaim: File > Open (or Insert) a .txt curve file.
                        Header "3d=true / polyline=false", curves separated by
                        a blank line, columns x y z (metres).

  *_selig.dat           Plain Selig format (TE -> upper -> LE -> lower -> TE),
                        x/c, y/c. Not for Fluent; for XFOIL-type tools.

Project standard (docs/geometry_conventions.md): closed, sharp trailing edge
(modified coefficient -0.1036). The original open-TE variant (-0.1015) can
still be written with --te open or --te both for comparison.

Run from the project root:
    python src/export_fluent.py                 (NACA 0012, 2412, 4412; c = 1 m)
    python src/export_fluent.py --naca 4412 --te both
"""

import argparse
from pathlib import Path

import numpy as np

from naca import naca4_from_code

PROJECT_ROOT = Path(__file__).resolve().parent.parent
OUT_DIR = PROJECT_ROOT / "data" / "processed" / "fluent"


def split_surfaces(df):
    """Return upper (LE->TE) and lower (LE->TE) arrays, both including the LE."""
    upper = df[df["surface"] == "Upper"][["x_m", "y_m"]].to_numpy()[::-1]
    lower = df[df["surface"] == "Lower"][["x_m", "y_m"]].to_numpy()
    lower = np.vstack([upper[0], lower])          # add shared LE point
    return upper, lower


def write_designmodeler(path, upper, lower, closed_te, title):
    groups = [upper, lower]
    if not closed_te:
        groups.append(np.vstack([upper[-1], lower[-1]]))   # TE line
    with open(path, "w", encoding="ascii", newline="\n") as f:
        f.write(f"# {title}\n")
        f.write("# DesignModeler 3D Curve file. Units: metres.\n")
        f.write("# group point x y z  (1=upper LE->TE, 2=lower LE->TE"
                + (", 3=TE line" if not closed_te else "") + ")\n")
        for g, pts in enumerate(groups, start=1):
            for i, (x, y) in enumerate(pts, start=1):
                f.write(f"{g}\t{i}\t{x:.10f}\t{y:.10f}\t0.0000000000\n")


def write_spaceclaim(path, upper, lower, closed_te):
    curves = [upper, lower]
    if not closed_te:
        curves.append(np.vstack([upper[-1], lower[-1]]))
    with open(path, "w", encoding="ascii", newline="\n") as f:
        f.write("3d=true\npolyline=false\n")
        for pts in curves:
            f.write("\n")
            for x, y in pts:
                f.write(f"{x:.10f} {y:.10f} 0.0000000000\n")


def write_selig(path, df, chord, title):
    with open(path, "w", encoding="ascii", newline="\n") as f:
        f.write(f"{title}\n")
        for x, y in df[["x_m", "y_m"]].to_numpy() / chord:
            f.write(f" {x:.8f}  {y:.8f}\n")


def export(code, chord, n_points, te_modes):
    OUT_DIR.mkdir(parents=True, exist_ok=True)
    written = []
    for te in te_modes:
        closed = te == "closed"
        df = naca4_from_code(code, chord=chord, n_points=n_points,
                             closed_te=closed)
        upper, lower = split_surfaces(df)
        stem = f"naca{code}_c{chord:g}m_{te}TE"
        title = f"NACA {code}, chord {chord:g} m, {te} trailing edge, " \
                f"{n_points} points per surface (cosine spacing)"

        files = {
            "designmodeler": OUT_DIR / f"{stem}_designmodeler.txt",
            "spaceclaim": OUT_DIR / f"{stem}_spaceclaim.txt",
            "selig": OUT_DIR / f"{stem}_selig.dat",
        }
        write_designmodeler(files["designmodeler"], upper, lower, closed, title)
        write_spaceclaim(files["spaceclaim"], upper, lower, closed)
        write_selig(files["selig"], df, chord, f"NACA {code} ({te} TE)")

        te_gap = np.linalg.norm(upper[-1] - lower[-1])
        print(f"{te.upper():6s} TE | gap = {te_gap*1000:.3f} mm")
        for p in files.values():
            print(f"         {p.relative_to(PROJECT_ROOT)}")
            written.append(p)
    return written


def main():
    parser = argparse.ArgumentParser(description=__doc__.splitlines()[2])
    parser.add_argument("--naca", nargs="+", default=["0012", "2412", "4412"],
                        help="one or more NACA 4-digit codes")
    parser.add_argument("--chord", type=float, default=1.0, help="chord (m)")
    parser.add_argument("--n", type=int, default=200, help="points per surface")
    parser.add_argument("--te", choices=["open", "closed", "both"],
                        default="closed", help="trailing-edge variant")
    args = parser.parse_args()

    te_modes = ["open", "closed"] if args.te == "both" else [args.te]
    print("AI-FOIL | FLUENT GEOMETRY EXPORT")
    print("-" * 60)
    for code in args.naca:
        print(f"NACA {code}")
        export(code, args.chord, args.n, te_modes)
    print("-" * 60)
    print("Export complete. Units: metres, z = 0 (2D, XY plane).")


if __name__ == "__main__":
    main()
