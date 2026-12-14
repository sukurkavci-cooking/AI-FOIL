# AI-FOIL: Terimler Sözlüğü (Glossary)

Bu dosya, proje boyunca karşılaştığımız **geometri**, **aerodinamik / ANSYS Fluent**, **Python** ve **VS Code / Git** terimlerini tek yerde toplamak için oluşturulmuştur. GitHub reposuna da dahil edilecektir.

---

## 1. Geometri ve NACA Terimleri

| Terim | Açıklama |
|---|---|
| **Chord (`c`)** | Veter uzunluğu. Hücum kenarı (LE) ile arka kenar (TE) arasındaki düz çizgi uzunluğu. Projemizde `c = 1.0 m`. |
| **`m` (Maximum Camber)** | Maksimum kambur. Orta iskelet eğrisinin (*camber line*) veter çizgisinden en fazla ne kadar saptığı (`c`'ye oranı). Örn. `NACA 4412` → `4 / 100 = 0.04` (`%4`). `NACA 0012` → `0.00` (simetrik). |
| **`p` (Max Camber Position)** | Maksimum kamburun konumu. En yüksek kamburun hücum kenarından ne kadar geride olduğu (`c`'ye oranı). Örn. `NACA 4412` → `4 / 10 = 0.40` (`%40 chord`). |
| **`t` (Maximum Thickness)** | Maksimum kalınlık. Üst ve alt yüzey arasındaki en kalın mesafe (`c`'ye oranı). Örn. `NACA 4412` → `12 / 100 = 0.12` (`%12`). |
| **LE (Leading Edge)** | Hücum kenarı. Akışın profile ilk çarptığı ön uç (`x = 0, y = 0`). |
| **TE (Trailing Edge)** | Arka kenar / firar kenarı. Akışın profilden ayrıldığı arka uç (`x ≈ c`). |
| **Open TE vs. Closed (Sharp) TE** | Orijinal NACA kalınlık formülünde son katsayı `-0.1015` olduğu için `x/c = 1`'de `2.520 mm` açıklık kalır (*Open TE*). Katsayı `-0.1036` yapıldığında arka kenar tam `0 mm` kapanır (*Closed / Sharp TE*, Fluent C-mesh standardımız). |
| **Cosine Spacing** | Noktaların `x` boyunca eşit aralıklı değil, `0.5 * (1 - cos(beta))` ile LE ve TE bölgelerinde daha sık, orta kısımda daha seyrek yerleştirilmesi. |
| **Selig Format (`.dat`)** | XFOIL gibi panel kodlarının beklediği normalize (`x/c, y/c`) koordinat sırası: `TE → Upper → LE → Lower → TE`. |

---

## 2. Aerodinamik ve ANSYS Fluent Terimleri

| Terim | Açıklama |
|---|---|
| **`alpha` (`α`) / AoA** | *Angle of Attack* — Hücum açısı. Veter çizgisi ile gelen serbest akış arasındaki açı (derece cinsinden `-4°` … `+12°`). |
| **`Re` (Reynolds Number)** | Atalet kuvvetlerinin viskoz kuvvetlere oranı: `Re = (rho * U_inf * c) / mu`. Projemizde `Re = 500,000`. |
| **`rho` (`ρ`)** | Akışkan yoğunluğu. ANSYS Fluent varsayılan deniz seviyesi havası: `1.225 kg/m³`. |
| **`mu` (`μ`)** | Dinamik viskozite. ANSYS Fluent varsayılan sabit hava değeri: `1.7894e-5 Pa·s`. |
| **`U_inf` (`U∞`)** | Serbest akış hızı (*free-stream velocity*). `Re = 500,000` için `7.3037 m/s`. |
| **`u_x` ve `u_y`** | Serbest akış hızının yatay (`U_inf * cos(alpha)`) ve düşey (`U_inf * sin(alpha)`) bileşenleri. Mesh'i döndürmeden tek mesh üzerinde farklı AoA'ları koşmak için Fluent *Velocity Inlet*'e girilir. |
| **`CL`, `CD`, `Cm (c/4)`** | Taşıma katsayısı (*Lift*), sürükleme katsayısı (*Drag*) ve veter dörtte bir noktasına (`c/4 = 0.25 m`) göre yunuslama moment katsayısı (*Pitching Moment*). |
| **`converged` (Yakınsama Durumu)** | Çözücünün (Fluent veya XFOIL) artıklarının (*residuals*) ve `CL/CD` geçmişinin kararlı bir değere oturup oturmadığını gösteren `True/False` bayrağı. Yakınsamayan vakalar tablodan silinmez, `converged = False` olarak kaydedilir. |
| **`iterations` ve `runtime`** | Çözümün tamamlanması için gereken iterasyon sayısı ve bilgisayar saatine göre geçen süre (*wall-clock time*, saniye). |
| **XFOIL 6.99** | MIT (Mark Drela) tarafından geliştirilen, potansiyel akış (*panel method*) ile etkileşimli sınır tabaka (*integral boundary-layer*) denklemlerini birlikte çözen hızlı 2D profil analiz çözücüsü. Fluent CFD sonuçlarımız için hızlı referans sağlar (CFD yerine geçmez). |
| **`PANE` / `PPAR` (Paneling)** | Kanat yüzeyi üzerindeki noktaları eğriliğe duyarlı panellere bölen XFOIL komutu (projemizde `200` panel). |
| **`VISC` ve `Ncrit = 9`** | XFOIL'de viskoz sınır tabaka çözümünü açan komut ve laminerden türbülansa doğal geçiş için kullanılan standart `e^N` zarf eşiği (`Ncrit = 9`, düşük türbülanslı rüzgâr tüneli / serbest uçuş standardı). |
| **Aerodynamic Polar** | Bir kanat profilinin farklı hücum açılarındaki (`alpha`) `CL`, `CD` ve `Cm` eğrilerinin toplu tablosu ve grafiği. |
| **Analysis Type (`2D` vs `3D`)** | Workbench'te *Geometry* hücresinin özelliğidir. Geometri editörü açılmadan önce `2D` seçilmezse ANSYS Meshing ve Fluent 3 boyutlu (`3ddp`) modda açılır ve düzlemsel 2D yüzeyi kabul etmez. |
| **`Concept → 3D Curve`** | DesignModeler'da dışarıdan `(x, y, z)` koordinat dosyası okuma aracı. Analizimiz 2D olsa bile DesignModeler'da ayrı bir "2D Curve from File" komutu yoktur; dosyadaki tüm noktalarda `z = 0` verdiğimiz için oluşan eğri tam `XY` düzlemine oturur. |
| **`Concept → Surfaces From Edges`** | Seçilen kenarlar arasında kapalı bir düzlem yüzey (*Surface Body*) örer. Uçlar arasında en ufak boşluk varsa hata verir; bu yüzden koordinatların sızdırmaz (kapalı) geldiğini doğrulamak için kullanılır. |
| **Watertight Geometry / Closure Check** | "Su sızdırmaz" geometri: yüzeyde hiç boşluk veya delik yoktur. 2D'de karşılığı *closed contour* (kapalı kontur): üst ve alt eğri hücum ve arka kenarda kopukluk olmadan birleşir. Kontrol işlemine *closure (watertight) check* denir; bizde `Surfaces From Edges` ile yapılır. |
| **Gap / Leak** | Kenarlar arasındaki istenmeyen boşluk. Mesh'te hataya ya da akışın geometri içine "sızmasına" yol açar. |
| **Fluid Domain (Akış Alanı)** | CFD'de mesh atılan bölge kanadın içi değil, etrafındaki havanın aktığı dış bölgedir. Gerçek CFD geometrisinde `~20c` C-tipi dış alan çizilip kanat bu alandan oyularak çıkarılır (*Boolean Subtract*). |
| **Wake (İz Bölgesi / Wake Hattı)** | Akışın kanat arka kenarından (`TE`) ayrıldıktan sonra arkada bıraktığı hız kayıplı, girdaplı ve türbülanslı iz bölgesi. `TE`'den çıkışa uzanan `y = 0` hattına yapılan sık mesh, sürükleme (`CD`) doğruluğu için kritiktir. |
| **Stagnation Point / Line (Durma Noktası / Hattı)** | Gelen akışın kanat hücum kenarına (`LE`) dik çarpıp hızının sıfıra düştüğü (`V = 0`, basıncın maksimuma çıktığı) nokta ve o noktaya doğru gelen merkez akım çizgisi. |
| **Structured C-Mesh & Projection** | Yüzeyi `Tools → Projection` ile 4 kenarlı bloklara bölerek, üçgen yerine akış yönünü takip eden düzgün dörtgen (*quad*) hücreler örme tekniği. |
| **Named Selections (Sınır İsimleri)** | ANSYS Meshing'de kenarlara verilen etiketler (`inlet`, `outlet`, `airfoil`). Fluent bu isimleri okuyarak sınır koşullarını (*Velocity Inlet*, *Pressure Outlet*, *Wall*) otomatik tanır. |
| **Face Meshing (Mapped Quad Mesh)** | 4 kenarlı yüzey bloklarında üçgen hücre kullanımını yasaklayıp karşı kenarları birebir eşleştiren %100 dörtgen (*structured quad*) ağ kuralı. |
| **Edge Sizing (`Behavior: Hard` & `Bias Factor`)** | Bir kenarın kaç hücreye bölüneceğini (`Number of Divisions`) ve hücrelerin hangi uca doğru ne oranda sıklaşacağını (`Bias Factor`, en büyük / en küçük hücre oranı) belirler. `Behavior: Hard` seçildiğinde ANSYS bu sayıyı kendi başına değiştiremez. |
| **`y⁺` (*y-plus*)** | Kanat duvarına yapışık ilk mesh hücresinin merkez mesafesinin (`y`) sınır tabaka ölçeğine göre boyutsuz ölçüsü: `y⁺ = (rho * u_tau * y) / mu` (`u_tau = sqrt(tau_w / rho)`). Projemizde (`Re = 5×10⁵`) `k-ω SST` için `y⁺ ≈ 1` (`Δy₁ ≈ 0.055 mm`, `Bias Factor = 40000`) hedeflenir; çözüm sonrası Fluent `Wall Yplus` grafiğiyle doğrulanır. |
| **Viskoz Alt Tabaka (*Viscous Sublayer*) & *Wall Function*** | Duvar dibindeki `0 < y⁺ < 5` ince katmanı viskoz alt tabakadır; sürtünme sürüklemesi (`CD`) ve akım ayrılması burada doğar. Kaba duvar (`y⁺ > 30`, *Wall Function*) duvar dibini ampirik formülle tahmin eder; ince duvar (`y⁺ ≈ 1`) ise doğrudan çözer. |

---

## 3. Python, VS Code ve Git Terimleri

| Terim | Açıklama |
|---|---|
| **`np.radians(alpha)`** | Derece cinsinden açıyı radyana çevirir (`np.cos` ve `np.sin` radyan beklediği için). |
| **`np.hypot(dx, dy)`** | İki bileşenden Öklid mesafesini / hipotenüsü hesaplar: `sqrt(dx² + dy²)`. |
| **`np.interp(xs, x, y)`** | Verilen `(x, y)` noktaları arasında lineer enterpolasyon yaparak yeni `xs` noktalarındaki `y` değerlerini bulur. |
| **`pandas` `DataFrame` (`df`)** | Excel/CSV benzeri satır ve sütunlardan oluşan tablo yapısı. |
| **VS Code `M` (Turuncu)** | *Modified* — Dosya son Git kaydından beri değiştirilmiş demek (hata değildir). |
| **VS Code `U` (Yeşil)** | *Untracked* — Henüz Git geçmişine eklenmemiş yeni oluşturulmuş dosya. |
| **`NaN` (*Not a Number*) ve `isna()`** | Tabloda boş / eksik sayısal hücreyi ifade eder (örneğin yakınsamayan bir koşuda hesaplanamayan `CL`). `df[col].isna().any()` sütunda boş hücre var mı diye bakar. |
| **`np.isfinite(...)`** | Değerlerin `NaN` veya sonsuz (`inf`) olmadığını, geçerli bir sayı olduğunu kontrol eder. |
| **`df.duplicated(subset=...)`** | Belirtilen anahtar sütunlara göre tabloda aynı vakanın iki kez yazılıp yazılmadığını kontrol eder. |
| **`subprocess.run(...)`** | Python içinden dış bir programı (`xfoil.exe` gibi) arka planda çalıştırıp ona klavye komutları göndermeye ve çıktısını okumaya yarayan standart modül. |
| **`tempfile.mkdtemp()`** | İşlem sırasında geçici, kısa yollu bir çalışma klasörü açar; iş bitince silinir (XFOIL'in uzun dosya yollarını kesmesini önler). |

---

## 4. Veri Seti ve Machine Learning (ML) Terimleri

| Terim | Açıklama |
|---|---|
| **Dataset Schema (Veri Şeması)** | Sonuç tablosunun hangi sütunlardan, hangi sırayla ve hangi kurallarla oluşacağını belirleyen standart yapı (projemizde 14 sütun). |
| **Metadata (Üst Veri)** | Aerodinamik çıktıların (`CL, CD, Cm`) hangi koşullarda üretildiğini tarif eden kimlik sütunları (`airfoil, m, p, t, alpha, Re, mesh, model, converged`). |
| **Surrogate Model (Vekil Model)** | CFD verisiyle eğitilip yeni `(m, p, t, alpha)` girdileri için `CL, CD, Cm` değerlerini çok hızlı tahmin eden Machine Learning modeli. |
| **Feature Matrix (`X`) & Target (`y`)** | ML modeline verilen girdi sütunları (`X = [m, p, t, alpha]`) ve modelin tahmin etmeye çalıştığı çıktı sütunları (`y = CL, CD, Cm`). |
| **Random Split (Rastgele Bölme)** | 27 satırlık veriyi karıştırıp %80 eğitim / %20 test diye rastgele ayırma. Aynı profilin komşu açıları eğitimde kaldığı için kolaydır. |
| **Profile Holdout (Profil Dışarıda Bırakma)** | Bir kanat profilinin **tüm 9 açısını** test setine ayırıp modeli kalan 2 profille eğitme (örn. 0012 ve 4412 ile eğitip hiç görmediği 2412'yi tahmin ettirme). |
| **`MAE`, `RMSE`, `R²`** | *Mean Absolute Error* (ortalama mutlak hata, fiziksel birimle), *Root Mean Squared Error* (büyük hataları daha çok cezalandırır) ve *R²* (`1.0`'a ne kadar yakınsa model veriyi o kadar iyi açıklar). |
