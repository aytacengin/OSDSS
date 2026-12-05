# ملفات DJI Air 2 (WM231)

<div dir="ltr">

[English](https://github.com/aytacengin/OSDSS/blob/main/assets/camera-service/dji-air-2/README.md) · [Türkçe](https://github.com/aytacengin/OSDSS/blob/main/assets/camera-service/dji-air-2/README.tr.md) · [简体中文](https://github.com/aytacengin/OSDSS/blob/main/assets/camera-service/dji-air-2/README.zh.md) · [हिन्दी](https://github.com/aytacengin/OSDSS/blob/main/assets/camera-service/dji-air-2/README.hi.md) · **العربية**

</div>

<div dir="rtl">

اختر ملف خدمة الكاميرا المرجعي المطلوب أدناه: أرشيف المعايرة الخاص بالطراز أو ملف E1E المنفصل.

## التنزيلات

</div>
<div dir="ltr">

| الملف | النوع | البايتات | التنزيل |
| --- | --- | --- | --- |
| `air2-wm231-factory.zip` | أرشيف صورة المعايرة | 248,345 | [تنزيل](https://github.com/aytacengin/OSDSS/raw/refs/heads/main/assets/camera-service/dji-air-2/air2-wm231-factory.zip) |
| `e1e-bootarea.img.pro.enc` | مرجع إقلاع/استعادة مؤقت | 163,840 | [تنزيل](https://github.com/aytacengin/OSDSS/raw/refs/heads/main/assets/camera-service/dji-air-2/e1e-bootarea.img.pro.enc) |

</div>
<div dir="rtl">

يحتوي ZIP على `factory.img` الأصلي و`manifest.json`. حجم الصورة بعد فك الضغط **17,563,648 بايت**.

يستخدم Air 2 (`WM231`) ملف `factory.img`، ويستخدم Air 2S (`WM232`) ملف `cali.img`. إنهما صورتان مختلفتان لنظام الملفات: تتضمن Air 2 معايرة الكاميرا وهوية اللوحة، وتتضمن Air 2S أيضاً معايرة الرؤية وToF والترددات الراديوية.

ملف `e1e-bootarea.img.pro.enc` مرجع إقلاع/استعادة مؤقت منفصل بحجم **163,840 بايت**. تتطابق بايتات E1E في مجلدي Air، وهو ليس صورة المعايرة داخل ZIP.

## هوية الملفات والنطاق

SHA-256:

- `air2-wm231-factory.zip`: `3eeb1bfbf14455ab35fd93153bde77dcd1eed81084eb18d15b7fdf4da8ff761c`.
- `factory.img`: `d295992743e40f0788952552e9bb842d1d4da07668d5ae9fd304a0ba88632a27`.
- `e1e-bootarea.img.pro.enc`: `96ff0da46fe56e7ebdafe349b00a09cb8373c042923a61e7f862c85b01409fdb`.

تحفظ الملفات بايتات المرجع، وتحتفظ صورة المعايرة بهوية كاميرا القالب الأصلية. ليست قوالب كاميرا عامة أو إصلاح 10016 تنفيذياً كاملاً أو دليلاً على توافق العتاد/firmware؛ ولا تثبت بصمات المصدر أنها ملفات المصنع الأصلية.

[بيانات الطراز](manifest.json) · [كل ملفات خدمة الكاميرا](../../../docs/air-camera-files.ar.md)

## ملفات مساعدة مرجعية مشتركة لـWindows x86

[fastboot.exe](https://github.com/aytacengin/OSDSS/raw/refs/heads/main/assets/tools/windows-x86/air-camera-service/fastboot.exe) · [libusbex.exe](https://github.com/aytacengin/OSDSS/raw/refs/heads/main/assets/tools/windows-x86/air-camera-service/libusbex.exe) · [libusb0.dll](https://github.com/aytacengin/OSDSS/raw/refs/heads/main/assets/tools/windows-x86/air-camera-service/libusb0.dll) · [AdbWinApi.dll](https://github.com/aytacengin/OSDSS/raw/refs/heads/main/assets/tools/windows-x86/air-camera-service/AdbWinApi.dll) · [AdbWinUsbApi.dll](https://github.com/aytacengin/OSDSS/raw/refs/heads/main/assets/tools/windows-x86/air-camera-service/AdbWinUsbApi.dll)

يشترك Air 2 وAir 2S في هذه الملفات المساعدة القابلة للتنزيل. `libusb0.dll` القديم منفصل عن دعم Python libusb1؛ ولا تثبت هذه التنزيلات برنامج تشغيل USB للنظام.

[ملفات Air المساعدة وتفاصيلها](../../tools/windows-x86/air-camera-service/README.ar.md)

</div>
