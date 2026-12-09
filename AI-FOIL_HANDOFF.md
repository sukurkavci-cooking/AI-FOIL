# AI-FOIL: Project Handoff and Continuation Guide

**Purpose:** Reference for continuing AI-FOIL in a new session (Claude Code in
Claude Desktop, the terminal, VS Code, or another assistant). Records the goal,
confirmed setup, completed work, the current stopping point, and next actions.

**Last handoff update:** 9 December 2026 (Claude Code session)
**Local project directory:** `C:\AI-FOIL`
**Operating system:** Windows 11
**Python environment:** Python 3.14.10 in `.venv`
**Study plan:** `AI-FOIL Çalışma Planı ve Yol Haritası.pptx` (in the user's Downloads folder).
Its key decisions are summarised in Section 7.

---

## 1. Project purpose

AI-FOIL is an aerospace engineering research and portfolio project combining
**CFD (ANSYS Fluent)** and **Machine Learning**: an ML surrogate that predicts
CL, CD and Cm of 2D NACA airfoils from ANSYS Fluent data.

Workflow: parameterise geometry in Python → export to ANSYS → validate one
Fluent case against experiment → automate the case matrix → build a dataset →
train and test surrogate models → publish a reproducible GitHub repository.

### Scientific boundary

**No CFD or ML results have been generated yet.** Only the geometry pipeline is
complete. Do not invent simulation results, model accuracy, aerodynamic trends
or conclusions. Label future work as planned until it is actually done and checked.

`practice/sample_cfd_results.csv` and the CL/CD/Cm numbers in `practice/*.py`
are **made-up Python practice values**. They must never be used as data.

---

## 2. User and working preferences

- Fourth-year Aeronautical Engineering student (ESOGÜ).
- Strong working knowledge of ANSYS Fluent; beginner in Python and ML.
- Prefers Turkish explanations with English technical terms.
- Needs explicit, beginner-friendly UI directions ("open this, drag that, click this").
- Each step should include complete code, save instructions, run command and
  expected output in one response.
- Inspect files before editing; do not repeat completed work.
- Never claim a step succeeded without an actual check.
- Ask before git operations that publish or rewrite history, and before moving
  or deleting user files.
- Finds the terminal hard to read; prefers Claude Code inside Claude Desktop
  (Code tab) or Markdown files previewed in VS Code (Ctrl+Shift+V).

---

## 3. Confirmed local setup

### Git and GitHub

- Local folder `C:\AI-FOIL` is a git repository (branch `main`).
- Remote: `origin` = `https://github.com/sukurkavci-cooking/AI-FOIL.git`,
  **Private**. Pushing works with the Windows Git Credential Manager.
- Do not change repository visibility without explicit permission.
- `.gitignore` excludes `.venv/`, `__pycache__/`, `ansys/`, and ANSYS case/mesh files.

### Python

- `.venv` is based on Python 3.14.10. Activate in PowerShell:

```powershell
.\.venv\Scripts\Activate.ps1
```

  If activation is blocked: `Set-ExecutionPolicy -Scope Process -ExecutionPolicy Bypass`.
- Installed packages (checked 9 Dec 2026) and pinned in `requirements.txt`:
  numpy 2.5.5, pandas 3.1.2, scipy 1.18.1, matplotlib 3.11.2,
  scikit-learn 1.9.1, joblib 1.6.0. **Do not reinstall by default.**

### ANSYS

- ANSYS 2025 R1 installed (`AWP_ROOT251 = C:\Program Files\ANSYS Inc\v251`).
- Workbench projects are saved in `C:\AI-FOIL\ansys\` (git-ignored).

---

## 4. Project structure (as of 9 Dec 2026)

```text
C:\AI-FOIL
├── AI-FOIL_HANDOFF.md        this file
├── requirements.txt
├── .gitignore
├── ansys/                    Workbench projects (git-ignored)
├── data/
│   ├── raw/                  (empty, for raw CFD outputs)
│   └── processed/
│       ├── naca4412_coordinates.csv      Step 25 record (open TE)
│       └── fluent/                       ANSYS import files (closed TE)
│           └── naca{0012,2412,4412}_c1m_closedTE_{designmodeler.txt,spaceclaim.txt,selig.dat}
├── docs/
│   ├── geometry_conventions.md   units, ordering, trailing-edge decision
│   └── fluent_import_guide.md    step-by-step DesignModeler import test
├── models/                   (empty)
├── notebooks/                (empty)
├── practice/                 Python learning exercises, NOT part of the pipeline
├── results/
│   ├── naca4412_geometry.png
│   └── naca4412_validation.png
└── src/
    ├── naca.py               reusable NACA 4-digit generator (naca4, naca4_from_code)
    ├── airfoil_geometry.py   Step 24-25: NACA 4412 plot + CSV
    ├── airfoil_data.py       Step 23: parameter summary
    ├── validate_geometry.py  Step 26: 14 geometry checks
    ├── export_fluent.py      ANSYS geometry export
    └── calculations.py       calculate_reynolds()
```

Run all scripts from the project root, for example `python src/validate_geometry.py`.

---

## 5. Completed work: confirmed milestones

| Step | Work | Evidence |
|---|---|---|
| Setup | Git, private GitHub repo, `.venv`, packages, VS Code | Checked 9 Dec |
| 23 | `airfoil_data.py`: NACA 4412 parameters | Run by user |
| 24 | `airfoil_geometry.py`: NACA equations, cosine spacing, plot | Plot checked |
| 25 | CSV export, 399 points (200 upper + 199 lower) | Terminal output |
| 26 | `validate_geometry.py`: **14/14 checks passed** | Run 9 Dec |
| 27 | `naca.py` generator; reproduces the Step 25 CSV exactly (difference 0.0) | Run 9 Dec |
| 28 | `export_fluent.py`: NACA 0012/2412/4412, closed TE, DesignModeler / SpaceClaim / Selig | Files checked: LE/TE endpoints shared exactly |
| 29 | Trailing-edge decision: **closed (sharp)**, recorded in `docs/geometry_conventions.md` | Decided 9 Dec |
| 30 | Repo cleanup: practice scripts moved to `practice/`, `requirements.txt`, `.gitignore`, git init and push | 2 commits pushed |

Step 26 results (NACA 4412 CSV): maximum thickness 12.018 %, maximum camber
4.000 % at 40.19 % chord; x range −0.000298 to 1.000167 m (normal for a cambered
NACA airfoil); open-TE gap 2.520 mm; area 0.08249 m².

The original Step 26 code in the previous handoff would have **failed** its
strict `0 ≤ x ≤ 1` check. The current script uses a justified tolerance.

---

## 6. Exact current stopping point

**Last completed:** Step 30. The geometry pipeline is finished and pushed to GitHub.

**In progress (user's task):** ANSYS import test following
`docs/fluent_import_guide.md`. Import
`data/processed/fluent/naca4412_c1m_closedTE_designmodeler.txt` into
DesignModeler (Workbench, Analysis Type 2D, units Meter) and check:

| Profile | Upper edge | Lower edge | Area | Chord |
|---|---|---|---|---|
| NACA 4412 | 1.0385 m | 1.0095 m | 0.08199 m² | 1.000 m |
| NACA 2412 | 1.0281 m | 1.0135 m | 0.08177 m² | 1.000 m |
| NACA 0012 | 1.0198 m | 1.0198 m | 0.08170 m² | 1.000 m |

The import format has **not yet been confirmed** in ANSYS on this machine.
Ask the user for the result (values or a screenshot) before marking it done.

**Offered next Python tasks (the user has not chosen yet):**
1. 27-case parameter file (3 airfoils × 9 angles of attack), see slide 9.
2. Dataset schema / empty results table with all metadata columns.
3. XFOIL comparison runs for the same 27 cases. Ask before downloading XFOIL.

---

## 7. Study plan summary (from the .pptx)

- **Airfoils:** NACA 0012, 2412, 4412. **Chord** 1 m. **Re = 5×10⁵.**
- **AoA:** −4° to 12° in 2° steps (9 angles) → **27 Fluent cases**, plus 27 XFOIL cases.
- **CFD:** 2D steady incompressible RANS, k-ω SST (Transition SST for comparison),
  C-type far field ≈ 20c, y⁺ ≈ 1, AoA set through the inlet velocity direction
  (same mesh for all angles). Cm about c/4.
- **Quality gates:** (1) 3-level mesh independence, (2) convergence (residuals and
  flat CL/CD history), (3) validation of NACA 0012 against experiment and XFOIL.
- **Automation:** template case + parameter CSV + PyFluent or journal loop +
  extraction + converged flag.
- **Dataset columns:** `airfoil, m, p, t, alpha, Re, mesh, model, CL, CD, Cm,
  converged, iterations, runtime`. Failed or unconverged cases are recorded, not dropped.
- **ML:** inputs m, p, t, α (not airfoil ID). Baseline linear/polynomial →
  Random Forest/GBDT → Gaussian Process (main). Random split + **profile
  holdout**. Metrics MAE, RMSE, R² (treat MAPE on CD with care).
- **7-day plan:** D1 NACA 0012 baseline → D2 mesh independence → D3 Python
  automation → D4 27 cases + XFOIL → D5 data check, polars, baseline regression
  → D6 GP + holdout → D7 GitHub README.
- **Risks:** transition at Re 5×10⁵ (SST may over-predict CD), steady RANS near
  stall (10–12°), small dataset, 16 GB laptop.
- **AI-FOIL 2.0 (optional):** parametric geometry, multi-fidelity, active learning, Cp(x) prediction.
- References: Abbott & von Doenhoff (1959); Sheldahl & Klimas (1981); Menter (1994);
  Langtry & Menter (2009); Drela (1989); Rumsey et al. (2024, PALMO).

---

## 8. Starting a new session

**Claude Code in Claude Desktop (recommended):** open Claude Desktop → **Code**
tab → select the folder `C:\AI-FOIL` → paste:

> AI-FOIL projesine devam ediyoruz. Hiçbir şeyi değiştirmeden önce
> `AI-FOIL_HANDOFF.md`, `docs/` klasöründeki dosyaları ve `git log` çıktısını oku.
> Sonra nerede kaldığımızı özetle.

Sessions started in the terminal do not appear in the Desktop app, and Desktop
chats do not appear in the Code tab. This file and the git history carry the context.

Quick environment check (no reinstalling):

```powershell
cd C:\AI-FOIL
.\.venv\Scripts\Activate.ps1
python --version                       # Python 3.14.10
python src/validate_geometry.py        # ALL VALIDATION CHECKS PASSED!
git status                             # clean, branch main
```

---

## 9. Status summary

| Item | Status |
|---|---|
| Environment, packages, Git, private GitHub repo | Done |
| NACA geometry generation and CSV (Steps 23–25) | Done |
| Geometry validation (Step 26) | **Done: 14/14** |
| ANSYS export files, 3 airfoils, closed TE | Done |
| Trailing-edge decision | Done: closed |
| ANSYS import test | **In progress (user)** |
| NACA 0012 Fluent baseline and validation | Not started |
| Mesh independence | Not started |
| Case automation (journal / PyFluent) | Not started |
| 27-case CFD dataset | Not started; no results |
| XFOIL comparison data | Not started |
| ML surrogate | Not started; no results |
| README / publication | Not started |
