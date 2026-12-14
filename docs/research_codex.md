# AI-FOIL: Aero-ML Research Codex & Engineering Ledger

Bu dosya, **AI-FOIL** projesinin yalnızca kod çıktısını değil, arkasındaki **mühendislik kararlarını, bilimsel dürüstlük kurallarını ve potansiyel bildiri / makale araştırma sorularını** (UHUK, AIAC, AIAA Student Conference veya TÜBİTAK 2209-A / bitirme tezi formatına uygun biçimde) kayıt altına alan yaşayan araştırma defteridir.

> [!IMPORTANT]
> **Bilimsel Sınır (Güncel Durum):** Parametrik geometri hattı ([naca.py](file:///c:/AI-FOIL/src/naca.py), [validate_geometry.py](file:///c:/AI-FOIL/src/validate_geometry.py), [export_fluent.py](file:///c:/AI-FOIL/src/export_fluent.py)), 27 vakalık parametre matrisi ([build_case_matrix.py](file:///c:/AI-FOIL/src/build_case_matrix.py)), XFOIL 6.99 referans koşuları (`27/27` yakınsama) ve NACA 0012 için 3 seviyeli ağ bağımsızlığı (`Coarse ~16.2k / Medium 36k / Fine ~81k`, `α = 4°`) tamamlanmıştır. Ana 27 vakalık Fluent CFD veri seti ve Machine Learning modelleri henüz tamamlanmamıştır.

```mermaid
flowchart LR
    G["Parametric Geometry (m, p, t, Closed TE)"] --> M["Fixed C-Mesh + Inlet Velocity Rotation (u_x, u_y)"]
    M --> D["Quality Gates & Zero-Censorship Dataset (converged flag)"]
    D --> ML["Physics-Parameterized ML Surrogate & Profile Holdout"]
```

---

## 1. Metodolojik Mühendislik Kuralları (*"Neden Böyle Yaptık?"*)

### M1 — Keskin Arka Kenar Standardı (`Closed TE`, `a4 = -0.1036`)
- **Kural:** Tüm Fluent ve karşılaştırma geometrilerinde orijinal açık arka kenar (`a4 = -0.1015`, `c = 1 m` için `2.520 mm` açıklık) yerine modifiye edilmiş keskin arka kenar (`a4 = -0.1036`, `0 mm` açıklık) kullanılır ([geometry_conventions.md](file:///c:/AI-FOIL/docs/geometry_conventions.md)).
- **Mühendislik Gerekçesi:** Açık arka kenar, C-tipi yapısal ağda (*structured C-mesh*) arka kenar arkasında küt taban (*blunt base*) hücreleri gerektirir; bu da hem ağ çarpıklığını (*skewness*) artırır hem de ağ bağımsızlığı (*mesh independence*) çalışmasını karmaşıklaştırır.
- **Bilimsel Sınırlılık (Makalede Belirtilecek):** Şekil farkı çok küçüktür (`~0.13% c` mertebesinde ve arka kenara odaklanır); `CL` ve `Cm` üzerindeki etkisi ihmal edilebilir düzeyde beklenirken `CD` hafifçe etkilenebilir. Abbott & von Doenhoff (1959) ve Sheldahl & Klimas (1981) deney modellerinin sonlu arka kenar kalınlığına sahip olduğu validasyon bölümünde açıkça not edilmelidir.

### M2 — Kalınlığın Kambur Eğrisine Dik Uygulanması ve `x` Sınır Toleransı
- **Kural:** Standart NACA 4-haneli tanımı gereği kalınlık dağılımı `yt`, kambur eğrisine dik açıyla (`theta`) eklenir; bu nedenle kamburlu profillerde `x` koordinatı `[0, c]` aralığının biraz dışına taşar (örn. NACA 4412 için `-0.000298 m` ile `1.000167 m`).
- **Mühendislik Gerekçesi:** Geometri doğrulama scripti ([validate_geometry.py](file:///c:/AI-FOIL/src/validate_geometry.py)) katı `0 <= x <= c` kontrolü yapsaydı geçerli kamburlu NACA profillerini hatalı biçimde reddederdi. Bu nedenle fiziksel olarak gerekçelendirilmiş tolerans (`TOL_BOUNDS`) kullanılır.

### M3 — Sabit Ağda Hız Vektörü Döndürme (`u_x = U_inf cos α`, `u_y = U_inf sin α`)
- **Kural:** Hücum açısı (`alpha`) kanat geometrisini döndürerek değil, aynı sabit C-mesh üzerinde serbest akış hız bileşenlerini döndürerek verilir ([build_case_matrix.py](file:///c:/AI-FOIL/src/build_case_matrix.py)).
- **Mühendislik Gerekçesi:** Her açı için ayrı geometri ve ayrı mesh üretmek hem hesaplama maliyetini artırır hem de mesh farklılıklarından kaynaklanan yapay sayısal gürültüyü (*remeshing noise*) aerodinamik trendlere karıştırır. Tek mesh üzerinde çalışmak tüm 9 açıyı (`-4° … +12°`) aynı ayrıklaştırma hatası altında tutar.

### M4 — Yakınsamayan Koşuların Silinmemesi (*Zero-Censorship Rule*, `converged = False`)
- **Kural:** Çözücü (ANSYS Fluent veya XFOIL) özellikle yüksek hücum açılarında (`10°–12°` stall civarı) yakınsamazsa o satır veri setinden **asla silinmez**; `converged = False` bayrağıyla ve eksik aerodinamik çıktılar `NaN` bırakılarak tabloda tutulur.
- **Mühendislik Gerekçesi:** Başarısız koşuları silmek *survivorship bias* (sağkalım yanlılığı) yaratır ve steady RANS modelinin fiziksel/sayısal sınırlarını gizler. Yakınsama oranı (`converged == True` yüzdesi) ve başarısızlık sınırları ayrı bir bulgu olarak raporlanır.

### M5 — Metin Etiketi Yerine Fiziksel Parametre Uzayı (`(m, p, t, α)` Feature Space)
- **Kural:** Surrogate ML modellerine girdi olarak `airfoil` metin kimliği (`"NACA 0012"`, `"NACA 4412"`) **verilmez**; bunun yerine kesintisiz (*continuous*) fiziksel geometri ve akış parametreleri `(m, p, t, alpha)` kullanılır.
- **Mühendislik Gerekçesi:** Metin etiketleri (*categorical IDs*) modeli yalnızca eğitimdeki 3 profile kilitler. Kesintisiz (*continuous*) `(m, p, t, alpha)` uzayı ise modelin daha önce hiç görmediği bir ara NACA profiline (örneğin NACA 2412 dışarıda bırakıldığında) genelleme yapabilmesini sağlar.

### M6 — Değerlendirme Disiplini: Random Split vs. Profile Holdout *(Planlanan)*
- **Kural:** Model başarımı yalnızca rastgele veri bölme (*random split*) ile değil, bir kanat profilinin tüm açılarını test setine ayıran **Profile Holdout** (*Leave-One-Airfoil-Out*) stratejisiyle de ölçülecektir.
- **Metrik Notu:** `MAE`, `RMSE` ve `R²` kullanılacaktır. `CD` çok küçük bir sayı olduğu için (`~0.006–0.025`) `MAPE` yüzdesel olarak aşırı büyüyebilir; bu yüzden `CD` hatası mutlaka mutlak hata (`MAE` / drag counts, `1 count = 1e-4`) ile birlikte yorumlanacaktır.

---

## 2. Aday Araştırma Soruları (*Candidate Research Questions — Planlanan*)

> [!NOTE]
> Bu sorular henüz veri üretilmeden önce **hipotez** olarak tanımlanmıştır; CFD ve XFOIL verileri tamamlandıkça sonuçlara göre güncellenecektir.

1. **RQ1 (Genelleme Boşluğu):** *27 vakalık kompakt bir 2D RANS veri setinde (`Re = 5×10⁵`), rastgele bölme (*random split*) ile profil bazlı dışarıda bırakma (*profile holdout*) arasındaki doğruluk farkı ne kadardır; Gaussian Process regresyonu Linear/Polynomial ve ağaç tabanlı modellere (RF/GBDT) kıyasla interpolasyon/ekstrapolasyonda ne kadar avantaj sağlar?*
2. **RQ2 (Geçiş Fiziği ve Sürükleme Farkı):** *Orta-düşük Reynolds sayısında (`Re = 5×10⁵`), tam türbülanslı `k-ω SST` RANS modeli, serbest geçişli `XFOIL` (`Ncrit = 9`) ve (opsiyonel) `Transition SST` arasında özellikle sürükleme katsayısı (`CD`) açısından nasıl bir sistematik fark oluşur?*
3. **RQ3 (Belirsizlik Farkındalığı):** *Gaussian Process vekil modelinin tahmin belirsizliği (`σ`), yüksek hücum açısındaki akım ayrılması bölgesini (`10°–12°`) ve eğitimde görülmemiş profil bölgelerini güvenilir biçimde işaretleyebiliyor mu?*

---

## 3. Aday Bildiri / Makale İskeleti (IMRaD Outline)

| Bölüm | İçerik Planı | Projeden Karşılığı |
|---|---|---|
| **Introduction** | 2D airfoil analizinde CFD maliyeti, ML vekil modelleri, küçük veri setinde genelleme problemi | Handoff Bölüm 1 & RQ1–RQ3 |
| **Methodology** | NACA 4-digit parametrizasyonu, `Closed TE` kararı, sabit C-mesh + `u_x/u_y` döndürme, kalite kapıları, `Zero-Censorship` şeması | [geometry_conventions.md](file:///c:/AI-FOIL/docs/geometry_conventions.md), [glossary.md](file:///c:/AI-FOIL/docs/glossary.md), M1–M6 |
| **Verification & Validation** | 3 seviyeli ağ bağımsızlığı + NACA 0012 deney & XFOIL 6.99 karşılaştırması | Planlanan (Phase 1–2) |
| **Surrogate Modeling & Results** | Linear/Poly, RF/GBDT, GP karşılaştırması; Random Split vs. Profile Holdout | Planlanan (Phase 5–6) |
| **Discussion & Limitations** | `Closed TE` etkisi, `Re = 5×10⁵` geçiş rejimi, stall bölgesi (`10°–12°`), küçük örneklem (`N = 27`) | M1, M4, RQ2–RQ3 |
