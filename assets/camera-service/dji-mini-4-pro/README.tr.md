# DJI Mini 4 Pro dosyaları (WA140)

<div dir="ltr">

[English](https://github.com/aytacengin/OSDSS/blob/main/assets/camera-service/dji-mini-4-pro/README.md) · **Türkçe** · [简体中文](https://github.com/aytacengin/OSDSS/blob/main/assets/camera-service/dji-mini-4-pro/README.zh.md) · [हिन्दी](https://github.com/aytacengin/OSDSS/blob/main/assets/camera-service/dji-mini-4-pro/README.hi.md) · [العربية](https://github.com/aytacengin/OSDSS/blob/main/assets/camera-service/dji-mini-4-pro/README.ar.md)

</div>

İhtiyacınız olan dosyayı aşağıdan seçin. `.cali`, bu klasörde tutulan statik JSON kamera kalibrasyon şablonudur. Ayrı `.sig` firmware dosyası GitHub Releases üzerinden indirilir; E1E boot imajı değildir.

## İndirmeler

| Dosya | Tür | Bayt | İndir |
| --- | --- | --- | --- |
| `mini4p.cali` | JSON kalibrasyon şablonu | 1,038,948 | [Şablonu indir](https://github.com/aytacengin/OSDSS/raw/refs/heads/main/assets/camera-service/dji-mini-4-pro/mini4p.cali) |
| `wa140_0802_v10.08.04.08_20231220.pro.fw.sig` | Bağımsız firmware dosyası | 165,668,256 | [Firmware dosyasını indir](https://github.com/aytacengin/OSDSS/releases/download/camera-service-firmware-v1/wa140_0802_v10.08.04.08_20231220.pro.fw.sig) |

Her `.sig` dosyası 100 MiB sınırını aştığı için Git deposunun dışında, `camera-service-firmware-v1` yayınının dosyası olarak sunulur. **`git clone` ve GitHub “Code → Download ZIP” indirmesi bu dosyayı içermez.** Yukarıdaki firmware indirme bağlantısını kullanın. Bu model klasöründe `.cali` şablonu, metadata ve doğrudan indirme bağlantıları bulunur.

## Dosya kimliği ve kapsam

Firmware, referans v3_4 EXE dosyasının CArchive içindeki `fw` üyelerinden EXE çalıştırılmadan ve baytları değiştirilmeden çıkarıldı. İlgili referans `cali_fw` kopyasıyla da aynıdır. Kaynak EXE SHA-256: `ad65f863d5fde018c99f233a89d01f2f5df737a199beaa54943a61a4487c3f5f`.

SHA-256:

- `mini4p.cali`: `478ad835f3bfe11add9bcb744627e46db0e213f4c10b4cdb723d04ac4be00c99`.
- `wa140_0802_v10.08.04.08_20231220.pro.fw.sig`: `9d11a28cb5ec1e5bfff7f21b5d3ef99ed6e633ed46fbc18079d4544bdcc42085`.

Bu özetler verilen dosyaların kimliğini belirler; üretici imzasının özgünlüğünü veya cihaz/firmware uyumluluğunu doğrulamaz. Bu yayın bağımsız dosyalar sunar; çalıştırılabilir erişim ya da tamamlanmış 10016 onarım akışı sunmaz.

Mini 4 Pro şablonu özgün `SERIAL_NUMBER` alanını korur; herhangi bir kameraya doğrudan yazılabilecek evrensel şablon değildir.

[Model metadatası](manifest.json) · [Tüm kamera servis dosyaları](../../../docs/air-camera-files.tr.md)
