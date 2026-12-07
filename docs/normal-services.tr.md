# Normal cihaz servisleri

<div dir="ltr">

[English](https://github.com/aytacengin/OSDSS/blob/main/docs/normal-services.md) · **Türkçe** · [简体中文](https://github.com/aytacengin/OSDSS/blob/main/docs/normal-services.zh.md) · [हिन्दी](https://github.com/aytacengin/OSDSS/blob/main/docs/normal-services.hi.md) · [العربية](https://github.com/aytacengin/OSDSS/blob/main/docs/normal-services.ar.md)

</div>

![Klasik kalibrasyon ilerlemesi](images/calibration/gimbal-classic-tr.png)

OSDSS, `01.00.1000` sürümü yüklü DJI Spark’ın (WM100A) seri numarasını ve firmware sürümünü COM üzerinden okudu. Gimbal, Eksen adımını 13 saniyede, Doğrusal adımını 27 saniyede tamamladığını bildirdi. Kalibrasyon penceresinde çalışan adım, geçen süre ve yanıt sayısı görünür.

Kütüphane artık gerçek seri/COM ve LibUSB bağlantı sınıfları, model okuma, indeksli parametre işlemleri ve kapsamı dar tutulmuş gimbal merkezleme uygulaması içerir. Bunlar çağrılabilir kodlardır; çevrimdışı testler belirli bir model/firmware için donanım uyumluluğunu kanıtlamaz. Bu normal servisler tam 10016 onarımı sunmaz. Ayrı gelişmiş relay akışı aşağıda açıklanır.

## Kurulum ve cihaz seçimi

```bash
python -m pip install -e ".[transport]"
python -m drone_service service devices --kind serial
python -m drone_service service devices --kind libusb
```

`transport` ek bağımlılığı `pyserial`, `pyusb` ve `libusb-package` kurar. Yerel bağlantı altyapısı önce PyUSB sistem sırasına göre aranır: `libusb1`, `openusb`, ardından `libusb0`. Hiçbiri yüklenmezse `libusb_package.get_libusb1_backend()` denenir. İki yol da kullanılabilir altyapı sağlayamazsa `USBBackendUnavailable`, eksik yerel desteği bildirir. Kullanılabilir yerel kütüphane içermeyen bir paketin kurulmuş olması yeterli değildir. Daha sonra cihaz açma başarısız oldu diye seçilmiş altyapı değiştirilmez.

Bu mekanizma bulunabildiğinde kullanıcı alanında çalışan yerel kütüphaneyi sağlar; işletim sistemine USB cihaz sürücüsü kurmaz, sürücü eşlemesini veya izinleri değiştirmez. Bağlantı sınıfları uçları keşfeder ve yalnız açıkça seçilen konumu açar. Uçları listelemek servis oturumu açmaz. Açıkça verilen bağlantı altyapısı korunur; test için `usb_core` sağlayan çağıranlar otomatik yerel altyapı aramasını tetiklemez.

Aşağıdaki `COM3` yerine keşfin verdiği tam konumu yazın ve gerçek drone profilini seçin. Aşağıdaki normal seri/LibUSB komutlarında `devices` dışındaki işlemler `--kind`, `--locator` ve `--profile` ister; çalışma zamanı istenen işlemden önce drone modelini okuyup uyuşmazlığı reddeder. Bu model kontrolü kimlik doğrulama veya firmware uyumluluğu kanıtı değildir. `--timeout` varsayılanı 2 saniye, seri bağlantıda `--baudrate` varsayılanı 115200'dür. CLI yardımı ve hataları İngilizcedir.

## Bilgi okuma ve yerel yedek

```bash
python -m drone_service service info --kind serial --locator COM3 --profile mavic-air-2
python -m drone_service service camera-serial --kind serial --locator COM3 --profile mavic-air-2
python -m drone_service service parameters-count --kind serial --locator COM3 --profile mavic-air-2
python -m drone_service service parameters-read 0 --kind serial --locator COM3 --profile mavic-air-2
python -m drone_service service parameters-list --limit 100 --kind serial --locator COM3 --profile mavic-air-2
python -m drone_service service parameters-backup parameters.json --limit 100 --kind serial --locator COM3 --profile mavic-air-2
```

Bu örnekler cihazı sorgular; `parameters-backup` ayrıca yerel JSON dosyası oluşturur ve mevcut dosyanın üzerine yazmaz. `0` indeksi yalnız okuma örneğidir, önerilen bir ayar değildir. Parametre listeleme `--limit` ile sınırlanır; varsayılan 100'dür. Kamera kimliği sorguları şu anda Air 2 (`WM231`, `mavic-air-2` profili) ve Air 2S'yi (`WM232`, `air-2s` profili) kapsar. [Kaynak kodu ve gerçek referans imajları](air-camera-files.tr.md).

## Tek sayısal parametre yazma

Aşağıdaki satır, belirli bir cihaz ayarı önermek yerine yer tutucularla komut biçimini gösterir:

```text
python -m drone_service service parameters-write INDEX VALUE --expected CURRENT --confirm-write --kind serial --locator COM3 --profile mavic-air-2
```

`INDEX`, `VALUE` ve `CURRENT` yerlerine gerçek cihazdan okunan tanım ve mevcut değere göre seçim yapın. İstemci beklenen mevcut değeri, bilinen veri türünü, cihazın bildirdiği sınırları, yazma onayını ve yeniden okumayı kontrol eder. Yazma kodlayıcıları 8/16/32 bit işaretli veya işaretsiz tamsayılar ile float32'yi destekler. 64 bit tamsayı, double, metin veya serbest ikili veri yazmaz; toplu geri yükleme sunmaz. Parametre CLI işlemleri yalnız belirtilen `WM231`, `WM232`, `WM162` ve `WA140` profillerine açıktır; diğer profiller cihaz keşfinden önce reddedilir. Parametre protokolü deneyseldir; hiçbir tam model/firmware birleşimi donanımda doğrulanmış sayılmaz.

## Gimbal merkezleme

`gimbal-center` gimbalı hareket ettirir ve `--confirm-motion` ister. CLI, referans test bağlamı olan `mini-3-pro` / `WM162` ile sınırlıdır ve deneyseldir:

```bash
python -m drone_service service gimbal-center --confirm-motion --kind serial --locator COM3 --profile mini-3-pro
```

Bu işlem normal sıfır noktası merkezlemesidir; genel otomatik kalibrasyon, gelişmiş kalibrasyon veya 10016 hata silme değildir. Yeni bir çalışma durumunun ardından tamamlanma durumu gerekir; eski tamamlanma paketi veya yalnız sürenin dolması başarı sayılmaz. İptal ve hata halinde girilmiş oturum durdurulmaya çalışılır. Sonuç, `calibration_completed` bilgisini son `ok` ve `stop` sonucundan ayırır. Donanım doğrulaması henüz yapılmadı.

Merkezlemenin ayrı varsayılanları komut girişi için 5, aktif ilerleme için 180 ve durdurma için 2 saniyedir. CLI'daki `--timeout`, bağlantı/model sorgularını sınırlar; bu toplam merkezleme süresini belirlemez. Python çağıranı `enter_timeout`, `active_timeout` ve `stop_timeout` değerlerini ayrıca seçebilir.

## Python arayüzleri ve sınırlar

- `live_transport.SerialBackend` ve `LibUSBBackend`: keşif, açık cihaz seçimi/açma, süre sınırları olan iletişim ve kapatma. `LegacyTransportAdapter`, servis kodunun kullandığı önceden açılmış bağlantı sözleşmesini sağlar.
- `identity.read_aircraft_identity`: modeli okuyup kontrol eder. Fiziksel cihaz kimliğini doğrulamaz veya yeniden bağlantı/mod geçişini kanıtlamaz.
- `parameter_service.ParameterClient`: `count`, `definition`, `read`, `read_all`, `backup_json`, `write`. Okumalar tanım, ham baytlar ve çözülmüş değeri taşıyan değişmez `ParameterRecord` kayıtları döndürür; yazma API'si beklenen mevcut kaydı kullanır.
- `gimbal_service.center_gimbal`: başka işlemle paylaşılmayan açık bağlantı, sonlu zaman aşımları, ilerleme/günlük geri çağrıları ve isteğe bağlı `cancel_requested`. Oturumları ayırmak için `drain_input()` veya `reset_input_buffer()` gerekir; eksik veya başarısız boşaltma reddedilir. Bağlantının kendi okuma/yazma işlemleri de süreyle sınırlı olmalıdır.

Testler simüle bağlantılar ve yerel referans dosyaları kullanır. Ayrıştırmayı, hataları, yazma ön koşulları/yeniden okumayı ve merkezleme durum geçişlerini drone çalıştırmadan sınar. Bu servislerde GUI, EXE, fabrika modu otomasyonu veya boot/bölüm yazma akışı yoktur. [Mimari](architecture.tr.md), [bağlantılar](transport-and-modes.tr.md), [testler](testing.tr.md).

Android uygulamasının tanıdığı 23 drone kodunda gelişmiş kalibrasyon akışı kullanılabilir. `127.0.0.1:40007` adresindeki yetkili yerel kumanda bağlantısı açıkken Gelişmiş gimbal kalibrasyonu bölümünü açın ve konum yönergelerini izleyin. Spark, Android’in bu listesinde yer almıyor. Model ve firmware bazında fiziksel doğrulama bekliyor. [Gelişmiş kalibrasyon rehberi](advanced-gimbal.tr.md).

`transport` ek bağımlılığı artık mevcut PyUSB sistem altyapısından sonra `libusb-package` ile alternatif yerel kütüphane sağlar. Google Platform-Tools 33.0.3 Windows x86 fastboot paketi, yardımcı DLL'leri ve orijinal bildirimleriyle ayrıca sunulur. Bunlar işletim sistemine USB sürücüsü kurmaz veya 10016 onarımını tamamlamaz; `libusbex.exe` dahil Air referans dosyaları ayrı sunulur; OSDSS çalıştırma adaptörü uygulanmadı. [Air yardımcı dosyaları ve ayrıntılar](../assets/tools/windows-x86/air-camera-service/README.tr.md). [Fastboot dosyaları](../assets/tools/windows-x86/fastboot/README.tr.md).
