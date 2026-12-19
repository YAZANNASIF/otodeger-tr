# OtoDeğer TR: Türkiye İkinci El Araç İlan Fiyatı Tahmini
**Ders:** Veritabanı Yönetimi · Teknik rapor

## Özet
Türkiye’de gözlenen ikinci el araç ilanlarının fiyatı, araç özellikleri kullanılarak Türk lirası cinsinden tahmin edildi. Aralık 2025 dönemindeki 52.051 ham kayıttan 51.013 geçerli ilan PostgreSQL’e alındı. Python modeli doğrudan SQL görünümünden okudu; kullanıcı formundan yapılan tahminler model sürümüyle PostgreSQL’e yazıldı. 40.813 eğitim ve 10.200 test kaydıyla Random Forest testi, 106.016,60 TL MAE verdi. Seri/yıl medyanı referansının MAE değeri 146.793,58 TL idi. Bir aylık ilan kesiti güncel piyasa fiyatı veya gerçekleşmiş satış fiyatı yerine geçmez.

## 1. Giriş
Araştırma sorusu: Marka, seri, model, model yılı, kilometre, yakıt, vites ve kasa tipinden nominal ilan fiyatı ne kadar hatayla tahmin edilebilir? Modelin tahmin hedefi ilan fiyatıdır; pazarlık sonucunu, sonraki satış işlemini ve bugünkü fiyatı ölçmez. PostgreSQL, ilişkisel model, yabancı anahtar, bileşik indeks ve kalıcı tahmin geçmişi için seçildi.

## 2. Sistem mimarisi
Tarayıcı → yerel HTTP → Flask/Python → psycopg/PostgreSQL. İşlem tek makinede çalışır. Orijinal XLSX yalnızca kurulumda temizlenip PostgreSQL’e aktarılır. Eğitim SQL görünümünden veri okur ve eğitilmiş modeli, ölçümleri ve sürümü kaydeder. Arayüz girdiyi kontrol eder, aynı sürümle fiyat üretir ve tahmini yazdıktan sonra kaydı tekrar okuyarak gösterir. Ayrı API, önbellek katmanı veya internet yayını yoktur.
![Mimari](sistem_mimarisi.svg)

## 3. Veritabanı tasarımı
| Nesne | Rol ve kısıt |
| --- | --- |
| arac_tipi | Araç özellikleri; bileşik UNIQUE ile tekrar eden araç kombinasyonlarını tekilleştirir. |
| ilan | Kaynak ilan kimliği, araç yabancı anahtarı; yıl, kilometre ve NUMERIC fiyat. |
| egitim_verisi | İlanı araç özelliklerine JOIN ile bağlayan okuma görünümü. |
| model_calismasi | Model sürümü, JSONB ölçümleri ve uygulamanın ürettiği model paketi. |
| tahmin | Kullanıcı girdisinin anlık kopyası, tahmin fiyatı, model sürümüne yabancı anahtar ve zaman. |

7.610 benzersiz araç tipi vardır. Aynı tanımı her ilan satırında tekrar tutmamak için araç tipi ayrı tabloya alınır; tahminde girilen değerler sonradan denetim için saklanır. İlan tablosunun `(arac_id, yil)` indeksi araç ve yıl filtrelerini destekler. Tek bir sıcak önbellek ölçümünde Renault Clio 2020 sorgusu her iki planda 67 kayıt döndürdü. İndeksli planda yürütme 0,884 ms; indeks taramaları oturumda kapalıyken 3,222 ms idi. Bu, küçük ve aynı makineye bağlı bir karşılaştırmadır; genel hız iddiası değildir. Sorgu planı model hatasını doğrudan değiştirmez.

## 4. Ön işleme, eğitim ve test
Eksik alanlar ve geçersiz aralıklar çıkarıldı. Seçilen otomobil kasa tipleri ile 1985–2026 model yılı, 0–600.000 km ve 50.000–15.000.000 TL fiyat sınırları uygulandı. İlan kimliği ve özellik/fiyat birleşimi ile tekrarlar çıkarıldı. İlan kimliği model girdisi değildir. Kategorik sütunlar eğitim sırasında one-hot kodlandı; seyrek kategoriler gruplanır. Model hedefi log(1+fiyat), tahmin ise ters dönüşümle TL ölçeğindedir.

Birbirine benzer araçlar aynı 5.000 km bandı ve araç özellikleri ile bir gruba alındı. Grup bazlı %80/%20 ayrım (tohum 42) kullanıldı. Bu yöntem bir sonraki aya ilişkin test değildir. Aynı satıcının tekrar ilan ettiği fiziksel aracı benzersiz araç kimliği olmadığından tam olarak ayırdığımızı ileri sürmüyoruz.

Random Forest 70 ağaç (maksimum derinlik 24, yaprakta en az 4 örnek) kullanır. Referans yalnızca eğitim setinden, en az beş örnekli marka/seri/yıl grubunun medyanını alır; grup yetersizse marka/seri, o da yoksa genel medyana döner.

## 5. Sonuç ve değerlendirme
| Ölçüm | Sonuç |
| --- | --- |
| Ham / temiz ilan | 52.051 / 51.013 |
| Eğitim / test | 40.813 / 10.200 |
| Referans MAE | 146.793,58 TL |
| Random Forest MAE | 106.016,60 TL |
| Random Forest RMSE | 311.118,00 TL |
| R² | 0,8881 |

MAE referansa göre yaklaşık %27,8 daha düşük. RMSE'nin MAE'den yüksek olması, büyük hataların kareli ölçüme daha fazla etki ettiğini gösterir. Hasar, kondisyon ve şehir bu sürümün girdileri değildir; formun desteklemediği araçlar için sonuç üretilmez. İleri çalışma: daha yeni ve ayrı tarihlerdeki izinli ilanlarla zamana göre test, segment bazında hata ölçümü ve belirsizlik aralığı kalibrasyonu. Yük arttığında önce ölçüm yapılıp katalog sorgusu ve sayfalama iyileştirilebilir.

## 6. Kurulum ve tekrar üretim
README’deki Windows / VS Code komutları ile başlatın. Referans test: Python 3.12, PostgreSQL 16.2, Flask 3.1.3, scikit-learn 1.8.0. Yerel PostgreSQL hizmeti çalışmalıdır. İlk başlatma 52.051 satırlık kaynağı doğrular ve içe aktarır; sonraki başlatmalar saklanan modeli kullanır. Uçtan uca test, geçerli form sonrası yazımı, yeniden okumayı ve geçersiz formun kayıt oluşturmamasını kontrol eder. `docs/05_demo_sorgulari.sql` pgAdmin doğrulaması içindir.

## Kaynakça
1. Melek, N., Melek, M. ve Güvercin, M. (t.y.). *Exchange Rate Pass-Through in Used Vehicle Pricing: A Temporal Machine Learning Framework with Repeated Cross-Sectional Evidence from Turkey*. Replikasyon paketi, Aralık 2025 veri dosyası. https://github.com/masoudmaleki/used-car-temporal-ml
2. PostgreSQL Global Development Group. (t.y.). *Using EXPLAIN*. https://www.postgresql.org/docs/current/using-explain.html
3. Scikit-learn developers. (t.y.). *RandomForestRegressor*. https://scikit-learn.org/stable/modules/generated/sklearn.ensemble.RandomForestRegressor.html
4. Scikit-learn developers. (t.y.). *GroupShuffleSplit*. https://scikit-learn.org/stable/modules/generated/sklearn.model_selection.GroupShuffleSplit.html
