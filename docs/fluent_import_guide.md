# Importing the airfoil into ANSYS Workbench 2025 R1, step by step

Goal: get the NACA 4412 profile into DesignModeler and check that it arrives
correctly. This is **only an import test**; no mesh or solution yet.

File to use:
`C:\AI-FOIL\data\processed\fluent\naca4412_c1m_closedTE_designmodeler.txt`

Workbench project files go in `C:\AI-FOIL\ansys\`. Git ignores this folder,
because these files are large.

---

## A. Open Workbench and create the project

1. Press the **Windows key**, type `Workbench 2025 R1` and open it.
   (The first launch can take 1–2 minutes.)
2. In the **Toolbox** panel on the left, find the **Analysis Systems** group.
3. Hold down the left mouse button on **Fluid Flow (Fluent)**, **drag** it into
   the large empty area in the middle (*Project Schematic*) and release.
   → A box labelled **A** appears with rows: *Geometry, Mesh, Setup, Solution, Results*.
4. Top menu **File → Save As…** → go to `C:\AI-FOIL\ansys` →
   File name: `naca4412_import_test` → **Save**.

## B. Set the analysis to 2D (important, do this first)

5. Top menu **View** → make sure **Properties** is ticked.
6. Click **once** on the **Geometry** row in box A (do not double-click).
7. In the **Properties** table that opens, find **Advanced Geometry Options →
   Analysis Type**, and change it from **3D** to **2D**.
   → If you skip this step, Fluent will open as 3D.

## C. Open DesignModeler

8. **Right-click** the **Geometry** row → **New DesignModeler Geometry…**
   - If this option is missing: close the menu, go to **Tools → Options →
     Geometry Import → Preferred Geometry Editor → DesignModeler → OK**, then try again.
9. If a units dialog appears, choose **Meter** → **OK**.
   If it does not appear, open the top menu **Units** and make sure **Meter** is ticked.

## D. Import the curves

10. Top menu **Concept → 3D Curve**.
11. Look at the **Details View** panel at the bottom left:
    - **Definition**: `From Coordinates File` (default, leave as is)
    - Click the **Coordinates File** row → a **…** button appears on the right → click it →
      select `C:\AI-FOIL\data\processed\fluent\naca4412_c1m_closedTE_designmodeler.txt` → **Open**.
12. Click the yellow lightning icon **Generate** in the top toolbar.
13. If the airfoil is not visible: right-click on the screen → **Zoom to Fit**.
    To look straight at it: in the axis triad at the bottom right, click the tip of the blue **Z** arrow.

**What you should see:** the NACA 4412 profile, made of **2 lines** (upper and
lower surface) that meet at the leading edge (x = 0) and the trailing edge (x = 1).
The tree on the left gains a **3DCurve1** item with a green tick.

## E. Checks (compare with the table)

14. Click **once** on the **upper** curve in the graphics. In the **status bar**
    at the very bottom of the window, read its length (e.g. `Length = 1.0385 m`).
    Then click the lower curve.
15. To check the closed contour: top menu **Concept → Surfaces From Edges** →
    click the upper curve, hold **Ctrl** and click the lower curve →
    in Details View, **Edges** should show `2` → **Apply** → **Generate**.
    → A grey filled profile appears. If it does, the contour is closed and has no gaps.
16. In the tree, expand **1 Part, 1 Body** and click the **Surface Body**.
    In Details View, look at the **Surface Area** value (if this property is shown).

| Profile | Upper edge length | Lower edge length | Area | Chord |
|---|---|---|---|---|
| NACA 4412 | 1.0385 m | 1.0095 m | 0.08199 m² | 1.000 m |
| NACA 2412 | 1.0281 m | 1.0135 m | 0.08177 m² | 1.000 m |
| NACA 0012 | 1.0198 m | 1.0198 m | 0.08170 m² | 1.000 m |

The 4th decimal may differ slightly, because DesignModeler fits a spline through the points.
**A value about 1000 times too large (1038 m) means the units were set to millimetres.**

17. **File → Close DesignModeler**, then **File → Save** in Workbench.

## F. Report back

- Did it work? → Write "import OK" and the length/area values you read.
- Got an error or something looks different? → Take a screenshot of the screen
  and paste it into the Claude Code window (**Ctrl+V**).

---

### Alternative: SpaceClaim (only if DesignModeler does not work)

1. Right-click **Geometry** → **New SpaceClaim Geometry…**
2. **Insert** tab → **File** → select
   `naca4412_c1m_closedTE_spaceclaim.txt` → **Open**.
3. Select both curves (Ctrl+click) → **Design** tab → **Fill** → a surface is created.
4. **Measure** tab → **Measure** → click a curve: compare its length with the table.

### Next step (after the import test)

In the real CFD geometry, no surface is created from the airfoil. Instead, a C-type
far field (≈ 20c) is drawn and the airfoil is cut out of it. That is the first job
of Phase 1 (NACA 0012 baseline).
