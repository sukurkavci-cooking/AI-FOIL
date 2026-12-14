# AI-FOIL: ANSYS CFD Playbook & Engineering Rules

Workbench 2025 R1, DesignModeler, Meshing ve Fluent kurulumlarında **neyi neden seçtiğimizi** ve simülasyonu bozabilecek kritik tuzakları özetleyen proje içi kalıcı not dosyasıdır.

> **Güncel Durum:** Şu an DesignModeler import testi aşamasındayız; henüz **hiçbir Fluent CFD sonucu üretilmemiştir**. Meshing ve Fluent kuralları uçuş öncesi (*pre-flight*) rehber olarak hazırlanmıştır.

---

## 1. Workbench & DesignModeler Kuralları (`DM-01` .. `DM-06`)

- **`DM-01` — Geometriyi Açmadan Önce `Analysis Type = 2D`:** Workbench bu ayarı aşağıdaki *Mesh* ve *Setup (Fluent)* hücrelerine en başta kilitler. `3D` unutulursa Fluent `3ddp` modda açılır ve 2D düzlemsel yüzeyi kabul etmez.
- **`DM-02` — Birim Mutlaka `Meter` Olmalı:** Koordinatlar `c = 1.0 m` ve `U_inf = 7.3037 m/s` (`Re = 500,000`) için üretilmiştir. Birim `Millimeter` kalırsa kanat `1 mm` olur ve gerçek Reynolds sayısı 1000 kat düşüp `Re = 500` çıkar.
- **`DM-03` — 2D Analizde Neden `Concept → 3D Curve` Seçiyoruz?** DesignModeler'da dışarıdan metin dosyasıyla koordinat okumanın tek komutu `3D Curve` aracıdır ("2D Curve from File" komutu yoktur). Dosyamızın 5. sütununda tüm noktalara `z = 0.0000000000` yazdığımız için eğri tam `XY` düzlemine oturur.
- **`DM-04` — Tek Çizgi Yerine Neden 2 Ayrı Eğri (`Grup 1: Üst`, `Grup 2: Alt`)?** Tek spline keskin arka kenarı (`TE`) yuvarlatabilir. İki ayrı eğri `LE (0, 0)` ve `TE (1, 0)` noktalarında net geometrik köşe (*vertex*) oluşturur; yapısal C-mesh bloklarını buralardan böleriz.
- **`DM-05` — Keskin Arka Kenar (`Closed TE`, `a4 = -0.1036`):** Orijinal NACA formülü `2.520 mm` küt açıklık bırakır. C-mesh'te küt taban arkasındaki çarpık hücreleri önlemek için `0 mm` kapalı arka kenar kullanılır.
- **`DM-06` — `Surfaces From Edges` vs. `Boolean Subtract`:** Import testinde kanadın içini `Surfaces From Edges` ile doldurmamızın tek amacı uçlarda kopukluk olmadığını doğrulamaktır. Gerçek CFD'de ise etrafa `~20c` C-tipi hava alanı çizilip kanat içinden oyulur (*Boolean Subtract*).
- **`DM-07` — Tek Dosya `self-intersecting?` Tuzağı (`*_upper.txt` & `*_lower.txt`):** DesignModeler 2025 R1'de tek `3D Curve` dosyasında uç uca birleşen 2 grup (`Group 1` + `Group 2`) verilirse geometri motoru `3D Curve operation failed (self-intersecting?)` hatası verebilir. Çözüm: Üst ve alt yüzeyi `*_upper.txt` ve `*_lower.txt` olarak **iki ayrı `Concept → 3D Curve`** işlemiyle içeri almaktır (`Add Material` ile tek gövdede birleşirler).
- **`DM-08` — Türkçe Windows Ondalık Ayracı & Dosya Adı Kontrolü:** Türkçe Windows'ta ondalık ayracı `,` ise DesignModeler noktalı (`.`) koordinatları yanlış okuyabilir; Windows Bölge Biçimi'ni **İngilizce (Amerikan)** yapmak bu riski sıfırlar. Ayrıca `_spaceclaim.txt` dosyası `3d=true` ile başladığından DesignModeler'da `Invalid Group/Id` hatası verir; DesignModeler'da daima `_upper.txt` / `_lower.txt` seçilmelidir.

---

## 2. Meshing & Sınır Tabaka Kuralları *(Planlanan)*

