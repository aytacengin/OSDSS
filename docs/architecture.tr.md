# Mimari

<div dir="ltr">

[English](https://github.com/aytacengin/OSDSS/blob/main/docs/architecture.md) · **Türkçe** · [简体中文](https://github.com/aytacengin/OSDSS/blob/main/docs/architecture.zh.md) · [हिन्दी](https://github.com/aytacengin/OSDSS/blob/main/docs/architecture.hi.md) · [العربية](https://github.com/aytacengin/OSDSS/blob/main/docs/architecture.ar.md)

</div>

Kapsam DJI drone'larıdır; kumandalar ve diğer markalar ayrı bir gelecek kararıdır. Python API/CLI tam cihaz profilini seçer. `service_cli` normal işlemlerde açıkça seçilmiş ucu açar, drone modelini kontrol eder ve işlem sonunda bağlantıyı kapatır. Yerel kart/belge araçları cihazdan bağımsızdır.

Şema 2, kaynak beyanını OSDSS uygulama durumundan ayırır. Ana kaynaktan 57 ve Android'den 2 ek kodla 59 kayıt vardır; 59 doğrulanmış ürün anlamına gelmez. 11 modül standart/gelişmiş gimbal ve cihaz modlarını ayırır. `transport.py` ortak sözleşmeleri, `live_transport.py` isteğe bağlı seri/COM ve LibUSB sürücülerini içerir. `device_session.py` hâlâ sentetik gözlemlerle sınanan çevrimdışı kimlik/yeniden bağlantı modelidir.

Taşıma katmanı baytları, kısmi yazmaları, zaman aşımını ve kopmayı yönetir; gimbal anlamını veya modu belirlemez. Normal servis kodu `camera_service.protocol` çerçevelemesini ve `LegacyTransportAdapter` kullanır. Her CLI komutu tek bağlantıya sahip olur; Python API çağıranı da işlemleri sıralamalıdır. Kamera sorguları, dört belirtilen profilde parametre işlemleri ve yalnız WM162 için ayrı deneysel sıfır noktası merkezleme kodu mevcuttur. Genel otomatik kalibrasyon ve mod değiştirerek yeniden bağlanan tam çalışma zamanı henüz uygulanmadı; gelişmiş kalibrasyonun ayrı deneysel relay motoru vardır. Model kontrolü donanım kimlik doğrulaması veya firmware uyumluluğu kanıtı değildir. [Normal servisler](normal-services.tr.md).

`DeviceSession` seçilen profil, destekleyici cihaz kimliği ve fiziksel topolojiyi izler. Her yeniden bağlantı yeni keşif nesli ister. USB adresi, PID veya COM adı hedef kimliği değildir. Birden çok eşleşme, aynı porta başka cihaz, eksik kanıt veya beklenmeyen mod oturumu hazır yapmaz. Model çağıranın verdiği gözlemleri denetler; gerçek donanımı doğrulamaz. Adaptör taze kimlik/mod kanıtı toplamalı; bootloader yeterli kanıt vermezse otomatik devam durmalıdır.

`device_modes`: `read_mode`, `enter_factory`, `exit_factory`. `expect_reconnect()` eski gözlemi geçersiz kılar, komut göndermez; `reconnect()` beklenen cihaz/modun yeni gözlemini alır. Bağlantı başarıyla mod değiştiğini veya işlemin bittiğini kanıtlamaz. `required_mode`: `unknown`, `normal`, `factory`, `bootloader`, `any`; 40021 onarım ön koşulları gelişmiş Android kalibrasyonuna taşınmaz. `session.ready` veya `verified` bir komut çalıştırmaz. Hata halinde gerçek sonuç ve bilinen son mod bildirilir.

`board_reader` dosyayı çözer, `board_model` pin/net ve katmanları indeksler, isteğe bağlı `board_widget.BoardWidget` Qt bileşenini gösterir. Ana uygulama pencereyi ve olay döngüsünü yönetir; EXE gelecekte. Konum değişimi bir kalibrasyon aşamasıdır, ayrı doğrulanmış yetenek değildir; STOP cihazın durduğunu kanıtlamaz. Gimbal hatası, parametre, Vision/ToF, firmware, radyo, kart ve batarya ayrı modüllerdir. Batarya kendi denetleyici kimliğini; kart doğru revizyonu gerektirir. [PCB bileşeni](pcb-widget.tr.md), [profiller](device-profiles.tr.md), [modeller](model-matrix.tr.md), [gimbal](advanced-gimbal.tr.md), [bağlantı](transport-and-modes.tr.md).

Deneysel gelişmiş kalibrasyon, Android kaynağından aktarılan motoru ve kumandada mevcut `127.0.0.1:40007` relay servisini kullanır. CLI deneme profilleri WM231, WM232, WM162 ve WA140'tır; donanım desteği iddiası değildir. Fiziksel konum yönergeleri olaylarla iletilir. İptal, cihazın durduğunu onaylamadan izlemeyi bırakır; cihaz tarafı `cancel` planlanmış durumdadır. OSDSS içinde hiçbir model/firmware bileşimi donanımda doğrulanmamıştır. [Gelişmiş kalibrasyon rehberi](advanced-gimbal.tr.md).

Bu yerel kumanda relay bağlantısı, PC seri/COM ve LibUSB taşımalarından ayrıdır. Kumanda servis profili eklenmez; Android USB-host/izin katmanı aktarılmadı. `controller_relay.open_controller_relay` standart kütüphaneyi kullanır; relay kurmaz veya yönlendirme açmaz.
