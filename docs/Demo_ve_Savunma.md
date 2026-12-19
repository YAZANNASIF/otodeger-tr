# İki dakikalık demo ve savunma

**00:00 – 00:20 | Arayüz.** “Merhaba, ben Yazan Nasif. OtoDeğer TR, Türkiye’de Aralık 2025 dönemine ait ikinci el araç ilan fiyatını tahmin eden bir eğitim projesidir. Yaptığım tahmin satış fiyatı veya güncel piyasa değeri değildir.”

**00:20 – 00:55 | Araç seçimi.** Bir marka, seri, model, yıl ve kilometre seç. Fiyatı tahmin et. “Formda veritabanında bulunan araçları seçebiliyorum. Tahmin butonuna bastığımda Python modeli fiyatı hesaplıyor ve model sürümüyle birlikte PostgreSQL’e kaydediyor.” İlk tahmin numarasını oku.

**00:55 – 01:30 | Kalıcı kayıt.** Sayfayı yenile veya Tahmin geçmişi’nden satırı aç. Sonra pgAdmin’de son tahmin sorgusunu çalıştır. “Arayüzü yenilesem de aynı kimliğe sahip kayıt burada duruyor. Eğitim için de Python doğrudan JOIN içeren SQL görünümünden veriyi alıyor.”

**01:30 – 02:00 | Model ölçümü.** Model bölümündeki sayıları göster. “Aynı veya çok benzer ilanların eğitim ve test arasında karışmasını önlemek için grup bazlı ayırdım. Modeli seri ve model yılı medyanıyla karşılaştırdım. MAE, ortalama mutlak hatayı TL olarak ifade ediyor. Veri tek bir döneme ait olduğu için ileriki aylardaki performansı ölçmedim.”

Kayıt başlamadan veritabanı parolası girilmiş olsun. Parolayı videoda göstermeyin.

## Savunma
- **Neden PostgreSQL?** Araç tipi ve ilanların bire-çok ilişkisi var. Yabancı anahtar geçersiz referansları önler; bileşik indeks, araç ve yıl filtresini destekler.
- **Neden CSV/XLSX üzerinden model eğitmedin?** Kaynak dosya yalnızca ilk içe aktarımda kullanılır. Python eğitim satırlarını SQL ile veritabanından okur.
- **Neden regresyon?** Hedef parasal ve sayısal bir değerdir, sınıf etiketi değildir.
- **Neden Random Forest?** Karar ağaçlarının birleşimi, kilometre ve model yılı gibi girdilerin doğrusal olmayan etkilerini öğrenebilir. Eğitim fiyatları log ölçeğine çevrilir; sonuç tekrar TL’ye döner.
- **Neden referans model?** Karmaşık modelin anlamlı olup olmadığını basit bir seri/yıl medyanına karşı görürüz.
- **Veri büyük mü?** 52.051 ham kayıt var. Temiz sayıyı ve iki bölümü arayüzde göster. Veriyi çoğaltmadım.
- **Neden şimdiki fiyat değil?** Kaynak Aralık 2025 ilanları, gerçek satış veya güncel piyasa gözlemi değil. Hasar, kondisyon ve pazarlık bu sürümde yok.
- **Neden aynı ilanlar iki sette karışmıyor?** Tam tekrarlar temizlendi. Aynı araç özellikleri ve 5.000 km bandı aynı gruba atanır; gruplar kümeler arasında bölünmez. Aynı fiziki aracı farklı kayıtlarla kesin olarak tespit ettiğimizi iddia etmiyoruz.
- **İndeks modeli iyileştiriyor mu?** Tahmin hatasını doğrudan değiştirmez. Etkisini filtreli JOIN'in çalışma planı ve okuduğu sayfalarla inceliyoruz.
