# Bağlantı, cihaz oturumu ve fabrika modu

<div dir="ltr">

[English](https://github.com/aytacengin/OSDSS/blob/main/docs/transport-and-modes.md) · **Türkçe** · [简体中文](https://github.com/aytacengin/OSDSS/blob/main/docs/transport-and-modes.zh.md) · [हिन्दी](https://github.com/aytacengin/OSDSS/blob/main/docs/transport-and-modes.hi.md) · [العربية](https://github.com/aytacengin/OSDSS/blob/main/docs/transport-and-modes.ar.md)

</div>

LibUSB ve seri/COM ortak bağlantı katmanını kullanır. Fabrika moduna giriş ve çıkış, drone profillerinde ayrı tanımlanan ve henüz uygulanmamış servis yetenekleridir.

## Masaüstünde elle bağlantı seçimi

Varsayılan masaüstü arayüzü kullanılabilir tüm COM ve USB/LibUSB bağlantılarını listeler. Listeleme veya yenileme yalnız keşif yapar; model ya da firmware sorgusu göndermez. Tam bağlantıyı seçip **Bağlan** dediğinizde yalnız o cihazın model ve firmware bilgisi sorgulanır, kimliği 59 profillik katalogla eşleştirilir. Seçili bağlantı koparsa veya bulunamazsa başka cihaza geçilmez. Bir bağlantının listelenmesi cihaz desteğini kanıtlamaz; seçilmesi fiziksel kimliğini veya uzak kaynağını doğrulamaz, yazma ya da hareket izni vermez.

Teknisyen bilgisayarında servis çalışma alanının bağlantılarını yenileyin, ilgili COM veya USB/LibUSB bağlantısını seçin ve **Bağlan** deyin. Yalnız seçilen bağlantı sorgulanır. **Doğrulanmış uzak bağlantı** etiketi için kaynağı köprüyle ilişkilendiren kanıt gerekir; elle seçim tek başına yeterli değildir ve doğrulanmamış kaynak **Kaynak doğrulanmadı** olarak gösterilir. Bağlantı koptuğunda hedef başka bir cihaza geçirilmez.

Gelişmiş kalibrasyon, önceden bulunan ayrı `127.0.0.1:40007` kumanda relay'ini gerektirmeye devam eder; COM/LibUSB bağlantısı seçmek veya USB Bridge kullanmak bu relay'i oluşturmaz. Flash veya mod değişimi USB PID'sini, arayüzünü ya da COM bağlantı adresini değiştirebilir. Bu değişikliklerden sonra otomatik devam vaat edilmez: listeyi yenileyin, geri gelen bağlantıyı açıkça seçin ve sonraki işlemden önce kimliğini kontrol edin. Uzak aktarımın kullanılabilir olması her servis modülünün uzaktan çalıştığını veya model/firmware birleşiminin donanımda doğrulandığını göstermez.

## Uygulanan normal bağlantılar

- `transport.py`: ortak uç/keşif/okuma/yazma/kapatma sözleşmeleri.
- `live_transport.py`: isteğe bağlı `SerialBackend` ve `LibUSBBackend`, tam uç seçimi, süre sınırları olan okuma/yazma, kısmi yazma/kopma bildirimi ve kapatma. `LegacyTransportAdapter` bunları referans servis arayüzlerine bağlar.
- `identity.py` ve `service_cli.py`: istenen işlemden önce drone modelini okuyup karşılaştırır. Her komut kendi bağlantısına sahip olur ve sonunda kapatır. Model metni kimlik doğrulama değildir.
- Normal servisler: Air 2/Air 2S kamera kimliği sorguları; WM231/WM232/WM162/WA140 üzerinde deneysel parametre işlemleri; yalnız WM162 için ayrı deneysel merkezleme. [Komutlar ve Python API](normal-services.tr.md).
- `device_session.py`: sentetik gözlemlerle sınanan çevrimdışı kimlik/yeniden bağlantı/mod modeli. Yeniden bağlantı boyunca aynı fiziksel cihazın kaldığının entegre kanıtı değildir.
- `device_modes`: mod sorgusu, fabrika giriş ve normal dönüş profil tanımları; cihaz modu komut uygulaması yoktur.

## Mod değişimi ve yeniden bağlantı gelecekte

Hedeflenen mod değiştirme sırası şöyledir: tam profil seçimi; güncel uç keşfi; model, kimlik ve fiziksel topolojiyi destekleyici kanıtlarla kontrol; uygulama, firmware ve gerekli modun denetimi; gözden geçirilmiş modele özel geçiş ve eski gözlemlerin geçersiz kılınması; aynı fiziksel cihazı beklenen modda yeniden bulma; işlem ve gerçek sonuç/son bilinen modu raporlama. Bu tam sıra mimari sözleşmedir; mevcut normal servis komutlarının sunduğu davranış olarak ilan edilmez.

Yeniden başlatma USB adresi, PID, arayüz, uç ve COM adını değiştirebilir; aynı porta başka cihaz bağlanabilir. Mevcut CLI otomatik yeniden bağlanmaz ve fabrika modu geçişini doğrulamaz. Bağlantı veya onay tek başına tamamlanma değildir; eksik/belirsiz kimlik tahmin edilmez.

`required_mode` işlemin ön koşulunu kaydeder; `unknown` çözümlenmemiştir. Ayrı 40021 onarımı, gelişmiş kalibrasyonun fabrika modu gerektirdiğini kanıtlamaz. Normal servis kaynak kodu ve çevrimdışı testler, donanım/firmware uyumluluğunu kanıtlamaz. [Mimari](architecture.tr.md), [testler](testing.tr.md).

Deneysel gelişmiş kalibrasyon, Android kaynağından aktarılan motoru ve kumandada mevcut `127.0.0.1:40007` relay servisini kullanır. CLI deneme profilleri WM231, WM232, WM162 ve WA140'tır; donanım desteği iddiası değildir. Fiziksel konum yönergeleri olaylarla iletilir. İptal, cihazın durduğunu onaylamadan izlemeyi bırakır; cihaz tarafı `cancel` planlanmış durumdadır. OSDSS içinde hiçbir model/firmware bileşimi donanımda doğrulanmamıştır. [Gelişmiş kalibrasyon rehberi](advanced-gimbal.tr.md).

Bu yerel kumanda relay bağlantısı, PC seri/COM ve LibUSB taşımalarından ayrıdır. Kumanda servis profili eklenmez; Android USB-host/izin katmanı aktarılmadı. `controller_relay.open_controller_relay` standart kütüphaneyi kullanır; relay kurmaz veya yönlendirme açmaz.
