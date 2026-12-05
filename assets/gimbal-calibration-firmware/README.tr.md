# Kalibrasyon firmware kataloğu

<div dir="ltr">

[English](https://github.com/aytacengin/OSDSS/blob/main/assets/gimbal-calibration-firmware/README.md) · **Türkçe** · [简体中文](https://github.com/aytacengin/OSDSS/blob/main/assets/gimbal-calibration-firmware/README.zh.md) · [हिन्दी](https://github.com/aytacengin/OSDSS/blob/main/assets/gimbal-calibration-firmware/README.hi.md) · [العربية](https://github.com/aytacengin/OSDSS/blob/main/assets/gimbal-calibration-firmware/README.ar.md)

</div>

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

Kalibrasyon firmware kataloğu ve kayıt/indirme motoru mevcuttur; başlangıç kataloğu boştur. Bu güncellemede gömülü firmware yükleme akışının hazır olduğu iddia edilmez.

[catalog.json](catalog.json) · [Arayüz rehberi](../../examples/reference-ui/README.tr.md)
