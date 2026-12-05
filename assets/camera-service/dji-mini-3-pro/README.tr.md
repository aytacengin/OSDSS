# DJI Mini 3 Pro dosyaları (WM162)

<div dir="ltr">

[English](https://github.com/aytacengin/OSDSS/blob/main/assets/camera-service/dji-mini-3-pro/README.md) · **Türkçe** · [简体中文](https://github.com/aytacengin/OSDSS/blob/main/assets/camera-service/dji-mini-3-pro/README.zh.md) · [हिन्दी](https://github.com/aytacengin/OSDSS/blob/main/assets/camera-service/dji-mini-3-pro/README.hi.md) · [العربية](https://github.com/aytacengin/OSDSS/blob/main/assets/camera-service/dji-mini-3-pro/README.ar.md)

</div>

İhtiyacınız olan dosyayı aşağıdan seçin. `.cali`, bu klasörde tutulan statik JSON kamera kalibrasyon şablonudur. Ayrı `.sig` firmware dosyası GitHub Releases üzerinden indirilir; E1E boot imajı değildir.

## İndirmeler

| Dosya | Tür | Bayt | İndir |
| --- | --- | --- | --- |
| `mini3p.cali` | JSON kalibrasyon şablonu | 1,282,413 | [Şablonu indir](https://github.com/aytacengin/OSDSS/raw/refs/heads/main/assets/camera-service/dji-mini-3-pro/mini3p.cali) |
| `wm162_0802_v10.01.39.28_20230414.pro.fw.sig` | Bağımsız firmware dosyası | 221,913,280 | [Firmware dosyasını indir](https://github.com/aytacengin/OSDSS/releases/download/camera-service-firmware-v1/wm162_0802_v10.01.39.28_20230414.pro.fw.sig) |

Her `.sig` dosyası 100 MiB sınırını aştığı için Git deposunun dışında, `camera-service-firmware-v1` yayınının dosyası olarak sunulur. **`git clone` ve GitHub “Code → Download ZIP” indirmesi bu dosyayı içermez.** Yukarıdaki firmware indirme bağlantısını kullanın. Bu model klasöründe `.cali` şablonu, metadata ve doğrudan indirme bağlantıları bulunur.

## Dosya kimliği ve kapsam

Firmware, referans v3_4 EXE dosyasının CArchive içindeki `fw` üyelerinden EXE çalıştırılmadan ve baytları değiştirilmeden çıkarıldı. İlgili referans `cali_fw` kopyasıyla da aynıdır. Kaynak EXE SHA-256: `ad65f863d5fde018c99f233a89d01f2f5df737a199beaa54943a61a4487c3f5f`.

SHA-256:

- `mini3p.cali`: `9ffd22a92cf241965719c5efa3264983bda71f81eb7320a664d2135cf9c0d1ed`.
- `wm162_0802_v10.01.39.28_20230414.pro.fw.sig`: `f6b772bb7d3e673b4e70808f8f3e4d96c6c3c8355880571c611b5e2f50605381`.

Bu özetler verilen dosyaların kimliğini belirler; üretici imzasının özgünlüğünü veya cihaz/firmware uyumluluğunu doğrulamaz. Bu yayın bağımsız dosyalar sunar; çalıştırılabilir erişim ya da tamamlanmış 10016 onarım akışı sunmaz.

Mini 3 Pro kalibrasyon şablonu değiştirilmeden korunur; herhangi bir kameraya doğrudan yazılabilecek evrensel şablon değildir.

[Model metadatası](manifest.json) · [Tüm kamera servis dosyaları](../../../docs/air-camera-files.tr.md)
