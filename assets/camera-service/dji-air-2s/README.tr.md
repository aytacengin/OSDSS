# DJI Air 2S dosyaları (WM232)

<div dir="ltr">

[English](https://github.com/aytacengin/OSDSS/blob/main/assets/camera-service/dji-air-2s/README.md) · **Türkçe** · [简体中文](https://github.com/aytacengin/OSDSS/blob/main/assets/camera-service/dji-air-2s/README.zh.md) · [हिन्दी](https://github.com/aytacengin/OSDSS/blob/main/assets/camera-service/dji-air-2s/README.hi.md) · [العربية](https://github.com/aytacengin/OSDSS/blob/main/assets/camera-service/dji-air-2s/README.ar.md)

</div>

İhtiyacınız olan kamera servis referans dosyasını aşağıdan seçin: modele özel kalibrasyon arşivi veya ayrı E1E dosyası.

## İndirmeler

| Dosya | Tür | Bayt | İndir |
| --- | --- | --- | --- |
| `air2s-wm232-cali.zip` | Kalibrasyon imajı arşivi | 3,854,069 | [İndir](https://github.com/aytacengin/OSDSS/raw/refs/heads/main/assets/camera-service/dji-air-2s/air2s-wm232-cali.zip) |
| `e1e-bootarea.img.pro.enc` | Geçici boot/recovery referansı | 163,840 | [İndir](https://github.com/aytacengin/OSDSS/raw/refs/heads/main/assets/camera-service/dji-air-2s/e1e-bootarea.img.pro.enc) |

ZIP, orijinal `cali.img` ve `manifest.json` dosyalarını içerir. Açılmış imajın boyutu **67,108,864 bayttır**.

Air 2 (`WM231`) için `factory.img`, Air 2S (`WM232`) için `cali.img` kullanılır. Bunlar farklı dosya sistemi imajlarıdır: Air 2 kamera kalibrasyonu ve kart kimliği; Air 2S ayrıca vision, ToF ve RF kalibrasyon verileri içerir.

`e1e-bootarea.img.pro.enc`, ayrı bir **163.840 baytlık** geçici boot/recovery referansıdır. İki Air klasöründeki E1E baytları aynıdır; bu dosya ZIP içindeki kalibrasyon imajı değildir.

## Dosya kimliği ve kapsam

SHA-256:

- `air2s-wm232-cali.zip`: `932fcbd34cbf3eacd79483348a22a1eb5d6ece03f837468f170f6b73ee62a8d0`.
- `cali.img`: `d16c82fcd66ee9302fd6ee6df4fa07bd3fce5d94748fbfb759a92edbb4bb89de`.
- `e1e-bootarea.img.pro.enc`: `96ff0da46fe56e7ebdafe349b00a09cb8373c042923a61e7f862c85b01409fdb`.

Dosyalar referans baytlarını; kalibrasyon imajı da şablonun özgün kamera kimliğini korur. Evrensel kamera şablonu, tamamlanmış çalıştırılabilir 10016 onarımı veya cihaz/firmware uyumluluk kanıtı değildir; kaynak özetleri üreticinin orijinal stok dosyası olduğunu doğrulamaz.

[Model metadatası](manifest.json) · [Tüm kamera servis dosyaları](../../../docs/air-camera-files.tr.md)

## Ortak Windows x86 referans yardımcıları

[fastboot.exe](https://github.com/aytacengin/OSDSS/raw/refs/heads/main/assets/tools/windows-x86/air-camera-service/fastboot.exe) · [libusbex.exe](https://github.com/aytacengin/OSDSS/raw/refs/heads/main/assets/tools/windows-x86/air-camera-service/libusbex.exe) · [libusb0.dll](https://github.com/aytacengin/OSDSS/raw/refs/heads/main/assets/tools/windows-x86/air-camera-service/libusb0.dll) · [AdbWinApi.dll](https://github.com/aytacengin/OSDSS/raw/refs/heads/main/assets/tools/windows-x86/air-camera-service/AdbWinApi.dll) · [AdbWinUsbApi.dll](https://github.com/aytacengin/OSDSS/raw/refs/heads/main/assets/tools/windows-x86/air-camera-service/AdbWinUsbApi.dll)

Air 2 ve Air 2S bu indirilebilir yardımcı dosyaları ortak kullanır. Eski `libusb0.dll`, Python libusb1 desteğinden ayrıdır; dosyaları indirmek işletim sistemine USB sürücüsü kurmaz.

[Air yardımcı dosyaları ve ayrıntılar](../../tools/windows-x86/air-camera-service/README.tr.md)
