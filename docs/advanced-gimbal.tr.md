# Gelişmiş gimbal kalibrasyonu referansı

<div dir="ltr">

[English](https://github.com/aytacengin/OSDSS/blob/main/docs/advanced-gimbal.md) · **Türkçe** · [简体中文](https://github.com/aytacengin/OSDSS/blob/main/docs/advanced-gimbal.zh.md) · [हिन्दी](https://github.com/aytacengin/OSDSS/blob/main/docs/advanced-gimbal.hi.md) · [العربية](https://github.com/aytacengin/OSDSS/blob/main/docs/advanced-gimbal.ar.md)

</div>

`advanced_gimbal_calibration`, standart `gimbal_calibration` modülünden ayrıdır. OSDSS'ye canlı kalibrasyon işlemi henüz aktarılmadı. [Model tablosu](model-matrix.tr.md).

Android klasöründeki güncel `MainActivity.smali` ve özgün Java görünümünde `runWorker` ortak akıştır. Model dalı gösterilen adı değiştirir; tanınmayan fakat yanıt veren cihaz da aynı işleme geçebilir. Modele özel uyumluluk izin listesi yoktur. 23 model tanıma kaydı ve ortak işlem yolu vardır; 23 ayrı başarılı cihaz testi yoktur. Listede olmamak uyumsuzluk kanıtı değildir.

Masaüstü `_ADVANCED_DEVTOOL_UNSUPPORTED` kümesi 10 drone kodunu engeller; uygulama başlangıçta bunu denetler. Android'in tanıdığı Air 2, Air 2S ve Mini 3 Pro dahildir. Altı kayıtlı Mavic 3 kodu Joint Coarse, diğer açık kayıtlar DevMode seçer; toplu açık bayrağı başarı kanıtı değildir. Kaynak, WM265E için 03.09.2026 başarılı canlı onarım; WA151 için 04.09.2026 yaw merkezlenmediği için başarısız deneme bildirir. Tam firmware ve incelenmiş ham kayıt bu metadatada yoktur.

Verilen APK, `android/digitech-gimbal/inceleme/original.apk` ile aynıdır: paket `com.openfcc.advcali121v3`, sürüm `1.21.4`, 25.060 bayt. SHA-256: `620c88c1d2c011198406a30ad9bfeb9a4b171efdd019663b631379904243d942`. Güncel kaynak manifesti `com.digitech.gimbal`, `1.25.3`; APK'nın yeniden üretilmiş derlemesi sayılmaz. 23 çift APK DEX, kayıtlı özgün Java ve güncel smali'de kontrol edildi; cihazda çalıştırılmadı.

`calibrate`: hazırlık/konum değişimi içeren tek akış; tam model/firmware ve gerekli mod belirsiz. `observe_progress`: akışın ilerleme/sonuç mesajları; bağımsız sorgu kanıtlanmadı. `cancel`: uygulama STOP isteği; cihaz tarafında durma kanıtlanmadı. Dikey tutma ayrı yetenek değil aşamadır. Ayrı 40021 Gimbal IMU onarımının fabrika modu şartı bu akışa aktarılmaz.

Mini 4K `WA1617`/`WM1617` farkı korunur; otomatik takma ad yok. Mini 3 Pro masaüstünde kapalı, Android ortak yolunda tanınır. Lito 1 `WA152` yalnız Android kaydıdır. Köken, bağımlılık ve dağıtım hakları incelenmeden kod aktarılmaz; APK veya ham komut yayımlanmaz. Dosya hash'leri ve konumlar [referans kataloğu](../src/drone_service/reference_catalog.json) içindeki `advanced_calibration_review` bölümündedir.
