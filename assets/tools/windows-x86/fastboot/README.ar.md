# Google fastboot 33.0.3 لنظام Windows x86

<div dir="ltr">

[English](https://github.com/aytacengin/OSDSS/blob/main/assets/tools/windows-x86/fastboot/README.md) · [Türkçe](https://github.com/aytacengin/OSDSS/blob/main/assets/tools/windows-x86/fastboot/README.tr.md) · [简体中文](https://github.com/aytacengin/OSDSS/blob/main/assets/tools/windows-x86/fastboot/README.zh.md) · [हिन्दी](https://github.com/aytacengin/OSDSS/blob/main/assets/tools/windows-x86/fastboot/README.hi.md) · **العربية**

</div>

<div dir="rtl">

يحتوي هذا المجلد ملفات مختارة وغير معدلة من أرشيف Google الرسمي Android SDK Platform-Tools 33.0.3 لويندوز. إنها حزمة أدوات عامة مستقلة؛ لم يُنفذ محول تشغيل fastboot في OSDSS أو مسار إصلاح 10016 كامل.

## تنزيل الملفات

</div>
<div dir="ltr">

| الملف | البايتات | التنزيل |
| --- | --- | --- |
| `fastboot.exe` | 1,775,104 | [تنزيل](https://github.com/aytacengin/OSDSS/raw/refs/heads/main/assets/tools/windows-x86/fastboot/fastboot.exe) |
| `AdbWinApi.dll` | 97,792 | [تنزيل](https://github.com/aytacengin/OSDSS/raw/refs/heads/main/assets/tools/windows-x86/fastboot/AdbWinApi.dll) |
| `AdbWinUsbApi.dll` | 62,976 | [تنزيل](https://github.com/aytacengin/OSDSS/raw/refs/heads/main/assets/tools/windows-x86/fastboot/AdbWinUsbApi.dll) |
| `NOTICE.txt` | 1,073,883 | [تنزيل](https://github.com/aytacengin/OSDSS/raw/refs/heads/main/assets/tools/windows-x86/fastboot/NOTICE.txt) |
| `source.properties` | 38 | [تنزيل](https://github.com/aytacengin/OSDSS/raw/refs/heads/main/assets/tools/windows-x86/fastboot/source.properties) |
| `manifest.json` | — | [تنزيل](https://github.com/aytacengin/OSDSS/raw/refs/heads/main/assets/tools/windows-x86/fastboot/manifest.json) |

</div>
<div dir="rtl">

احتفظ بـ`fastboot.exe` و`AdbWinApi.dll` و`AdbWinUsbApi.dll` معاً في المجلد نفسه. تأتي مكتبتا DLL المرافقتان من الأرشيف الأصلي نفسه. احتفظ بـ`NOTICE.txt` و`source.properties`؛ ويسجل `manifest.json` المصدر وبصمات الملفات.

الملف التنفيذي ومكتبتا DLL ملفات Windows x86 PE، وتظل مكتبات Windows النظامية/UCRT وبرنامج تشغيل مناسب للجهاز متطلبات خارجية. لا تثبت الحزمة برنامج تشغيل USB للنظام أو تربطه ولا تعدل الأذونات ولا تثبت توافق طراز DJI/firmware. لا تتضمن حزمة Google الرسمية هذه `libusbex`، لكنه موجود في حزمة Air المرجعية المنفصلة. لا يوجد محول تنفيذ OSDSS يستدعي أي حزمة منهما. [ملفات Air المساعدة وتفاصيلها](../air-camera-service/README.ar.md).

## المصدر والفحوص

لملف `fastboot.exe` في المرجع المقدم بصمة مختلفة. مصدر الملفات هنا أرشيف Google؛ ولا يُدّعى أنها مطابقة للمرجع أو بديل مباشر متوافق معه.

[أرشيف Google الأصلي](https://dl.google.com/android/repository/platform-tools_r33.0.3-windows.zip)

- ZIP SHA-256: `1e59afd40a74c5c0eab0a9fad3f0faf8a674267106e0b19921be9f67081808c2`.
- `fastboot.exe` SHA-256: `0fcd728122cfd2ed6ab2baaf98070ab484c1d55a4b4b20f6ae663ec3837801fb`.

فُحصت البصمات الثابتة واعتماديات PE. لا تُعد هذه الفحوص اختبارات جهاز أو إصلاح.

[بيان الملفات](manifest.json) · [الإشعارات الأصلية](NOTICE.txt) · [خدمات أجهزة Python العادية](../../../../docs/normal-services.ar.md)

</div>
