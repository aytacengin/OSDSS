# उन्नत गिम्बल कैलिब्रेशन संदर्भ

<div dir="ltr">

[English](https://github.com/aytacengin/OSDSS/blob/main/docs/advanced-gimbal.md) · [Türkçe](https://github.com/aytacengin/OSDSS/blob/main/docs/advanced-gimbal.tr.md) · [简体中文](https://github.com/aytacengin/OSDSS/blob/main/docs/advanced-gimbal.zh.md) · **हिन्दी** · [العربية](https://github.com/aytacengin/OSDSS/blob/main/docs/advanced-gimbal.ar.md)

</div>

`advanced_gimbal_calibration` सामान्य `gimbal_calibration` से अलग है। OSDSS में live calibration अभी port नहीं हुआ। [मॉडल सूची](model-matrix.hi.md)।

वर्तमान `MainActivity.smali` और saved original Java का `runWorker` साझा workflow है। Model branch display name बदलती है; अज्ञात लेकिन जवाब देने वाला उपकरण भी आगे जा सकता है। Model-specific compatibility allowlist नहीं है। 23 recognition entries, 23 सफल hardware implementations नहीं हैं; सूची से अनुपस्थिति incompatibility नहीं है।

Desktop `_ADVANCED_DEVTOOL_UNSUPPORTED` 10 aircraft codes रोकता है और app शुरुआत में जाँचता है; Air 2, Air 2S, Mini 3 Pro Android में पहचाने जाते हैं। छह registered Mavic 3 codes Joint Coarse चुनते हैं, अन्य enabled codes DevMode। Bulk flag सफलता का प्रमाण नहीं। स्रोत WM265E पर 2026-09-03 सफल live repair तथा WA151 पर 2026-09-04 yaw केंद्रित न होने से failure बताता है। Exact firmware और reviewed raw logs इस metadata में नहीं हैं।

दी गई APK `android/digitech-gimbal/inceleme/original.apk` के समान है: package `com.openfcc.advcali121v3`, version `1.21.4`, 25,060 bytes, SHA-256 `620c88c1d2c011198406a30ad9bfeb9a4b171efdd019663b631379904243d942`। वर्तमान manifest `com.digitech.gimbal`, `1.25.3` है, उस APK के reproducible build का प्रमाण नहीं। 23 pairs DEX, saved Java और current smali में जाँचे गए, hardware पर नहीं।

`calibrate` तैयारी/position change वाला एक workflow; exact model/firmware और required mode अनिश्चित। `observe_progress` उसी में progress/terminal messages हैं, अलग query सिद्ध नहीं। `cancel` app STOP request है, device abort प्रमाणित नहीं। Vertical position एक चरण है; अलग capability नहीं। अलग 40021 Gimbal IMU repair की factory-mode शर्त यहाँ लागू नहीं मानें।

Mini 4K के `WA1617`/`WM1617` अलग रखें, automatic alias नहीं। Mini 3 Pro desktop में disabled, Android में साझा path है। Lito 1 `WA152` केवल Android record है। पुनः उपयोग से पहले origin, dependencies और redistribution अधिकार जाँचें। APK/raw commands प्रकाशित नहीं होते। Hash/path/locations [reference catalog](../src/drone_service/reference_catalog.json) के `advanced_calibration_review` में हैं।
