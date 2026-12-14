"""
AI-FOIL - Adim 45
Agac tabanli (Tree-Based) ML modelleri:
    - Random Forest Regressor
    - Gradient Boosting Regressor (GBDT, MultiOutputRegressor ile)
Hem Random Split (%80/%20) hem de Profile Holdout (NACA 2412 disarida) ile test edilir.
"""

import pandas as pd
from sklearn.ensemble import GradientBoostingRegressor, RandomForestRegressor
from sklearn.metrics import mean_absolute_error, r2_score, root_mean_squared_error
from sklearn.model_selection import train_test_split
from sklearn.multioutput import MultiOutputRegressor

df = pd.read_csv("data/processed/cfd_results.csv")
df = df[df["converged"] == True].copy()

FEATURES = ["m", "p", "t", "alpha"]
TARGETS = ["CL", "CD", "Cm"]

# Agac tabanli modeller olceklemeye (StandardScaler) ihtiyac duymaz;
# cunku mesafe yerine "esik degerden buyuk/kucuk" sorulariyla bolme yaparlar.
models = {
    "RandomForest": RandomForestRegressor(
        n_estimators=200,
        random_state=42,
    ),
    "GBDT": MultiOutputRegressor(
        GradientBoostingRegressor(
            n_estimators=150,
            learning_rate=0.05,
            max_depth=3,
            random_state=42,
        )
    ),
}


def evaluate(model_name, model, X_tr, y_tr, X_te, y_te, split_name):
    model.fit(X_tr, y_tr)
    pred = model.predict(X_te)
    for i, col in enumerate(TARGETS):
        mae = mean_absolute_error(y_te[:, i], pred[:, i])
        rmse = root_mean_squared_error(y_te[:, i], pred[:, i])
        r2 = r2_score(y_te[:, i], pred[:, i])
        print(f"{split_name:16s} | {model_name:12s} | {col:2s} | MAE={mae:.5f} | RMSE={rmse:.5f} | R2={r2:+.4f}")


X = df[FEATURES].to_numpy()
y = df[TARGETS].to_numpy()

# 1. Random Split (%80 train / %20 test, Adim 44 ile ayni random_state=42)
X_tr, X_te, y_tr, y_te = train_test_split(X, y, test_size=0.2, random_state=42)

# 2. Profile Holdout (NACA 0012 & 4412 ile egit, hic gormedigi NACA 2412'yi tahmin et)
train_mask = df["airfoil"] != "NACA 2412"
test_mask = df["airfoil"] == "NACA 2412"

print("AI-FOIL | ADIM 45: AGAC TABANLI ML SONUCLARI (RF & GBDT)")
print("-" * 80)
for name, mdl in models.items():
    evaluate(name, mdl, X_tr, y_tr, X_te, y_te, "Random Split")
print("-" * 80)
for name, mdl in models.items():
    evaluate(name, mdl, X[train_mask], y[train_mask], X[test_mask], y[test_mask], "Holdout (2412)")
print("-" * 80)
