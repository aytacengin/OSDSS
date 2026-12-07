# Bağlantı, cihaz oturumu ve fabrika modu

<div dir="ltr">

[English](https://github.com/aytacengin/OSDSS/blob/main/docs/transport-and-modes.md) · **Türkçe** · [简体中文](https://github.com/aytacengin/OSDSS/blob/main/docs/transport-and-modes.zh.md) · [हिन्दी](https://github.com/aytacengin/OSDSS/blob/main/docs/transport-and-modes.hi.md) · [العربية](https://github.com/aytacengin/OSDSS/blob/main/docs/transport-and-modes.ar.md)

</div>

LibUSB ve seri/COM ortak bağlantı katmanını kullanır. Fabrika moduna giriş ve çıkış, drone profillerinde ayrı tanımlanan ve henüz uygulanmamış servis yetenekleridir.

## Masaüstünde elle bağlantı seçimi

OSDSS, DJI drone’u COM veya LibUSB üzerinden otomatik tanır. Model ve port sabit üst çubukta görünür. Bağlı kaldığı sürece portu yeniden açmadan varlığını kontrol eder. USB cihaz listesi müşterinin USB Bridge ekranındadır.

Servis modülüne dönün. OSDSS bağlanan drone’u otomatik tanır. USB kimliği değişirse işleme devam etmeden yeni bağlantıyı kontrol edin.

Gelişmiş kalibrasyon `127.0.0.1:40007` adresindeki ayrı kumanda bağlantısını kullanır. Fiziksel servis işlemlerinde ilgili işlem onayı gerekir.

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

Android uygulamasının tanıdığı 23 drone kodunda gelişmiş kalibrasyon akışı kullanılabilir. `127.0.0.1:40007` adresindeki yetkili yerel kumanda bağlantısı açıkken Gelişmiş gimbal kalibrasyonu bölümünü açın ve konum yönergelerini izleyin. Spark, Android’in bu listesinde yer almıyor. Model ve firmware bazında fiziksel doğrulama bekliyor. [Gelişmiş kalibrasyon rehberi](advanced-gimbal.tr.md).

Bu yerel kumanda relay bağlantısı, PC seri/COM ve LibUSB taşımalarından ayrıdır. Kumanda servis profili eklenmez; Android USB-host/izin katmanı aktarılmadı. `controller_relay.open_controller_relay` standart kütüphaneyi kullanır; relay kurmaz veya yönlendirme açmaz.
