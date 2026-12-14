"""
AI-FOIL - Adim 43
27 vakalik Fluent CFD veri setini ML icin inceler:
    Girdiler (X) : m, p, t, alpha
    Hedefler (y) : CL, CD, Cm
"""
""" Metin etiketi yerine fiziksel parametreleri uzayi (m,p,t ve aci(alpha) ile temsil ederiz.) FEATURE SPACE
Kural: Surrogate ML modellerine girdi olarak airfoil metin kimliği ("NACA 0012,NACA 2412 NACA 4412") verilmez.
Bunun yerine sürekli(continuous) fiziksel geometri ve akis parametreleri (m,p,t,alpha) verilir. Bu sayede model genelleme yapabilir ve yeni airfoil geometri ve aci kombinasyonlarini tahmin edebilir.

Mühendislik Gerekcesi: Metin etiketleri (categorical IDs ) modeli yalnizca egitimdeki 3 profile kilitler.Sürekli(kesintisiz) (m,p,t,alpha)
uzayi ise modelin daha önce hic görmedigi bir ara NACA profili (örnegin NACA 2412 disari birakildiginda) icin CL,CD,Cm tahmin etmesini saglar. Bu nedenle ML girdileri olarak metin etiketleri yerine fiziksel parametreler kullanilir,
Genelleme yapabilmesini saglar.

"""

import pandas as pd

df = pd.read_csv("data/processed/cfd_results.csv")

# Sadece yakinsayan satirlari al (bizde 27/27 True)
df_clean = df[df["converged"] == True].copy()

FEATURES = ["m", "p", "t", "alpha"]
TARGETS = ["CL", "CD", "Cm"]

X = df_clean[FEATURES]
y = df_clean[TARGETS]

print("AI-FOIL | ML VERI KESFI")
print("-" * 58)
print(f"Toplam ornek : {len(df_clean)} satir")
print(f"Girdiler (X) : {FEATURES} -> sekil {X.shape}")
print(f"Hedefler (y) : {TARGETS} -> sekil {y.shape}")
print("-" * 58)
print("\n1. Girdi ve Hedef Ozeti (min / mean / max / std):")
print(df_clean[FEATURES + TARGETS].describe().loc[["min", "mean", "max", "std"]].round(4))

print("\n2. Korelasyon (Girdiler vs Hedefler):")
corr = df_clean[["m", "p", "alpha"] + TARGETS].corr().loc[["m", "p", "alpha"], TARGETS]
print(corr.round(3))
print("-" * 58)