- **`MSH-01` — Uzak Alan (`~20c` C-Domain):** Suni blokaj (*blockage effect*) oluşmaması için C-yarıçapı ve çıkış mesafesi `~20c` seçilir.
- **`MSH-02` — İlk Hücre (`y⁺ ≈ 1`), Viskoz Alt Tabaka ve *Wall Function* Farkı:**
  - `y⁺` (*y-plus*), kanat duvarına yapışık ilk hücrenin merkez yüksekliğinin (`y`) boyutsuz ölçüsüdür: `y⁺ = (ρ · u_τ · y) / μ` (`u_τ = √(τ_w / ρ)`).
  - Duvar dibindeki `0 < y⁺ < 5` bölgesi **viskoz alt tabakadır (*viscous sublayer*)**; sürtünme sürüklemesi (`CD`) ve akım ayrılması (*stall*) burada doğar.
  - Kaba duvar (`y⁺ > 30`, *Wall Function*) duvar dibini kestirme ampirik formülle tahmin eder ve kanatlarda `CD`/ayrılma hatası üretebilir.
  - Bizim seçimimiz: `k-ω SST` modelinin duvar dibini doğrudan çözebilmesi için `y⁺ ≈ 1` (hatta `< 1`) ve büyüme oranı `≤ 1.15–1.20` hedeflenir. `Re = 5×10⁵` için `N = 90` ve `Bias Factor = 40000` ile ilk hücre kalınlığı `Δy₁ ≈ 0.055 mm` (`growth rate ≈ 1.126`) elde edilir; ilk Fluent koşusu sonrası kanat üzerindeki `Wall Yplus` grafiğiyle doğrulanır.
- **`MSH-03` — 3 Seviyeli Ağ Bağımsızlığı (TAMAMLANDI — NACA 0012, α = 4°):**
  - Coarse (`~16.2k` Quad4): `CL = 0.39368`, `CD = 0.01699`, `Cm = -0.00733` (`279` iter)
  - Medium (`36.0k` Quad4): `CL = 0.39599`, `CD = 0.01533`, `Cm = -0.00747` (`550` iter)
  - Fine (`~81.0k` Quad4): `CL = 0.40679`, `CD = 0.01431`, `Cm = -0.00601` (`500` iter)
  - **Karar:** `Medium → Fine` arasında `CD` hâlâ `%6.6` (`~10 drag count`) iyileşme gösterdiği ve `81k` çözüm süresi ~2 dk olduğu için 27 vakalık ana veri seti **`Fine (~81k)`** ağıyla koşulacaktır.
- **`MSH-04` — `Double Precision (2ddp)` Zorunluluğu:** `y⁺ ≈ 1` için ilk duvar hücresi `~55 µm` iken dış sınır `21 m` (`~400,000` kat oran) olduğundan yuvarlama hatasını önlemek için Fluent daima `Double Precision` ile başlatılır.

---

## 3. ANSYS Fluent Çözücü & Kritik Tuzaklar *(Planlanan)*

- **`FLT-01` — Pressure-Based & Sıkıştırılamaz:** `U_inf = 7.3037 m/s` → `Mach ≈ 0.021 << 0.3`; sabit `rho = 1.225 kg/m³` ve `mu = 1.7894e-5 Pa·s` kullanılır.
- **`FLT-02` — Force Report (Lift & Drag) Vektörlerini Döndürme (KRİTİK TUZAK):** Sabit mesh üzerinde akışı `α` açısıyla verdiğimiz için her `α` açısında:
  - **Drag Vector:** `(cos α, sin α)`
  - **Lift Vector:** `(-sin α, cos α)`
  girilmelidir. Varsayılan `(1, 0)` ve `(0, 1)` kalırsa eksen kuvvetleri (`Cx, Cy`) okunur!
- **`FLT-03` — Moment Center & Reference Values (KRİTİK TUZAK):** `Cm (c/4)` için **Moment Center = `(0.25, 0) m`** (varsayılan `(0, 0)` değil!), **Reference Values**: `Area = 1 m²`, `Length = 1 m`, `Velocity = 7.303673 m/s`, `Density = 1.225 kg/m³`.
- **`FLT-04` — `k-ω SST` vs. XFOIL `CD` Farkı:** Tam türbülanslı `k-ω SST`, laminer geçişi modelleyen XFOIL'den (`Ncrit = 9`) düşük açılarda daha yüksek `CD` verecektir.
- **`FLT-05` — Yakınsama & Zero-Censorship:** Sadece residual düşüşü değil, `CL/CD/Cm` monitör geçmişinin düzleşmesi şarttır. Yakınsamayan koşular silinmez (`converged = False`).
- **`FLT-06` — Moment Ekseni İşaret Kuralı (`+Z` vs. Havacılık Standardı):** Kanat burnu solda (`x = 0`), kuyruğu sağda (`x = 1`) iken burun-yukarı (*nose-up*) hareket saat yönündedir (`-Z` ekseni). Fluent varsayılan `Moment Axis = (0, 0, +1)` olduğu için ham Fluent çıktısı ters işaretlidir; standart havacılık `Cm` değeri **`Cm_aero = -Cm_fluent`** olarak alınır.

---

## 4. DesignModeler Import Doğrulama Tablosu

| Profil | Üst Kenar Uzunluğu | Alt Kenar Uzunluğu | Kapalı Alan | Chord |
|---|---|---|---|---|
| **NACA 4412** | `1.0385 m` | `1.0095 m` | `0.08199 m²` | `1.000 m` |
| **NACA 2412** | `1.0281 m` | `1.0135 m` | `0.08177 m²` | `1.000 m` |
| **NACA 0012** | `1.0198 m` | `1.0198 m` | `0.08170 m²` | `1.000 m` |
