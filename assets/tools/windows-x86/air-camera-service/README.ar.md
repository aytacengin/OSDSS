# ملفات مساعدة مرجعية لخدمة كاميرا Air على Windows x86

<div dir="ltr">

[English](https://github.com/aytacengin/OSDSS/blob/main/assets/tools/windows-x86/air-camera-service/README.md) · [Türkçe](https://github.com/aytacengin/OSDSS/blob/main/assets/tools/windows-x86/air-camera-service/README.tr.md) · [简体中文](https://github.com/aytacengin/OSDSS/blob/main/assets/tools/windows-x86/air-camera-service/README.zh.md) · [हिन्दी](https://github.com/aytacengin/OSDSS/blob/main/assets/tools/windows-x86/air-camera-service/README.hi.md) · **العربية**

</div>

<div dir="rtl">

يجمع هذا المجلد ملفات مساعدة مرجعية مستقلة لـDJI Air 2 (`WM231`) وAir 2S (`WM232`). حُفظ `fastboot.exe` و`libusbex.exe` المرجعيان دون تعديل مع مكتبات Windows x86 المرافقة. لا يُربط أي طراز Mini بهذه الحزمة.

## التنزيلات

</div>
<div dir="ltr">

| الملف | البايتات | التنزيل |
| --- | --- | --- |
| `fastboot.exe` | 1,775,104 | [تنزيل](https://github.com/aytacengin/OSDSS/raw/refs/heads/main/assets/tools/windows-x86/air-camera-service/fastboot.exe) |
| `libusbex.exe` | 149,504 | [تنزيل](https://github.com/aytacengin/OSDSS/raw/refs/heads/main/assets/tools/windows-x86/air-camera-service/libusbex.exe) |
| `libusb0.dll` | 65,592 | [تنزيل](https://github.com/aytacengin/OSDSS/raw/refs/heads/main/assets/tools/windows-x86/air-camera-service/libusb0.dll) |
| `AdbWinApi.dll` | 97,792 | [تنزيل](https://github.com/aytacengin/OSDSS/raw/refs/heads/main/assets/tools/windows-x86/air-camera-service/AdbWinApi.dll) |
| `AdbWinUsbApi.dll` | 62,976 | [تنزيل](https://github.com/aytacengin/OSDSS/raw/refs/heads/main/assets/tools/windows-x86/air-camera-service/AdbWinUsbApi.dll) |

</div>
<div dir="rtl">

احتفظ بالملفات التنفيذية/المكتبات الخمسة في المجلد نفسه. يقدم `libusb0.dll` واجهة libusb0 القديمة لفضاء المستخدم، وهي مختلفة عن مكتبة libusb1 التي توفرها إضافة Python المسماة `transport`.

## هوية الملفات ومصدرها

محتويات الأقسام التنفيذية والاستيرادات في fastboot المرجعي لـAir مطابقة لـGoogle Platform-Tools 33.0.3، مع اختلاف أربعة بايتات في حقلي PE-header `SizeOfCode` / `CheckSum`. لم تُعدل بايتات الملف المرجعي المقدم. مكتبات Android من أرشيف Google الرسمي، ويسجل البيان مصدر libusb0 وحدود التحقق من أصله.

SHA-256:

- `fastboot.exe`: `3b14a75b128a2064c59e865929a6ebc7e973319f851e8c1c3968c2a5b256e4a1`.
- `libusbex.exe`: `ab941bb09aa98fe34cdf265fa888a88e1bfb05e10c027098fa24b08166e1b706`.
- `libusb0.dll`: `fc4d38225ecc729970930d991994fd63623a789551b23a7ed5d2a6c4b6e6d1f7`.
- `AdbWinApi.dll`: `d60103a5e99bc9888f786ee916f5d6e45493c3247972cb053833803de7e95cf9`.
- `AdbWinUsbApi.dll`: `25207c506d29c4e8dceb61b4bd50e8669ba26012988a43fbf26a890b1e60fc97`.

حُفظ `NOTICE.txt` الأصلي من Google. أما `COPYING_LGPL.txt` فهو نص LGPLv3 غير معدل من مصدر libusb-win32 الحالي، ولم تطابقه المراجعة بإشعار الإصدار 1.2.6.0 ولا يثبت أصالة DLL المحلي. يُقدّم `libusbex.exe` كما ورد، ولم يُثبت مصدره/ترخيصه المستقل. لا تُمنح ملفات الطرف الثالث هذه رخصة المشروع العامة.

يضيف هذا النشر ملفات قابلة للتنزيل، لا محول تنفيذ OSDSS أو مثبت USB تلقائياً أو إصلاح 10016 كاملاً. لا تثبت فحوص الملفات الثابتة توافق العتاد/firmware.

[بيان الملفات](manifest.json) · الإشعارات ونص الترخيص المرفق: [COPYING_LGPL.txt](COPYING_LGPL.txt) · [NOTICE.txt](NOTICE.txt) · [نص GPLv3 المشار إليه في LGPLv3](../../../../LICENSE)

صفحات ملفات الطرازات: [Air 2 / WM231](../../../../assets/camera-service/dji-air-2/README.ar.md) · [Air 2S / WM232](../../../../assets/camera-service/dji-air-2s/README.ar.md)

</div>
