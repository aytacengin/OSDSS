# Mimari

<div dir="ltr">

[English](https://github.com/aytacengin/OSDSS/blob/main/docs/architecture.md) · **Türkçe** · [简体中文](https://github.com/aytacengin/OSDSS/blob/main/docs/architecture.zh.md) · [हिन्दी](https://github.com/aytacengin/OSDSS/blob/main/docs/architecture.hi.md) · [العربية](https://github.com/aytacengin/OSDSS/blob/main/docs/architecture.ar.md)

</div>

Kapsam DJI drone'larıdır; kumandalar ve diğer markalar ayrı bir gelecek kararıdır. Python API/CLI tam cihaz profilini seçer, bağımsız servis modülleri ortak oturumu kullanır; protokol adaptörleri ortak taşıma sözleşmesi üzerinden gelecekteki LibUSB/COM sürücülerine bağlanır. Yerel belgeler cihazdan bağımsızdır.

Şema 2, kaynak beyanını OSDSS uygulama durumundan ayırır. Ana kaynaktan 57 ve Android'den 2 ek kodla 59 kayıt vardır; 59 doğrulanmış ürün anlamına gelmez. 11 modül, standart/gelişmiş gimbal ve cihaz modlarını ayırır. `transport.py` içindeki `Endpoint`, `Transport`, `TransportBackend` sözleşmeleri hazır; gerçek sürücüler aktarılmadı. `device_session.py` sentetik gözlemlerle sınanan çevrimdışı kimlik/yeniden bağlantı modelidir.

Taşıma katmanı baytları, kısmi yazmaları, zaman aşımını ve kopmayı yönetir; gimbal anlamını veya cihaz modunu belirlemez. Protokol adaptörü çerçeveleme ve modele özgü yanıtları işleyecek. Gelecekteki çalışma zamanı tek bağlantıya sahip olacak ve işlemleri sıraya koyacak.

`DeviceSession` seçilen profil, destekleyici cihaz kimliği ve fiziksel topolojiyi izler. Her yeniden bağlantı yeni keşif nesli ister. USB adresi, PID veya COM adı hedef kimliği değildir. Birden çok eşleşme, aynı porta başka cihaz, eksik kanıt veya beklenmeyen mod oturumu hazır yapmaz. Model çağıranın verdiği gözlemleri denetler; gerçek donanımı doğrulamaz. Adaptör taze kimlik/mod kanıtı toplamalı; bootloader yeterli kanıt vermezse otomatik devam durmalıdır.

`device_modes`: `read_mode`, `enter_factory`, `exit_factory`. `expect_reconnect()` eski gözlemi geçersiz kılar, komut göndermez; `reconnect()` beklenen cihaz/modun yeni gözlemini alır. Bağlantı başarıyla mod değiştiğini veya işlemin bittiğini kanıtlamaz. `required_mode`: `unknown`, `normal`, `factory`, `bootloader`, `any`; 40021 onarım ön koşulları gelişmiş Android kalibrasyonuna taşınmaz. `session.ready` veya `verified` bir komut çalıştırmaz. Hata halinde gerçek sonuç ve bilinen son mod bildirilir.

`board_reader` dosyayı çözer, `board_model` pin/net ve katmanları indeksler, isteğe bağlı `board_widget.BoardWidget` Qt bileşenini gösterir. Ana uygulama pencereyi ve olay döngüsünü yönetir; EXE gelecekte. Konum değişimi bir kalibrasyon aşamasıdır, ayrı doğrulanmış yetenek değildir; STOP cihazın durduğunu kanıtlamaz. Gimbal hatası, parametre, Vision/ToF, firmware, radyo, kart ve batarya ayrı modüllerdir. Batarya kendi denetleyici kimliğini; kart doğru revizyonu gerektirir. [PCB bileşeni](pcb-widget.tr.md), [profiller](device-profiles.tr.md), [modeller](model-matrix.tr.md), [gimbal](advanced-gimbal.tr.md), [bağlantı](transport-and-modes.tr.md).
