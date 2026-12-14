"""
AI-FOIL - Adim 44
Baseline ML modelleri: Linear Regression ve Polynomial Regression (degree=2).
Hem Random Split hem de Profile Holdout (NACA 2412 disarida) ile test edilir.
"""

import numpy as np
import pandas as pd
from sklearn.linear_model import LinearRegression
from sklearn.metrics import mean_absolute_error, r2_score, root_mean_squared_error
from sklearn.model_selection import train_test_split
from sklearn.pipeline import make_pipeline
from sklearn.preprocessing import PolynomialFeatures, StandardScaler

df = pd.read_csv("data/processed/cfd_results.csv")
df = df[df["converged"] == True].copy()

FEATURES = ["m", "p", "t", "alpha"]
TARGETS = ["CL", "CD", "Cm"]

models = {
    "Linear": make_pipeline(StandardScaler(), LinearRegression()),
    "Poly(deg=2)": make_pipeline(StandardScaler(), PolynomialFeatures(2), LinearRegression()),
}

def evaluate(model_name, model, X_tr, y_tr, X_te, y_te, split_name):
    model.fit(X_tr, y_tr)
    pred = model.predict(X_te)
    for i, col in enumerate(TARGETS):
        mae = mean_absolute_error(y_te[:, i], pred[:, i])
        rmse = root_mean_squared_error(y_te[:, i], pred[:, i])
        r2 = r2_score(y_te[:, i], pred[:, i])
        print(f"{split_name:16s} | {model_name:11s} | {col:2s} | MAE={mae:.5f} | RMSE={rmse:.5f} | R2={r2:+.4f}")

X = df[FEATURES].to_numpy()
y = df[TARGETS].to_numpy()

# 1. Random Split (%80 train / %20 test)
X_tr, X_te, y_tr, y_te = train_test_split(X, y, test_size=0.2, random_state=42)

# 2. Profile Holdout (0012 & 4412 ile egit, hic gormedigi 2412'yi tahmin et)
train_mask = df["airfoil"] != "NACA 2412"
test_mask = df["airfoil"] == "NACA 2412"

print("AI-FOIL | BASELINE ML SONUCLARI")
print("-" * 78)
for name, mdl in models.items():
    evaluate(name, mdl, X_tr, y_tr, X_te, y_te, "Random Split")
print("-" * 78)
for name, mdl in models.items():
    evaluate(name, mdl, X[train_mask], y[train_mask], X[test_mask], y[test_mask], "Holdout (2412)")
print("-" * 78)