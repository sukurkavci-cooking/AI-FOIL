"""
AI-FOIL - Adim 32
Fluent CFD ve XFOIL sonuclari icin ortak 14 sutunluk veri semasi (dataset schema),
dogrulama fonksiyonu ve bos Fluent sonuc sablonu.
"""

import numpy as np
import pandas as pd

# Calisma planindaki 14 standart sutun
DATASET_COLUMNS = [
    "airfoil",
    "m",
    "p",
    "t",
    "alpha",
    "Re",
    "mesh",
    "model",
    "CL",
    "CD",
    "Cm",
    "converged",
    "iterations",
    "runtime",
]

METADATA_COLUMNS = [
    "airfoil", "m", "p", "t", "alpha", "Re", "mesh", "model", "converged"
]
KEY_COLUMNS = ["airfoil", "alpha", "Re", "mesh", "model"]


def validate_dataset(df, allow_empty=False):
    """Tablonun 14 sutunluk AI-FOIL kurallarina uyup uymadigini kontrol eder."""
    errors = []

    # 1. Sutun isimleri ve sirasi dogru mu?
    if list(df.columns) != DATASET_COLUMNS:
        errors.append("Sutun isimleri veya sirasi DATASET_COLUMNS ile eslesmiyor.")
        return errors

    # 2. Tablo bos mu?
    if len(df) == 0:
        if not allow_empty:
            errors.append("Tablo bos (allow_empty=False).")
        return errors

    # 3. Kimlik/ust-veri sutunlarinda bos (NaN) hucre var mi?
    for col in METADATA_COLUMNS:
        if df[col].isna().any():
            errors.append(f"'{col}' sutununda eksik (NaN) deger var.")

    # 4. Yakinsayan (converged == True) vakalarda CL, CD, Cm gecerli mi ve CD > 0 mi?
    conv = df[df["converged"] == True]
    if len(conv) > 0:
        for col in ["CL", "CD", "Cm"]:
            if not np.isfinite(conv[col]).all():
                errors.append(f"Yakinsayan satirlarda gecersiz '{col}' degeri var.")
        if (conv["CD"] <= 0).any():
            errors.append("Yakinsayan satirlarda CD > 0 olmalidir.")

    # 5. Ayni vaka iki kez yazilmis mi?
    if df.duplicated(subset=KEY_COLUMNS).any():
        errors.append("Ayni (airfoil, alpha, Re, mesh, model) satiri tekrar ediyor.")

    return errors


if __name__ == "__main__":
    template_path = "data/processed/cfd_dataset_template.csv"

    # Bos (0 satir, 14 sutun) Fluent sonuc sablonunu olustur ve kaydet
    empty_df = pd.DataFrame(columns=DATASET_COLUMNS)
    empty_df.to_csv(template_path, index=False)

    # Geri okuyup semayi test et
    check_df = pd.read_csv(template_path)
    errors = validate_dataset(check_df, allow_empty=True)

    print("AI-FOIL | DATASET SEMASI VE BOS FLUENT SABLONU")
    print("-" * 58)
    print(f"Sablon dosyasi : {template_path}")
    print(f"Sutun sayisi   : {len(check_df.columns)}")
    print(f"Satir sayisi   : {len(check_df)} (henuz Fluent sonucu yok)")
    print(f"Hata sayisi    : {len(errors)}")
    print("-" * 58)
    if len(errors) == 0:
        print("SCHEMA VALIDATION PASSED!")
    else:
        print("HATALAR:", errors)