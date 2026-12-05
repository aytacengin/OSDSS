# DJI Air 2 dosyaları (WM231)

<div dir="ltr">

[English](https://github.com/aytacengin/OSDSS/blob/main/assets/camera-service/dji-air-2/README.md) · **Türkçe** · [简体中文](https://github.com/aytacengin/OSDSS/blob/main/assets/camera-service/dji-air-2/README.zh.md) · [हिन्दी](https://github.com/aytacengin/OSDSS/blob/main/assets/camera-service/dji-air-2/README.hi.md) · [العربية](https://github.com/aytacengin/OSDSS/blob/main/assets/camera-service/dji-air-2/README.ar.md)

</div>

İhtiyacınız olan kamera servis referans dosyasını aşağıdan seçin: modele özel kalibrasyon arşivi veya ayrı E1E dosyası.

## İndirmeler

| Dosya | Tür | Bayt | İndir |
| --- | --- | --- | --- |
| `air2-wm231-factory.zip` | Kalibrasyon imajı arşivi | 248,345 | [İndir](https://github.com/aytacengin/OSDSS/raw/refs/heads/main/assets/camera-service/dji-air-2/air2-wm231-factory.zip) |
| `e1e-bootarea.img.pro.enc` | Geçici boot/recovery referansı | 163,840 | [İndir](https://github.com/aytacengin/OSDSS/raw/refs/heads/main/assets/camera-service/dji-air-2/e1e-bootarea.img.pro.enc) |

ZIP, orijinal `factory.img` ve `manifest.json` dosyalarını içerir. Açılmış imajın boyutu **17,563,648 bayttır**.

Air 2 (`WM231`) için `factory.img`, Air 2S (`WM232`) için `cali.img` kullanılır. Bunlar farklı dosya sistemi imajlarıdır: Air 2 kamera kalibrasyonu ve kart kimliği; Air 2S ayrıca vision, ToF ve RF kalibrasyon verileri içerir.

`e1e-bootarea.img.pro.enc`, ayrı bir **163.840 baytlık** geçici boot/recovery referansıdır. İki Air klasöründeki E1E baytları aynıdır; bu dosya ZIP içindeki kalibrasyon imajı değildir.

## Dosya kimliği ve kapsam

SHA-256:

- `air2-wm231-factory.zip`: `3eeb1bfbf14455ab35fd93153bde77dcd1eed81084eb18d15b7fdf4da8ff761c`.
- `factory.img`: `d295992743e40f0788952552e9bb842d1d4da07668d5ae9fd304a0ba88632a27`.
- `e1e-bootarea.img.pro.enc`: `96ff0da46fe56e7ebdafe349b00a09cb8373c042923a61e7f862c85b01409fdb`.

Dosyalar referans baytlarını; kalibrasyon imajı da şablonun özgün kamera kimliğini korur. Evrensel kamera şablonu, tamamlanmış çalıştırılabilir 10016 onarımı veya cihaz/firmware uyumluluk kanıtı değildir; kaynak özetleri üreticinin orijinal stok dosyası olduğunu doğrulamaz.

[Model metadatası](manifest.json) · [Tüm kamera servis dosyaları](../../../docs/air-camera-files.tr.md)

## Ortak Windows x86 referans yardımcıları

[fastboot.exe](https://github.com/aytacengin/OSDSS/raw/refs/heads/main/assets/tools/windows-x86/air-camera-service/fastboot.exe) · [libusbex.exe](https://github.com/aytacengin/OSDSS/raw/refs/heads/main/assets/tools/windows-x86/air-camera-service/libusbex.exe) · [libusb0.dll](https://github.com/aytacengin/OSDSS/raw/refs/heads/main/assets/tools/windows-x86/air-camera-service/libusb0.dll) · [AdbWinApi.dll](https://github.com/aytacengin/OSDSS/raw/refs/heads/main/assets/tools/windows-x86/air-camera-service/AdbWinApi.dll) · [AdbWinUsbApi.dll](https://github.com/aytacengin/OSDSS/raw/refs/heads/main/assets/tools/windows-x86/air-camera-service/AdbWinUsbApi.dll)

Air 2 ve Air 2S bu indirilebilir yardımcı dosyaları ortak kullanır. Eski `libusb0.dll`, Python libusb1 desteğinden ayrıdır; dosyaları indirmek işletim sistemine USB sürücüsü kurmaz.

[Air yardımcı dosyaları ve ayrıntılar](../../tools/windows-x86/air-camera-service/README.tr.md)
