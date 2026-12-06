# Ana referans ve aktarım

<div dir="ltr">

[English](https://github.com/aytacengin/OSDSS/blob/main/docs/reference-migration.md) · **Türkçe** · [简体中文](https://github.com/aytacengin/OSDSS/blob/main/docs/reference-migration.zh.md) · [हिन्दी](https://github.com/aytacengin/OSDSS/blob/main/docs/reference-migration.hi.md) · [العربية](https://github.com/aytacengin/OSDSS/blob/main/docs/reference-migration.ar.md)

</div>

Ana kaynak DJI Service Tool; bağlantı/protokol, model kaydı, gimbal ve parametre düzenleyicisi içerir. İlk OSDSS temeli ad/kod metadatası ve mimari bilgi kullandı; artık seçili normal servis uygulamaları bağımsız kütüphane bileşenleri olarak aktarılmıştır. Özgün uygulama bütünüyle içe aktarılıp çalıştırılmaz. Ana kaynaktan 57 ve Android'den 2 ek drone kodu alınmıştır. Seçili beyanlar Python AST sabitlerinden okunur; kumandalar hariçtir. Hash, kod farkları ve kart adı ipuçları [katalogdadır](../src/drone_service/reference_catalog.json); eşleşmeyenler `unmapped` kalır. Bu, bütün tarihî yedek/binary klasörlerinin denetimi değildir.

**Aktarılan çalıştırılabilir bileşenler ve dosyalar:** `live_transport`, açık seri/COM ve LibUSB uç nokta seçimi ile sınırlı I/O sağlar; `identity` drone modelini okur. `camera_service.air2` ve `camera_service.air2s`, normal kamera kimliği ve yerel imajı salt-okunur inceleme işlevlerini taşır. `parameter_service`, indeksli sayma/tanım/değer/listeleme/yedekleme ve çözümlenmiş tür/sınır, eşleşen kabul yanıtı ve geri okuma denetimli tek sayısal yazmayı aktarır. Parametre CLI deneme profilleri WM231, WM232, WM162 ve WA140'tır. `gimbal_service`, yalnız WM162 kaynak test bağlamında normal sıfır-noktası merkezlemeyi aktarır; genel ve gelişmiş kalibrasyondan ayrıdır. Kaynak dosyaları ve uyarlamalar modüllerde, çalışma sınırları [normal servis rehberinde](normal-services.tr.md) kayıtlıdır.

Gerçek referans imaj arşivleri `assets/camera-service/` altındadır: Air 2 / WM231 için `factory.img`, Air 2S / WM232 için `cali.img`. Sağlanan imaj içeriğini aynen korur, dosya boyutu/hash manifesti içerir. [Air kamera dosyaları](air-camera-files.tr.md) her arşivi ve model ayrımını gösterir. Dosyaların mevcut olması tam 10016 onarımı anlamına gelmez.

Bu aktarım seçili bileşenleri kapsar; özgün projenin bütün yetenekleri veya dosyaları aktarılmış değildir. Arayüz ve yerel alfa derlemesi artık vardır; tam 10016 onarımı ve bütün modüllerin tamamlanması hâlâ eksiktir. Testler simüle bağlantılar ve yerel dosyalar kullanır; OSDSS içinde hiçbir model/firmware bileşimi cihaz üzerinde doğrulanmış değildir.

Android klasörü ve APK ayrı sürümlerdir. Tanıma, ortak kontrol akışı ve işlem sınırları incelendi; masaüstü dışlamaları ve kaynak cihaz sonuçları ayrıdır. [Ayrıntı](advanced-gimbal.tr.md). Ortak gelişmiş akış artık `advanced_gimbal_service` içine aktarılmıştır; fiziksel yönergeler geri çağrılarla sunulur. Android arayüzü, APK ve Android USB-host/izin katmanı aktarılmadı.

Her bileşen için kaynak/yazar, paylaşım izni/lisans, vendor binary dahil bağımlılıklar, ayrılacak arayüz/aktivasyon/hesap/ödeme bağımlılıkları, model/firmware varsayımları, çevrimdışı test ve ayrı cihaz kanıtı kaydet. Kaynak/davranış/uyumluluk incelenmeden komut uygulaması aktarılmaz; lisans atıfları korunur.

Verilen 48 kart belgesi (29 PCB ve 19 PDF), özgün yolları ve dosya baytları korunarak artık depoya dahildir. Okunabilir model etiketleri ve proje sahibinin tanımladığı Phantom 4 Pro IMU eşleşmesi metadatadır; kart revizyonu doğrulaması değildir. [Kart kütüphanesi](../assets/board-library/README.tr.md).

Verilen iki BatteryKiller EXE, çalıştırılmadan statik olarak incelendi. Normal CP2112/SBS okuması artık bağımsız Python uygulamasıdır. ReadInfo akışından dört hücre kaydı eşleşmesi alındı; ayrı ReadFW ve CellVoltage işleyicileri boştur. Beş özgün yönetilen kaynak PNG’si değiştirilmeden çıkarıldı; sekme/kontrol eşleşmeleri iki sürümde de aynıdır. Referans EXE/DLL’ler batarya çalışma motoru olarak içe aktarılmaz. [Batarya rehberi](battery-service.tr.md). [dji-firmware-tools](https://github.com/o-gs/dji-firmware-tools) ilgili açık kaynak örnektir, ana kaynak veya bağımlılık değildir.

Deneysel gelişmiş kalibrasyon, Android kaynağından aktarılan motoru ve kumandada mevcut `127.0.0.1:40007` relay servisini kullanır. CLI deneme profilleri WM231, WM232, WM162 ve WA140'tır; donanım desteği iddiası değildir. Fiziksel konum yönergeleri olaylarla iletilir. İptal, cihazın durduğunu onaylamadan izlemeyi bırakır; cihaz tarafı `cancel` planlanmış durumdadır. OSDSS içinde hiçbir model/firmware bileşimi donanımda doğrulanmamıştır. [Gelişmiş kalibrasyon rehberi](advanced-gimbal.tr.md).

## Ek statik işlem incelemesi

Unseal / Unseal 2 / Clear PF / Clear PF 2 / Reset Chip işleyicilerinin beşi de doludur ve verilen iki sürümde aynıdır. Ayrı Reset düğmesi, Reset Chip işlemi yerine CP2112 köprüsünü sıfırlar ve bağlantısını kapatır. Seçili gövdelerde model/çip/firmware veya gerilim/sıcaklık koşulu ve beklenen sonucu doğrulayan geri okuma yoktur; aktarım kontrolü cihaz sonucu doğrulaması değildir. [İşlem karşılaştırmasına](battery-service.tr.md#battery-killer-service-review) bakın.

Unseal ve PF değişiklikleri uygulanmış değildir. OSDSS ayrıca koşullu R2 BMS yeniden başlatması ekler: açık adaptör/profil seçimi ve onay, güncel ve tutarlı çip/firmware kimliği, zaten unsealed/full-access durumu gerekir. Standart SBS okuması salt-okunur kalır. Yeniden başlatma en fazla tek istek gönderir; otomatik tekrar veya güvenlik durumu değişikliği yapmaz, sonucu doğrulanmış yeniden başlatma sayılmaz. Özel firmware aynı kimliği bildirebilir; hiçbir batarya/model/firmware bileşimi cihaz üzerinde doğrulanmamıştır.

| Kaynak dağıtım etiketi | Yürütülebilir dosya | SHA-256 |
| --- | --- | --- |
| 2021-06-13 | `DJI_Battery_Killer.exe` | `07f790a3d91b17f9608aa2b397b4df68f123eec75941eae9e7334822f9d0edea` |
| 2021-06-26 | `DJIBatteryKiller.exe` | `c407dd8f1fae270459d780214f3d676d589161a8f810f4066d99fda31f778c36` |

Tarihler verilen dağıtımları tanımlar; gömülü PE FileVersion değildir. Binary’ler çalıştırılmadı; bu incelemede komut/anahtar değerleri veya cihaz prosedürü yayımlanmaz.
