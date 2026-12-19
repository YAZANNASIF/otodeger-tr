# OtoDeğer TR
**Türkiye ikinci el araç ilan fiyatı tahmin sistemi** · Veritabanı Yönetimi

Türkçe tarayıcı arayüzü, PostgreSQL ve Random Forest. Aralık 2025 ilan fiyatını **₺** cinsinden tahmin eder, her tahmini model sürümüyle birlikte veritabanına kaydeder. Canlı piyasa değeri veya gerçekleşen satış fiyatı değildir.

## Windows / VS Code kurulumu
PostgreSQL hizmetinin çalıştığından emin olun. ZIP’i açın ve VS Code → **File → Open Folder** ile `oto-deger-tr` klasörünü seçin. En kolay yol: çıkarılan klasörde **Baslat_Windows.bat** dosyasını çift tıklayın. Alternatif olarak Terminal → **New Terminal** (PowerShell):

```powershell
py -m venv .venv
.\.venv\Scripts\python.exe -m pip install -r requirements.txt
.\.venv\Scripts\python.exe baslat.py
```

Son komut PostgreSQL parolasını ister. Yazarken görünmemesi normaldir. Başarılı olunca **http://127.0.0.1:5050** açılır. İlk çalıştırma, izinli kaynak dosyayı indirip SHA-256 ile doğrular, normalizasyon tablolarını kurar, veri aktarır ve modeli eğitir. Bir sonraki açılış aynı veritabanındaki modeli kullanır. PowerShell’i açık bırakın; kapatmak için Ctrl+C. Eski `ogrenci_taslak` veritabanına dokunulmaz. Varsayılan yeni veritabanı: `otodeger_tr`. Kullanıcı hesabınızın yeni bir veritabanı oluşturma yetkisi yoksa önce pgAdmin’de `otodeger_tr` oluşturun.

Yerel PostgreSQL varsayılanı: `127.0.0.1:5432`, kullanıcı `postgres`. Farklı bir kurulum için terminalde `PGHOST`, `PGPORT`, `PGDATABASE`, `PGUSER` ortam değişkenleri ayarlanabilir. Parolayı dosyaya yazmayın. İnternet yoksa atıf sayfasındaki orijinal Aralık dosyasını güvenilir bir bağlantıda indirip `data/Aralik_2025.xlsx` olarak yerleştirin. Modeli tekrar eğitmek için `baslat.py --yeniden-egit`.

## Kullanım
1. Marka, seri, model, model yılı ve kilometre seçin.
2. **Fiyatı tahmin et** düğmesine basın. Sonuçta ₺ fiyat ve kayıt kimliği görünür.
3. Sayfayı yenileyin veya **Tahmin geçmişi** tablosundan kaydı tekrar açın.
4. **Model** bölümünde eğitim/test adetleri, MAE ve referans modelini inceleyin.
5. Son kaydı pgAdmin’de `docs/05_demo_sorgulari.sql` ile doğrulayın.

## Veri kaynağı ve sınırlar
Melek, N.; Melek, M.; Güvercin, M. [Aralık 2025 araç ilanları, replikasyon paketi](https://github.com/masoudmaleki/used-car-temporal-ml#6-licence-and-citation). December snapshot: [CC BY 4.0](https://creativecommons.org/licenses/by/4.0/). Ham dosya GitHub'a tekrar yüklenmez. İşleme: proje için gerekli araç alanları seçilir; ilan kimliği sadece satır anahtarıdır. Herhangi bir satıcı adı, telefon numarası veya adres kullanılmaz. Fiyatlar nominal TRY olarak tutulur. Tek bir dönem olduğu için gelecek aylara genelleme ölçülmemiştir.

İlan, araç tipiyle yabancı anahtar üzerinden ilişkilidir. Eğitim sorgusu `otodeger.egitim_verisi` görünümünde bu tabloları JOIN ile birleştirir. Model eğitim bitince sürüm ve ölçümler kaydedilir. Uygulama bu güvenilir yerel veritabanındaki model anlık görüntüsünü yükler; model dosyasını dışarıdan kabul etmez. Uygulama yalnızca yerel adresi dinler ve üretim internet sunucusu olarak tasarlanmamıştır.

## Dökümanlar
- [Sistem mimarisi](docs/sistem_mimarisi.svg)
- [Rapor / yöntem](docs/Proje_Raporu.md)
- [Video planı ve sunum soruları](docs/Demo_ve_Savunma.md)
- [Medium taslağı](docs/Medium_Taslagi.md)
