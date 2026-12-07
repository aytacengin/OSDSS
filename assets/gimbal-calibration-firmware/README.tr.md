# Kalibrasyon firmware kataloğu

<div dir="ltr">

[English](https://github.com/aytacengin/OSDSS/blob/main/assets/gimbal-calibration-firmware/README.md) · **Türkçe** · [简体中文](https://github.com/aytacengin/OSDSS/blob/main/assets/gimbal-calibration-firmware/README.zh.md) · [हिन्दी](https://github.com/aytacengin/OSDSS/blob/main/assets/gimbal-calibration-firmware/README.hi.md) · [العربية](https://github.com/aytacengin/OSDSS/blob/main/assets/gimbal-calibration-firmware/README.ar.md)

</div>

Firmware Flasher, bilgisayardaki tam paketi veya model kataloğundan indirilen dosyayı kullanabilir. Yerel paketin içindeki model, sürüm ve ARB bilgisi aktarımdan önce denetlenir. Mini 2 SE ve Mini 3, Mini ailesinin eski güncelleme protokolünü kullanır. Mavic 3 Classic için ayrı profil vardır. Eklenen üç aktarım yolu sanal cihazlarla denendi. Bu sürümde söz konusu üç drone üzerinde gerçek kurulum denenmedi.

Bilgisayardan seçilen paketler ve katalogdakiler Firmware sayfasında listelenir. Bağlı drone’a yüklemeyi başlatmak için ilgili satırdaki Flash düğmesine basın. Pencere ilerlemeyi yüzde olarak gösterir. İşlem tamamlandığında Bitti ile kapatabilirsiniz.

Başlangıç kataloğu boştur: buraya henüz kalibrasyon firmware’i eklenmedi. Katalog her drone profilini ayrı tutar; kayıtları sayısal ARB seviyesine, ardından doğal sürüm sırasına göre sıralar.

Model ve ARB bilgilerini bakımcı beyan eder; yazılım cihazdan ARB okumaz veya dosya adından tahmin etmez. SHA-256 ve tam boyut kontrolü dosyanın kimliğini doğrular; üretici imzasını veya cihaz uyumluluğunu doğrulamaz.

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

Kalibrasyon firmware kataloğu başlangıçta boştur; henüz indirilecek veya yüklenecek paket satırı yoktur. Kataloğu yenileme ve dosya indirme kullanıcı işlemiyle yapılır. İndirme tam boyutu ve SHA-256’yı doğrular; firmware yükleme ayrıca açık cihaz seçimi ve model/ARB eşleşmesi onayı gerektirir. ARB otomatik okunmaz.

Aktarım öncesinde çalışma motoru gerçek drone modelini okuyup kontrol eder. Yalnız aktarımın bitmesi başarı sayılmaz: aktarım, kurulum ve sürüm doğrulama kanıtları ayrı tutulur. `--demo` modunda Firmware bu panel yerine yerel işlem bilgilerini gösterir; ağ veya cihaz işlemi yapmaz.

[catalog.json](catalog.json) · [Arayüz rehberi](../../examples/reference-ui/README.tr.md)
