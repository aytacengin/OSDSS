# Windows x86 için Google fastboot 33.0.3

<div dir="ltr">

[English](https://github.com/aytacengin/OSDSS/blob/main/assets/tools/windows-x86/fastboot/README.md) · **Türkçe** · [简体中文](https://github.com/aytacengin/OSDSS/blob/main/assets/tools/windows-x86/fastboot/README.zh.md) · [हिन्दी](https://github.com/aytacengin/OSDSS/blob/main/assets/tools/windows-x86/fastboot/README.hi.md) · [العربية](https://github.com/aytacengin/OSDSS/blob/main/assets/tools/windows-x86/fastboot/README.ar.md)

</div>

Bu klasör, Google'ın resmî Android SDK Platform-Tools 33.0.3 Windows arşivinden alınan seçili ve değiştirilmemiş dosyaları içerir. Bağımsız, genel amaçlı bir araç paketidir; OSDSS fastboot çalışma adaptörü veya tamamlanmış 10016 onarım akışı uygulanmadı.

## Dosyaları indir

| Dosya | Bayt | İndir |
| --- | --- | --- |
| `fastboot.exe` | 1,775,104 | [İndir](https://github.com/aytacengin/OSDSS/raw/refs/heads/main/assets/tools/windows-x86/fastboot/fastboot.exe) |
| `AdbWinApi.dll` | 97,792 | [İndir](https://github.com/aytacengin/OSDSS/raw/refs/heads/main/assets/tools/windows-x86/fastboot/AdbWinApi.dll) |
| `AdbWinUsbApi.dll` | 62,976 | [İndir](https://github.com/aytacengin/OSDSS/raw/refs/heads/main/assets/tools/windows-x86/fastboot/AdbWinUsbApi.dll) |
| `NOTICE.txt` | 1,073,883 | [İndir](https://github.com/aytacengin/OSDSS/raw/refs/heads/main/assets/tools/windows-x86/fastboot/NOTICE.txt) |
| `source.properties` | 38 | [İndir](https://github.com/aytacengin/OSDSS/raw/refs/heads/main/assets/tools/windows-x86/fastboot/source.properties) |
| `manifest.json` | — | [İndir](https://github.com/aytacengin/OSDSS/raw/refs/heads/main/assets/tools/windows-x86/fastboot/manifest.json) |

`fastboot.exe`, `AdbWinApi.dll` ve `AdbWinUsbApi.dll` dosyalarını aynı klasörde birlikte tutun. İki yardımcı DLL de aynı kaynak arşivden gelir. `NOTICE.txt` ve `source.properties` dosyalarını koruyun; `manifest.json` kökeni ve dosya özetlerini kaydeder.

EXE ve iki yardımcı DLL, Windows x86 PE dosyalarıdır. Windows sistem kütüphaneleri/UCRT ve uygun cihaz sürücüsü yine gereklidir. Paket işletim sistemine USB cihaz sürücüsü kurmaz veya bağlamaz, izinleri değiştirmez ve DJI model/firmware uyumluluğunu kanıtlamaz. Bu resmî Google paketinde `libusbex` yoktur; ayrı Air referans paketinde bu dosya bulunur. İki paketi çağıran bir OSDSS çalıştırma adaptörü uygulanmadı. [Air yardımcı dosyaları ve ayrıntılar](../air-camera-service/README.tr.md).

## Kaynak ve kontroller

Verilen referanstaki `fastboot.exe` farklı bir dosya özetine sahiptir. Buradaki dosyaların kaynağı Google arşividir; referansla aynı dosya olduğu veya doğrudan onun yerine kullanılabileceği iddia edilmez.

[Orijinal Google arşivi](https://dl.google.com/android/repository/platform-tools_r33.0.3-windows.zip)

- ZIP SHA-256: `1e59afd40a74c5c0eab0a9fad3f0faf8a674267106e0b19921be9f67081808c2`.
- `fastboot.exe` SHA-256: `0fcd728122cfd2ed6ab2baaf98070ab484c1d55a4b4b20f6ae663ec3837801fb`.

Statik dosya özetleri ve PE bağımlılıkları kontrol edildi. Bu kontroller cihaz veya onarım testi değildir.

[Dosya manifesti](manifest.json) · [Orijinal bildirimler](NOTICE.txt) · [Normal Python cihaz servisleri](../../../../docs/normal-services.tr.md)
