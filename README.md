# AI-FOIL: 2D NACA Airfoil Aerodynamic Surrogate Modeling (CFD + ML)

An aerospace engineering project combining **2D RANS CFD (ANSYS Fluent)** and **Machine Learning** to build a fast surrogate model that predicts lift ($C_L$), drag ($C_D$), and quarter-chord pitching moment ($C_m$) coefficients of 2D NACA 4-digit airfoils with uncertainty quantification.

---

## 1. Project Overview

High-fidelity CFD simulations provide accurate aerodynamic coefficients, but running full parametric sweeps across airfoil geometries and angles of attack is computationally expensive (~2 minutes per 2D RANS case). **AI-FOIL** builds an end-to-end reproducible workflow:

1. **Parametric Geometry (`src/naca.py`, `src/validate_geometry.py`, `src/export_fluent.py`):**
   - NACA 4-digit generator with cosine spacing and closed sharp trailing edge (`a4 = -0.1036`).
   - 14 automated geometric checks and direct ANSYS DesignModeler export (`_upper.txt` / `_lower.txt`).
2. **Reference & CFD Dataset (`src/build_case_matrix.py`, `src/run_xfoil.py`, `src/process_fluent_results.py`):**
   - **Airfoils:** NACA 0012, NACA 2412, NACA 4412 ($c = 1.0\text{ m}$).
   - **Flow Conditions:** $Re = 5 \times 10^5$, $\alpha \in [-4^\circ, +12^\circ]$ in $2^\circ$ steps (**27 Fluent cases** + **27 XFOIL 6.99 cases**, `27/27` converged).
   - **CFD Setup:** 2D steady incompressible RANS (`k-ω SST`), structured C-mesh ($\sim 20c$ far field, $y^+ \approx 1$, verified via 3-level mesh independence: Coarse ~16.2k / Medium 36k / Fine ~81k), fixed mesh with rotated inlet velocity $(u_x, u_y)$.
3. **Surrogate Modeling (`src/ml_baseline.py`, `src/ml_trees.py`, `src/ml_gpr.py`, `src/ml_predict.py`):**
   - Continuous physical feature space: $X = [m, p, t, \alpha]$ (no categorical airfoil IDs).
   - Targets: $y = [C_L, C_D, C_m]$.
   - Evaluated under both **Random Split (80/20)** and **Profile Holdout (Leave-One-Airfoil-Out: NACA 2412 completely unseen)**.

---

## 2. CFD vs. XFOIL Comparison

![Fluent vs XFOIL Polars](results/cfd_vs_xfoil_polars.png)

![Fluent Drag Polar and L/D](results/cfd_drag_polar.png)

- Fully turbulent `k-ω SST` predicts systematically higher $C_D$ than free-transition XFOIL (`Ncrit = 9`) at $Re = 5 \times 10^5$, as expected in the transitional Reynolds regime.
- At $\alpha = 12^\circ$, ANSYS Fluent captures deep stall on NACA 0012 ($C_L = 0.313$, $C_D = 0.121$), whereas XFOIL remains attached.

---

## 3. Surrogate Model Results

### Profile Holdout (Unseen Airfoil: NACA 2412)

| Model | $C_L$ (MAE / $R^2$) | $C_D$ (MAE / $R^2$) | $C_m$ (MAE / $R^2$) |
|---|---|---|---|
| Linear Regression | 0.0850 / +0.937 | 0.0083 / +0.287 | 0.0216 / -2.344 |
| Polynomial (`deg=2`) | 0.0792 / +0.952 | 0.0066 / +0.542 | 0.0216 / -2.332 |
| Random Forest | **0.0662** / +0.947 | 0.0039 / +0.472 | **0.0047 / +0.635** |
| Gradient Boosting (GBDT) | 0.0862 / +0.878 | 0.0058 / -0.742 | 0.0070 / +0.471 |
| **Gaussian Process (GPR)** | 0.0825 / **+0.961** | **0.0025 / +0.825** | 0.0409 / -10.455 |

![GPR Holdout NACA 2412 with Uncertainty](results/gpr_holdout_2412.png)

### Key Engineering Findings
- **Best $C_L$ & $C_D$ Generalization:** GPR (`Matérn ν=2.5 + WhiteKernel`) achieves $R^2 = +0.961$ on $C_L$ and $R^2 = +0.825$ on $C_D$ (`MAE = 24.6 drag counts`) for an unseen airfoil.
- **Uncertainty Awareness:** GPR automatically scales its predictive uncertainty $\sigma$ from `0.009` (known airfoils in Random Split) to `0.329` (unseen NACA 2412 in Holdout).
- **Feature Collinearity Effect on $C_m$:** With only NACA 0012 $(m=0, p=0)$ and NACA 4412 $(m=0.04, p=0.4)$ in training, $m$ and $p$ are perfectly collinear, causing distance-based/linear models to shift $C_m$ on NACA 2412 $(m=0.02, p=0.4)$. Tree averaging (Random Forest) mitigates this ($R^2 = +0.635$).
- **Inference Speedup:** Predicting a full 9-angle polar for an unseen airfoil (e.g., NACA 3412 or NACA 1412) takes **~10 ms** versus **~18 minutes** in ANSYS Fluent (~100,000× speedup).

---

## 4. Blind Validation (Unseen Airfoil: NACA 3412, $\alpha = 4^\circ$)

To verify real-world generalization beyond the 27-case dataset, the trained GPR surrogate was used to predict a brand-new, unseen airfoil (**NACA 3412**, $m=0.03, p=0.40, t=0.12$) at $\alpha = 4^\circ$ ($Re = 5 \times 10^5$) in **10 ms**, and then validated independently with a fresh **ANSYS Fluent (`k-ω SST`, Fine ~81k C-mesh)** simulation:

| Coefficient | GPR Surrogate (10 ms) | ANSYS Fluent (Fine 81k) | Absolute Error | Relative Error | Inside $\pm 2\sigma$ (95% CI)? |
|---|---|---|---|---|---|
| **$C_L$** | $+0.6978 \pm 0.0032$ | **$+0.6993$** | `0.0015` | **0.22%** | Yes |
| **$C_D$** | $0.01549 \pm 0.00011$ | **$0.01542$** | `0.00007` *(0.7 drag counts)* | **0.47%** | Yes |
| **$C_m$** | $-0.0624 \pm 0.0184$ | **$-0.0590$** | `0.0034` | **5.7%** | Yes |

All three aerodynamic coefficients fall within GPR's predicted $\pm 2\sigma$ confidence interval, with sub-1% error on both $C_L$ and $C_D$.

---

## 5. Repository Structure

```text
AI-FOIL/
├── data/
│   ├── raw/                  # Raw ANSYS Design Points & XFOIL polars
│   └── processed/            # Clean 27-case CFD & XFOIL datasets, Fluent geometry files
├── docs/                     # Geometry conventions, CFD playbook, glossary, research codex
├── models/                   # Saved GPR surrogate (gpr_surrogate.joblib)
├── results/                  # Polars, drag polar, and GPR uncertainty plots
├── src/                      # Geometry, XFOIL, Fluent post-processing, and ML scripts
└── requirements.txt          # Pinned Python dependencies
```

---

## 6. Quick Start

```powershell
# 1. Activate virtual environment
.\.venv\Scripts\Activate.ps1

# 2. Validate geometry pipeline
python src\validate_geometry.py

# 3. Train & evaluate models
python src\ml_baseline.py
python src\ml_trees.py
python src\ml_gpr.py

# 4. Predict a new unseen NACA 4-digit airfoil in milliseconds
python src\ml_predict.py 3412
```
