# Yol haritası

<div dir="ltr">

[English](https://github.com/aytacengin/OSDSS/blob/main/ROADMAP.md) · **Türkçe** · [简体中文](https://github.com/aytacengin/OSDSS/blob/main/ROADMAP.zh.md) · [हिन्दी](https://github.com/aytacengin/OSDSS/blob/main/ROADMAP.hi.md) · [العربية](https://github.com/aytacengin/OSDSS/blob/main/ROADMAP.ar.md)

</div>

Bu sıra teslim tarihi vaadi değildir; destek kanıt incelemesine ve katkıcıların uygunluğuna bağlıdır.

**Tamamlanan temel:** açık depo/GPLv3; 11 servis modülü tanımı; kumandalar hariç 59 drone kod profili; çevrimdışı CLI, profil kontrolü ve testler; beş dilde belgeler, formlar ve önce çalışan dil kontrolü; ASCII kimlik; özel dosyaları dağıtmadan yerel PDF/PCB indeksleme; 12 dilde katalog etiketleri. [İlk test çalışması](https://github.com/aytacengin/OSDSS/actions/runs/47543513334) geçti. Ortak taşıma sözleşmeleri ve sentetik kimlik/yeniden bağlantı modeli hazır.

**Deneysel entegrasyon hazır:** Seçili DJI Service Tool bileşenleri kaynak ve bağımlılık bilgileriyle aktarıldı. Seri/COM ve LibUSB bağlantıları açık uç nokta seçimi, sınırlı I/O ve model sorgusu sağlar; simüle sürücülerle test edilir. Air 2/Air 2S kamera kimliği salt okunur; WM231 `factory.img` ve WM232 `cali.img` ayrı referans arşivlerindedir. İndeksli parametre sayma/okuma/listeleme/yedekleme ve metadata, kabul yanıtı, geri okuma denetimli tek sayısal değer yazma uygulanmıştır; CLI deneme profilleri WM231, WM232, WM162 ve WA140'tır. WM162 kaynak test bağlamında normal sıfır-noktası gimbal merkezleme vardır; genel/gelişmiş kalibrasyondan ayrıdır. API, seçim, zaman aşımı ve bağlantı kopması belgelenmiş; tekrarlanabilir çevrimdışı testler eklenmiştir. [Normal servisler](docs/normal-services.tr.md), [Air referans dosyaları](docs/air-camera-files.tr.md).

**Sıradaki doğrulama:** Tam model/firmware için ayrı cihaz raporları topla; OSDSS içinde hiçbir bileşim cihaz üzerinde doğrulanmış değildir. Otomatik yeniden bağlantı/mod geçişi çalışma kodunu mevcut çevrimdışı oturum modelinden ayrı uygula ve doğrula. Her yeni bileşenin kaynağını, bağımlılıklarını ve dağıtım koşullarını aktarımdan önce incele.

**Batarya tanılaması hazır:** CP2112/SBS salt okuma altyapısı, üç okuma profili (`sbs`, `bq40z50`, `battery-killer-reference`), son iki profilde hücre gerilimlerini okuma, durum yorumlama ve yerel JSON/CSV raporları uygulanmıştır. Bu profiller batarya/BMS modelini veya firmware'i tespit etmez ve donanım uyumluluğu kanıtı değildir. Batarya parametrelerine yazma, Unseal ve PF temizleme henüz uygulanmamıştır. [Batarya servisleri](docs/battery-service.tr.md).

**Koşullu BMS yeniden başlatma hazır:** Yalnız `bq40z50` profili, açık onay, işlem anında eşleşen TI bq40z50-R2 kimlik/firmware kontrolü ve mevcut UNSEALED/FULL ACCESS servis erişimiyle çalışır. Kilitli/bilinmeyen/desteklenmeyen durumda istek gönderilmez. Tek istek vardır, otomatik tekrar yoktur; taşıma kabulü `unverified`, belirsiz sonuç `unknown` kalır. Testler simülasyondur; cihaz üzerinde veya tüm DJI bataryaları için destek doğrulanmamıştır. Cihazın bildirdiği kimlik özel firmware’i ayırt edemez.

**Bekleyen modüller:** genel standart gimbal uygulaması ve bitiş kanıtı; uygulanan gelişmiş relay akışında tam model/firmware ve mod ön koşullarını doğrulama, izleme iptalinden ayrı cihaz tarafı durdurma; modele özel fabrika giriş/çıkışı ve son kontrol; hata teşhisi, tam 10016 onarımı ve onarım sonrası temizleme; mevcut parametre okuma/tek sayısal yazma için tam model/firmware cihaz doğrulaması ve daha geniş metadata kapsamı; bağımsız Vision/ToF; önce firmware sürümü sonra özgün paket güncellemesi. NFZ/irtifa ve FCC için desteklenen ayarlar/yetkili arayüzler incelenecek. Kart/model/revizyon/format/izin eşleşmeleri, modele özel batarya servisleri için kesin batarya/BMS/firmware eşleştirmesi ve cihaz doğrulaması ile diğer uygulama mesajlarının çevirisi bekliyor.

**İlk kütüphane sürümü:** temiz kurulum, açık API ve model/firmware kapsamı, değişiklik notları, sınırlar ve kanıtlar; isteğe bağlı PCB bileşenli kaynak/kütüphane yayını. Genel arayüz ve EXE daha sonra tasarlanıp sınanacak. `0.1.0.dev0` geliştirme işaretidir, kararlı servis sürümü değildir.

PCB'de tıklama, tam net vurgusu, mantıksal çizgiler, kaynak katmanları, arama/kaydırma/yakınlaştırma hazır. Yüz/aynalama yorumu ve daha fazla format doğrulanmayı bekliyor.

Deneysel gelişmiş kalibrasyon, Android kaynağından aktarılan motoru ve kumandada mevcut `127.0.0.1:40007` relay servisini kullanır. CLI deneme profilleri WM231, WM232, WM162 ve WA140'tır; donanım desteği iddiası değildir. Fiziksel konum yönergeleri olaylarla iletilir. İptal, cihazın durduğunu onaylamadan izlemeyi bırakır; cihaz tarafı `cancel` planlanmış durumdadır. OSDSS içinde hiçbir model/firmware bileşimi donanımda doğrulanmamıştır. [Gelişmiş kalibrasyon rehberi](docs/advanced-gimbal.tr.md).
