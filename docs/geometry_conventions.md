# AI-FOIL: Geometry conventions

Status: geometry pipeline verified by `src/validate_geometry.py` (Step 26).
No CFD or ML results exist yet.

## Definition

| Item | Convention |
|---|---|
| Airfoil family | NACA 4-digit, standard equations (`src/naca.py`) |
| Airfoils (study plan) | NACA 0012, NACA 2412, NACA 4412 |
| Chord | 1.0 m (configurable with `--chord`) |
| Units | metres |
| Plane | 2D, XY plane, z = 0 |
| Orientation | Leading edge at (0, 0), chord along +x, zero angle of attack |
| Spacing | Cosine spacing, 200 points per surface |
| Thickness application | Perpendicular to the camber line (standard NACA) |

Angle of attack is **not** built into the geometry. It should be set in Fluent
through the free-stream velocity direction, so one mesh serves all angles.

Because thickness is applied perpendicular to the camber line, x is slightly
outside [0, c] near the edges (for NACA 4412: −0.000298 m to 1.000167 m).
This is expected and is not a geometry error.

## Point ordering

`data/processed/naca4412_coordinates.csv` (`x_m, y_m, surface`):
upper surface from TE to LE (200 points), then lower surface from LE to TE
(199 points; the LE point is not repeated). Total 399 points.

The Fluent export files (`data/processed/fluent/`) list each surface from LE to TE
as a separate curve. Both curves include the shared LE point.

## Trailing edge: closed (sharp). Decided 9 December 2026

| Variant | Coefficient a4 | TE gap (NACA 4412, c = 1 m) | Use |
|---|---|---|---|
| **Closed (project standard)** | −0.1036 | 0 | All Fluent cases |
| Open (original NACA) | −0.1015 | 2.520 mm (0.252 % c) | Only for comparison (`--te open`) |

Reasons:
1. The study plan (slide 7, "keskin arka kenar") specifies a sharp TE.
2. A sharp TE allows a standard C-type structured mesh without cells across a
   blunt base, which keeps the mesh-independence study simpler.
3. The geometric change is small (maximum shape difference of about 0.13 % c,
   concentrated near the TE). The effect on CL and Cm is expected to be
   negligible; CD may change slightly. This is a known modelling choice and
   must be stated when comparing with experiments (Abbott & von Doenhoff and
   Sheldahl & Klimas used physical models with finite TE thickness).
4. All three airfoils (0012, 2412, 4412) use the same rule, so the dataset is consistent.

Note: `data/processed/naca4412_coordinates.csv` (Step 25) uses the **original
open TE** and is kept as the validated Step 25 record. The Fluent files in
`data/processed/fluent/` are **closed TE**.

## Export files

| File | Use |
|---|---|
| `*_designmodeler.txt` | DesignModeler: Concept > 3D Curve > From Coordinates File. Groups: 1 = upper, 2 = lower, 3 = TE line (open TE only) |
| `*_spaceclaim.txt` | SpaceClaim curve text file (`3d=true`, `polyline=false`, curves separated by blank lines) |
| `*_selig.dat` | Normalised x/c, y/c in Selig order, for panel codes such as XFOIL. Not for Fluent |

Import checks (see docs/fluent_import_guide.md): chord 1.000 m; enclosed area
0.08170 m² (0012), 0.08177 m² (2412), 0.08199 m² (4412). The file formats follow
ANSYS documentation and have not yet been confirmed in an actual import on
this machine.

## Regenerating

```powershell
python src/export_fluent.py                          # 0012, 2412, 4412, closed TE
python src/export_fluent.py --naca 4412 --te both    # also write open-TE version
python src/validate_geometry.py                      # re-check the baseline CSV
```
