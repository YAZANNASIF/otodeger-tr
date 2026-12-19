# 52 bin araç ilanından bir fiyat tahmin sistemine: OtoDeğer TR
Türkiye'de ikinci el bir aracın ilan fiyatını hangi özelliklerle tahmin edebiliriz? Bu derste soruyu yalnızca bir modelle değil, PostgreSQL ile çalışan bir uygulamayla ele aldım.

## İlanlar PostgreSQL’de
Kaynak Aralık 2025 döneminde toplanmış 52.051 Türkiye ilanıydı. Seçtiğim araç alanlarındaki eksikler, geçersiz satırlar ve tekrarlar çıkarıldığında 51.013 ilan kaldı. Araç tiplerini ayrı tabloda, ilanları yıl, kilometre ve fiyat bilgileriyle ayrı tabloda sakladım. Eğitim için JOIN yapan bir SQL görünümü kullandım.

## Tahmin geri yazılıyor
Türkçe arayüzde araç özellikleri seçilince Random Forest modeli bir ilan fiyatı tahmin ediyor. Uygulama sonucu Türk lirasıyla gösteriyor. Aynı anda model sürümü, araç bilgileri ve sonuç PostgreSQL’e yazılıyor. Böylece sayfayı yeniden açınca tahmini geçmişte bulabiliyorum.

## Model ne kadar iyi?
Benzer ilan gruplarını ayırarak 40.813 ilanla eğittim ve 10.200 ilanla test ettim. Ortalama mutlak hata 106.016,60 TL. Basit marka/seri/yıl ortanca referansının hatası 146.793,58 TL. Bu sonuçlar tek aylık bir kesit için geçerli. Canlı piyasa değerini, pazarlığı ya da gerçekleşmiş satış fiyatını tahmin ettiğimi söyleyemem.

## Sonraki adım
Bir sonraki iyileştirme, daha yeni ilanlarla zamana göre test etmek ve hata farkını araç segmentlerine göre ölçmek.

Veri: Melek, Melek ve Güvercin’in [Aralık 2025 ilan verisi](https://github.com/masoudmaleki/used-car-temporal-ml#6-licence-and-citation), CC BY 4.0. Taslak hazırlığında yapay zekâ desteği kullanılmıştır; yayımlamadan önce kendi çalışma ve gözlemlerinizi ekleyin.
