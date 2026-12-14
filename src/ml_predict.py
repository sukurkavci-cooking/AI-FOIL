"""
AI-FOIL - Adim 47
Kaydedilmis GPR surrogate modelini (models/gpr_surrogate.joblib) yukler ve
Fluent'te hic kosulmamis yeni bir NACA 4-haneli profilin polarini
(-4 .. +12 deg) milisaniyede + +-2*sigma belirsizligiyle tahmin eder.

Kullanim:
    .\.venv\Scripts\python.exe src\ml_predict.py 3412
    .\.venv\Scripts\python.exe src\ml_predict.py 1412
"""

import sys
import time
import joblib
import numpy as np

from naca import parse_naca4

# Komut satirindan profil kodu verilmezse varsayilan olarak NACA 3412 tahmin edilir
code = sys.argv[1] if len(sys.argv) > 1 else "3412"
m, p, t = parse_naca4(code)

bundle = joblib.load("models/gpr_surrogate.joblib")
models = bundle["models"]
targets = bundle["targets"]

alphas = np.array([-4.0, -2.0, 0.0, 2.0, 4.0, 6.0, 8.0, 10.0, 12.0])
X_new = np.column_stack([
    np.full_like(alphas, m),
    np.full_like(alphas, p),
    np.full_like(alphas, t),
    alphas,
])

t0 = time.perf_counter()
preds = {}
stds = {}
for col in targets:
    pipe = models[col]
    X_scaled = pipe.named_steps["standardscaler"].transform(X_new)
    mu, sigma = pipe.named_steps["gaussianprocessregressor"].predict(
        X_scaled, return_std=True
    )
    preds[col] = mu
    stds[col] = sigma
elapsed_ms = (time.perf_counter() - t0) * 1000.0

print(f"AI-FOIL | ANLIK SURROGATE TAHMINI: NACA {code} (m={m:.2f}, p={p:.2f}, t={t:.2f})")
print(f"9 aci icin toplam tahmin suresi: {elapsed_ms:.2f} ms (ANSYS Fluent ~18 dk!)")
print("-" * 78)
print(f"{'alpha':>6s} | {'CL (±2σ)':>18s} | {'CD (±2σ)':>20s} | {'Cm (±2σ)':>18s} | {'L/D':>5s}")
print("-" * 78)
for i, a in enumerate(alphas):
    cl, cl_s = preds["CL"][i], 2 * stds["CL"][i]
    cd, cd_s = preds["CD"][i], 2 * stds["CD"][i]
    cm, cm_s = preds["Cm"][i], 2 * stds["Cm"][i]
    ld = cl / cd if cd > 0 else 0.0
    print(
        f"{a:5.1f}° | {cl:+7.4f} ± {cl_s:6.4f} | "
        f"{cd:8.5f} ± {cd_s:7.5f} | {cm:+7.4f} ± {cm_s:6.4f} | {ld:5.1f}"
    )
print("-" * 78)