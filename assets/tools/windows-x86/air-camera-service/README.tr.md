# Windows x86 için Air kamera servis referans yardımcıları

<div dir="ltr">

[English](https://github.com/aytacengin/OSDSS/blob/main/assets/tools/windows-x86/air-camera-service/README.md) · **Türkçe** · [简体中文](https://github.com/aytacengin/OSDSS/blob/main/assets/tools/windows-x86/air-camera-service/README.zh.md) · [हिन्दी](https://github.com/aytacengin/OSDSS/blob/main/assets/tools/windows-x86/air-camera-service/README.hi.md) · [العربية](https://github.com/aytacengin/OSDSS/blob/main/assets/tools/windows-x86/air-camera-service/README.ar.md)

</div>

Bu klasör, DJI Air 2 (`WM231`) ve Air 2S (`WM232`) için bağımsız referans yardımcı dosyalarını bir araya getirir. Referanstaki `fastboot.exe` ve `libusbex.exe`, Windows x86 yardımcı kütüphaneleriyle birlikte değiştirilmeden korunur. Bu paketle Mini modeli eşleştirilmez.

## İndirmeler

| Dosya | Bayt | İndir |
| --- | --- | --- |
| `fastboot.exe` | 1,775,104 | [İndir](https://github.com/aytacengin/OSDSS/raw/refs/heads/main/assets/tools/windows-x86/air-camera-service/fastboot.exe) |
| `libusbex.exe` | 149,504 | [İndir](https://github.com/aytacengin/OSDSS/raw/refs/heads/main/assets/tools/windows-x86/air-camera-service/libusbex.exe) |
| `libusb0.dll` | 65,592 | [İndir](https://github.com/aytacengin/OSDSS/raw/refs/heads/main/assets/tools/windows-x86/air-camera-service/libusb0.dll) |
| `AdbWinApi.dll` | 97,792 | [İndir](https://github.com/aytacengin/OSDSS/raw/refs/heads/main/assets/tools/windows-x86/air-camera-service/AdbWinApi.dll) |
| `AdbWinUsbApi.dll` | 62,976 | [İndir](https://github.com/aytacengin/OSDSS/raw/refs/heads/main/assets/tools/windows-x86/air-camera-service/AdbWinUsbApi.dll) |

Beş EXE/DLL dosyasını aynı klasörde birlikte tutun. `libusb0.dll`, eski kullanıcı alanı libusb0 arayüzünü sağlar; Python `transport` ek bağımlılığının sunduğu libusb1 kütüphanesinden farklıdır.

## Dosya kimliği ve kaynak

Air referansındaki fastboot, Google Platform-Tools 33.0.3 ile aynı çalıştırılabilir bölüm içeriklerine ve içe aktarımlara sahiptir; `SizeOfCode` / `CheckSum` alanlarındaki dört PE başlık baytı farklıdır. Verilen referans dosyasının baytları değiştirilmedi. Android DLL'leri resmî Google arşivindendir; manifest libusb0 kaynağını ve kaynak doğrulamasının sınırlarını kaydeder.

SHA-256:

- `fastboot.exe`: `3b14a75b128a2064c59e865929a6ebc7e973319f851e8c1c3968c2a5b256e4a1`.
- `libusbex.exe`: `ab941bb09aa98fe34cdf265fa888a88e1bfb05e10c027098fa24b08166e1b706`.
- `libusb0.dll`: `fc4d38225ecc729970930d991994fd63623a789551b23a7ed5d2a6c4b6e6d1f7`.
- `AdbWinApi.dll`: `d60103a5e99bc9888f786ee916f5d6e45493c3247972cb053833803de7e95cf9`.
- `AdbWinUsbApi.dll`: `25207c506d29c4e8dceb61b4bd50e8669ba26012988a43fbf26a890b1e60fc97`.

Google'ın orijinal `NOTICE.txt` dosyası korunur. `COPYING_LGPL.txt`, güncel libusb-win32 kaynağından değiştirilmeden alınan LGPLv3 metnidir; 1.2.6.0 sürümünün bildirimiyle eşleştirilmedi ve yerel DLL'nin özgünlüğünü doğrulamaz. `libusbex.exe` verildiği haliyle sunulur; ayrı kökeni/lisansı belirlenmedi. Bu üçüncü taraf dosyalarına projenin genel lisansı atanmaz.

Bu yayın indirilebilir dosyalar ekler; OSDSS çalıştırma adaptörü, otomatik USB sürücü kurucusu veya tam 10016 onarımı eklemez. Statik dosya kontrolleri cihaz/firmware uyumluluğunu kanıtlamaz.

[Dosya manifesti](manifest.json) · Birlikte verilen bildirim ve lisans metni: [COPYING_LGPL.txt](COPYING_LGPL.txt) · [NOTICE.txt](NOTICE.txt) · [LGPLv3 metninin atıf yaptığı GPLv3 metni](../../../../LICENSE)

Model dosya sayfaları: [Air 2 / WM231](../../../../assets/camera-service/dji-air-2/README.tr.md) · [Air 2S / WM232](../../../../assets/camera-service/dji-air-2s/README.tr.md)
