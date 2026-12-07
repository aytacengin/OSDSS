# Kalibrasyon firmware kataloğu

<div dir="ltr">

[English](https://github.com/aytacengin/OSDSS/blob/main/assets/gimbal-calibration-firmware/README.md) · **Türkçe** · [简体中文](https://github.com/aytacengin/OSDSS/blob/main/assets/gimbal-calibration-firmware/README.zh.md) · [हिन्दी](https://github.com/aytacengin/OSDSS/blob/main/assets/gimbal-calibration-firmware/README.hi.md) · [العربية](https://github.com/aytacengin/OSDSS/blob/main/assets/gimbal-calibration-firmware/README.ar.md)

</div>

Cihaz bağlamadan tüm model klasörlerine göz atabilir ve firmware indirebilirsiniz. Flash düğmesi bağlı drone’un paketlerinin yanında görünür. Parametreler sayfası her drone profili için açılır. Cihazdaki tabloyu okuyun ve değiştirmek istediğiniz desteklenen sayısal ayara çift tıklayın. OSDSS mevcut değeri, cihazın izin verdiği aralığı ve yazma yanıtını kontrol eder, ardından değeri cihazdan geri okur. Eklenen modellerde cihazın bildirdiği kumanda çubuğu tepkisi, hassasiyet ve kamera yatış ayarları düzenlenebilir. İşlem tamamlandığında ilerleme %100’e ulaşır.

Firmware ekranı artık Mavic Mini, Mini 2, Mini 4K (WA1617), Mavic 3 Enterprise/Thermal/Multispectral, Inspire 3, FPV, Avata, Air 3, Air 3S, Mini 5 Pro, Flip, Neo, Neo 2 ve Avata 2 için modelle eşleşen tam paketleri kabul ediyor. Liste 26 cihaz profilini kapsıyor. Eklenen 16 profil için aktarım, cihazın kurulumu onaylaması ve isteği reddetmesi benzetimle sınandı. Bu modellerde fiziksel kurulum henüz denenmedi. Mini 2 SE, Mini 3 ve Mavic 3 Classic kendi ayarlarını kullanıyor. Mavic 4 Pro için etkin bir yükleme yolu bulunmuyor.

Firmware Flasher, bilgisayardaki tam paketi veya model kataloğundan indirilen dosyayı kullanabilir. Yerel paketin içindeki model, sürüm ve ARB bilgisi aktarımdan önce denetlenir. Mini 2 SE ve Mini 3, Mini ailesinin eski güncelleme protokolünü kullanır. Mavic 3 Classic için ayrı profil vardır. Eklenen üç aktarım yolu sanal cihazlarla denendi. Bu sürümde söz konusu üç drone üzerinde gerçek kurulum denenmedi.

Bilgisayardan seçilen paketler ve katalogdakiler Firmware sayfasında listelenir. Bağlı drone’a yüklemeyi başlatmak için ilgili satırdaki Flash düğmesine basın. Pencere ilerlemeyi yüzde olarak gösterir. İşlem tamamlandığında Bitti ile kapatabilirsiniz.

Firmware sayfası açıldığında veya Yenile’ye basıldığında bağlı drone’un Google Drive klasörü okunur. Dosyalar önce sayısal ARB seviyesine, sonra sürüme göre sıralanır. Flash, seçilen paketi indirir, SHA-256 değerini ve paketin içindeki model, sürüm ve ARB bilgisini kontrol eder. Desteklenen cihazda yüklemeyi başlatır. İndirme, aktarım ve kurulum ilerlemesi yüzde olarak görünür.

Drive ana klasöründe her model için ayrı bir klasör tutun. Klasör adı olarak tam model adını veya cihaz kodunu kullanın. Örneğin Mini 3 paketlerini `Mini3`, Mini 3 Pro paketlerini `Mini 3 Pro` klasörüne koyun. Aynı ürün adını taşıyan farklı profillerde cihaz kodunu kullanın. Her klasöre tam firmware paketlerini yükleyin. Eklenen, değiştirilen ve silinen dosyalar liste yenilendiğinde görünür.

Kategori sütunu ve filtresi, gimbal kalibrasyon paketlerini standart firmware’den ayırır. Kalibrasyon paketlerinin adında `Calibration` bulunması yeterlidir. Katalog model, sürüm ve o sürüme ait sayısal ARB değerini paket başlığından okur. Dosya adına ARB yazmanız gerekmez. ARB okunamazsa tabloda “Okunamadı” görünür ve dosya indirilebilir.

## Kendi kataloğunuzla derleme

Kendi kataloğunuzu kullanmak için Google Cloud projenizde Google Drive API v3’ü etkinleştirin ve bu API ile sınırlı kendi anahtarınızı oluşturun. Katalog klasörünü ve içindeki dosyaları okumaya açık paylaşın. PHP cURL, SimpleXML ve zlib uzantılarını etkinleştirin ve `server/firmware/firmware-drive.php` dosyasını `public_html/api/` altına yükleyin. Anahtarınızı sunucuda `OSDSS_DRIVE_API_KEY` ortam değişkeninde veya web kökü dışında `0600` izinli `~/osdss-drive-key.txt` dosyasında saklayın. PHP dosyasında `DRIVE_ROOT` için kendi Drive klasör kimliğinizi, `MEDIA_ENDPOINT` için kendi HTTPS servis adresinizi girin. Derlemeden önce `src/drone_service/calibration_firmware.py` içindeki `DRIVE_SERVICE` değerini aynı adrese ayarlayın. Anahtarı Git’e veya EXE’ye eklemeyin.

## Sabit kataloğa paket kaydı

Kök katalog `schema_version: 1` ve `firmware` dizisini kullanır. Her kayıt şunları içerir:

```json
{"schema_version": 1, "firmware": []}
```

- `id`, `profile_id`, `model_code`: Benzersiz kayıt ve tam drone profili/kodu
- `arb`: Sıfır veya pozitif tamsayı ARB beyanı
- `version`, `filename`: Sürüm ve değişmeyen dosya adı
- `size_bytes`, `sha256`: Bayt sayısı ve SHA-256
- `download_url`: Projedeki indirme adresi
- `purpose`: Her zaman `gimbal_calibration`
- `model_arb_basis`, `vendor_signature_verified`: Her zaman `user_declared` ve `false`
- `compatibility_source`: İsteğe bağlı beyan kaynağı açıklaması

Depo kökünde, gerçek profil, ARB seviyesi ve sürüm bilgileriyle mevcut dosyayı kaydedin:

```bash
python tools/register_calibration_firmware.py --file FILE --profile PROFILE --arb LEVEL --version VERSION
```

100 MiB altındaki dosyalar `PROFILE/arb-N/VERSION/FILENAME` altına değiştirilmeden kopyalanır. 100 MiB ve üzerindeki dosyalar `--download-url EXISTING_RELEASE_URL` gerektirir ve Git’e kopyalanmaz. Kayıt işlemi dosyayı yüklemez veya çalıştırmaz. İndirmeler bu projenin raw dosyaları/sürümleriyle sınırlıdır; tam boyut ve SHA-256 kontrol edilir.

Aktarım öncesinde çalışma motoru gerçek drone modelini okuyup kontrol eder. Yalnız aktarımın bitmesi başarı sayılmaz: aktarım, kurulum ve sürüm doğrulama kanıtları ayrı tutulur. `--demo` modunda Firmware bu panel yerine yerel işlem bilgilerini gösterir; ağ veya cihaz işlemi yapmaz.

[catalog.json](catalog.json) · [Arayüz rehberi](../../examples/reference-ui/README.tr.md)
