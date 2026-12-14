"""
AI-FOIL - Adim 46
Ana Surrogate Model: Gaussian Process Regression (GPR)
    - Her hedef (CL, CD, Cm) icin ayri StandardScaler + GPR pipeline'i
    - Random Split (%80/%20) ve Profile Holdout (NACA 2412 disarida) testi
    - Holdout tahminleri + +-2*sigma belirsizlik grafigi (results/gpr_holdout_2412.png)
    - Tum 27 vaka ile egitilmis nihai modelin kaydi (models/gpr_surrogate.joblib)
"""

import warnings
import joblib
import matplotlib
matplotlib.use("Agg")
import matplotlib.pyplot as plt
import numpy as np
import pandas as pd
from sklearn.exceptions import ConvergenceWarning
from sklearn.gaussian_process import GaussianProcessRegressor
from sklearn.gaussian_process.kernels import ConstantKernel, Matern, WhiteKernel
from sklearn.metrics import mean_absolute_error, r2_score, root_mean_squared_error
from sklearn.model_selection import train_test_split
from sklearn.pipeline import make_pipeline
from sklearn.preprocessing import StandardScaler

warnings.filterwarnings("ignore", category=ConvergenceWarning)

df = pd.read_csv("data/processed/cfd_results.csv")
df = df[df["converged"] == True].copy()

FEATURES = ["m", "p", "t", "alpha"]
TARGETS = ["CL", "CD", "Cm"]

X = df[FEATURES].to_numpy()
y = df[TARGETS].to_numpy()


def build_gpr():
    # Matern(nu=2.5): fiziksel aerodinamik egriler icin puruzsuz ama esnek cekirdek
    # WhiteKernel: kucuk sayisal gurultuyu (yakinsama farklari) yakalar
    kernel = (
        ConstantKernel(1.0, (1e-2, 1e3))
        * Matern(length_scale=np.ones(len(FEATURES)), length_scale_bounds=(1e-2, 1e2), nu=2.5)
        + WhiteKernel(noise_level=1e-4, noise_level_bounds=(1e-7, 1e-1))
    )
    return make_pipeline(
        StandardScaler(),
        GaussianProcessRegressor(
            kernel=kernel,
            normalize_y=True,
            n_restarts_optimizer=8,
            random_state=42,
        ),
    )


def fit_and_predict_gpr(X_tr, y_tr, X_te):
    means = np.zeros((len(X_te), len(TARGETS)))
    stds = np.zeros((len(X_te), len(TARGETS)))
    fitted = {}
    for i, col in enumerate(TARGETS):
        pipe = build_gpr()
        pipe.fit(X_tr, y_tr[:, i])
        X_te_scaled = pipe.named_steps["standardscaler"].transform(X_te)
        mu, sigma = pipe.named_steps["gaussianprocessregressor"].predict(
            X_te_scaled, return_std=True
        )
        means[:, i] = mu
        stds[:, i] = sigma
        fitted[col] = pipe
    return means, stds, fitted


def print_scores(split_name, y_true, y_pred, y_std):
    for i, col in enumerate(TARGETS):
        mae = mean_absolute_error(y_true[:, i], y_pred[:, i])
        rmse = root_mean_squared_error(y_true[:, i], y_pred[:, i])
        r2 = r2_score(y_true[:, i], y_pred[:, i])
        mean_sig = y_std[:, i].mean()
        print(
            f"{split_name:16s} | GPR | {col:2s} | "
            f"MAE={mae:.5f} | RMSE={rmse:.5f} | R2={r2:+.4f} | ort.sigma={mean_sig:.5f}"
        )


# 1. Random Split (%80 / %20, Adim 44-45 ile ayni random_state=42)
X_tr, X_te, y_tr, y_te = train_test_split(X, y, test_size=0.2, random_state=42)
rs_pred, rs_std, _ = fit_and_predict_gpr(X_tr, y_tr, X_te)

# 2. Profile Holdout (NACA 2412 tamamen gizli)
train_mask = df["airfoil"] != "NACA 2412"
test_mask = df["airfoil"] == "NACA 2412"
ho_pred, ho_std, _ = fit_and_predict_gpr(X[train_mask], y[train_mask], X[test_mask])

print("AI-FOIL | ADIM 46: GAUSSIAN PROCESS REGRESSION (GPR) SONUCLARI")
print("-" * 88)
print_scores("Random Split", y_te, rs_pred, rs_std)
print("-" * 88)
print_scores("Holdout (2412)", y[test_mask], ho_pred, ho_std)
print("-" * 88)

# 3. Holdout (NACA 2412) +-2*sigma Belirsizlik Grafigi
alphas_2412 = df.loc[test_mask, "alpha"].to_numpy()
y_true_2412 = y[test_mask]

fig, axes = plt.subplots(1, 3, figsize=(14, 4.4))
for i, col in enumerate(TARGETS):
    ax = axes[i]
    ax.fill_between(
        alphas_2412,
        ho_pred[:, i] - 2 * ho_std[:, i],
        ho_pred[:, i] + 2 * ho_std[:, i],
        alpha=0.22,
        color="tab:green",
        label="GPR ±2σ (95% guven)",
    )
    ax.plot(alphas_2412, ho_pred[:, i], "o-", color="tab:green", lw=2, label="GPR Tahmini")
    ax.plot(alphas_2412, y_true_2412[:, i], "s--", color="tab:blue", lw=1.8, label="Gercek Fluent")
    ax.set_title(f"NACA 2412 Holdout | {col}", fontweight="bold")
    ax.set_xlabel("alpha (deg)")
    ax.set_ylabel(col)
    ax.grid(True, alpha=0.35)
    if i == 0:
        ax.legend(fontsize=8)

fig.suptitle("AI-FOIL | GPR Profile Holdout (NACA 2412 Hic Gorulmedi) + ±2σ Belirsizlik", fontsize=12)
fig.tight_layout()
fig.savefig("results/gpr_holdout_2412.png", dpi=200, bbox_inches="tight")
plt.close(fig)

# 4. Tum 27 Vaka ile Nihai Surrogate Modeli Egit ve Kaydet
final_models = {}
for i, col in enumerate(TARGETS):
    pipe = build_gpr()
    pipe.fit(X, y[:, i])
    final_models[col] = pipe

joblib.dump(
    {"features": FEATURES, "targets": TARGETS, "models": final_models},
    "models/gpr_surrogate.joblib",
)
print("Grafik kaydedildi : results/gpr_holdout_2412.png")
print("Model kaydedildi  : models/gpr_surrogate.joblib")