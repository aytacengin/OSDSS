# Cihaz profilleri

<div dir="ltr">

[English](https://github.com/aytacengin/OSDSS/blob/main/docs/device-profiles.md) · **Türkçe** · [简体中文](https://github.com/aytacengin/OSDSS/blob/main/docs/device-profiles.zh.md) · [हिन्दी](https://github.com/aytacengin/OSDSS/blob/main/docs/device-profiles.hi.md) · [العربية](https://github.com/aytacengin/OSDSS/blob/main/docs/device-profiles.ar.md)

</div>

Her modelin JSON dosyası `src/drone_service/profiles/` altındadır; `mini-3-pro` gibi tam kimlik kullanılır, benzer isimden tahmin yapılmaz. Şema 2 alanları: `schema_version`, `id`, `name`, `model_code`, `manufacturer`, `device_kind`, `reference_source_ids`, `transport_hints`, `modules`. Her modül ve işlem zorunludur; yalnız drone profilleri kabul edilir. Dış şema 1 profilleri açıkça taşınmalıdır.

Durumlar: `planned` aday işlem; `experimental` belgelenmiş sınırlı geliştirme; `verified` tam firmware sürümleri için incelenmiş kanıt; `unsupported` gerekçesi belirtilmiş kullanılamaz işlem. Yükleyici eksik/bilinmeyen işlemi, tekrarlı JSON anahtarını ve yanlış şemayı reddeder. `verified` sürüm ve kanıt ister; kanıtın gerçekliği ayrıca incelenir. Boş firmware listesi tüm sürümler değildir; joker doğrulama kabul edilmez.

[59 kodluk envanter](model-matrix.tr.md) eski/alternatif kodları da korur; kumandalar yoktur ve çelişkili kodlar birleştirilmez. Yeni profil için yapıyı kopyala, benzersiz kimlik seç, tüm modele özgü verileri değiştir, kökeni belgele; `planned` veya gerekçeli `unsupported` ile başla. Başka modelin doğrulamasını kopyalama. `python -m drone_service check-profiles` ve testleri çalıştır; PR'a profil ile ilgili testleri ekle.

Şema tahmin edilen USB uçları veya komutlar içermez. Gelecek eşleştirmeler mod, firmware, kimlik ve yeniden bağlantı kanıtı gerektirir. Klasör adı kart revizyonunu doğrulamaz.

Uygulanan CP2112/SBS batarya tanılama altyapısı drone profillerinden ayrıdır. Genel `sbs` salt okuma işlemleri, doğrulanmış bir DJI batarya/denetleyici profili gerektirmez. Açıkça seçilen `bq40z50` ve `battery-killer-reference` okuma profilleri dört hücrenin gerilim okumalarını ekler; birini seçmek BMS'yi, batarya modelini, firmware'i veya bağlantı uçlarını tespit etmez. Daha geniş modele özel parametre yazmaları için ayrı ve kesin batarya/BMS/firmware eşleştirmesi ile cihaz üzerinde doğrulama gerekir. Batarya parametrelerine yazma, Unseal ve PF temizleme uygulanmamıştır. [Batarya servisleri](battery-service.tr.md).

Ayrı deneysel yeniden başlatma, işlem anında okunan `DeviceType` ve firmware cihaz kimliğini `0x4500`, TI bq40z50-R2 yanıt biçimi ve firmware ana sürümü 2 ile eşleştirir. Seçili `bq40z50` profili, açık onay ve `OperationStatus` içinde mevcut UNSEALED/FULL ACCESS gerekir; kilitli, bilinmeyen veya desteklenmeyen durumda istek gönderilmez. Otomatik tekrar olmadan tek istek gönderilir. Taşıma kabulü, doğrulanmış yeniden başlatma değil `unverified` sonucudur; belirsiz sonuç `unknown` olur. Gerçek firmware yanıtı bu kontrol için kaydedilir; genel SBS okumalarında firmware hâlâ kullanılamaz. Otomatik Unseal, PF temizleme veya anahtar aktarımı yapılmaz. Simüle testler cihaz doğrulaması değildir; cihazın bildirdiği kimlik, aynı kimliği bildiren özel firmware’i ayırt edemez veya DJI batarya uyumluluğunu kanıtlayamaz.

`reference.state`: `declared` kaynakta beyan, `excluded` ilgili kaynak yönteminde hariç, `unmapped` eşleştirme yok. Bunlar çalıştırma durumu değildir. `source_ids` referans kataloğuna bağlanır. Gelişmiş `calibrate` için bu alan yalnız ana masaüstü yöntemidir; Android tanıma/ortak akış `advanced_calibration_review` altında ayrıdır. Masaüstü dışlaması Android dışlaması sayılmaz; ortak akış başarı kanıtı değildir.

`required_mode` değerleri `unknown`, `normal`, `factory`, `bootloader`, `any`; `unknown` varsayım yapmaya izin vermez. `transport_hints` yalnız kaynak tercihleridir. Profillerde komut paketleri veya çalıştırılabilir ithaller yoktur. `matrix device_modes`, `matrix advanced_gimbal_calibration` ve `references` komutlarını `python -m drone_service` ile inceleyebilirsin.

## Komut ve API örnekleri

```json
{
  "status": "planned",
  "firmware_versions": [],
  "evidence": [],
  "notes": "Hardware implementation and validation are pending.",
  "required_mode": "unknown",
  "reference": {
    "state": "unmapped",
    "source_ids": [],
    "notes": "No exact model-specific reference mapping established."
  }
}
```
