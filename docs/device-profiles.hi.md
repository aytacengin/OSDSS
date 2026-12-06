# उपकरण प्रोफ़ाइल

<div dir="ltr">

[English](https://github.com/aytacengin/OSDSS/blob/main/docs/device-profiles.md) · [Türkçe](https://github.com/aytacengin/OSDSS/blob/main/docs/device-profiles.tr.md) · [简体中文](https://github.com/aytacengin/OSDSS/blob/main/docs/device-profiles.zh.md) · **हिन्दी** · [العربية](https://github.com/aytacengin/OSDSS/blob/main/docs/device-profiles.ar.md)

</div>

हर मॉडल का JSON `src/drone_service/profiles/` में है। `mini-3-pro` जैसे exact ID उपयोग करें; समान नाम से अनुमान नहीं। Schema 2 fields: `schema_version`, `id`, `name`, `model_code`, `manufacturer`, `device_kind`, `reference_source_ids`, `transport_hints`, `modules`। हर मॉड्यूल/कार्य घोषित होना चाहिए; केवल aircraft स्वीकार हैं। बाहरी schema 1 को स्पष्ट migration चाहिए।

`planned` प्रस्तावित कार्य, `experimental` सीमाओं वाला विकास, `verified` निर्दिष्ट firmware के लिए reviewed evidence, `unsupported` कारण सहित अनुपलब्धता है। Loader missing/unknown operations, duplicate JSON keys और गलत schema अस्वीकार करता है। `verified` के लिए version/evidence जरूरी हैं, प्रमाण की सत्यता फिर भी समीक्षा माँगती है। खाली firmware list सभी versions नहीं; wildcard verification स्वीकार नहीं।

[59 code records](model-matrix.hi.md) पुराने/वैकल्पिक कोड रखते हैं, कंट्रोलर नहीं; विरोधी कोड अलग हैं। नया मॉडल जोड़ने के लिए संरचना कॉपी कर unique ID और सभी मॉडल डेटा बदलें, स्रोत लिखें और `planned` या कारणयुक्त `unsupported` रखें। दूसरे मॉडल की verification न लें। `python -m drone_service check-profiles` और tests चलाकर profile तथा संबंधित tests PR में दें।

अनुमानित USB endpoints या commands नहीं हैं। भविष्य की mapping में mode, firmware, identity और reconnect evidence चाहिए। फ़ोल्डर नाम PCB revision का प्रमाण नहीं है।

लागू CP2112/SBS बैटरी निदान backend, aircraft profiles से अलग है। सामान्य `sbs` read-only निदान के लिए सत्यापित DJI battery/controller profile जरूरी नहीं है। स्पष्ट रूप से चुनी गई `bq40z50` और `battery-killer-reference` reading profiles चार cells के voltage पढ़ना जोड़ती हैं; इन्हें चुनने से BMS, battery model, firmware या wiring की पहचान नहीं होती। व्यापक मॉडल-विशिष्ट parameter writes के लिए अलग, सटीक battery/BMS/firmware mapping और hardware validation जरूरी है। बैटरी parameters में लिखना, Unseal और PF clearing लागू नहीं हैं। [बैटरी सेवाएँ](battery-service.hi.md) देखें।

अलग प्रयोगात्मक पुनः प्रारंभ नए सिरे से पढ़े `DeviceType` और firmware device identity का `0x4500`, TI bq40z50-R2 उत्तर प्रारूप और firmware major version 2 से मिलान करता है। चयनित `bq40z50` प्रोफ़ाइल, स्पष्ट पुष्टि और `OperationStatus` में पहले से UNSEALED/FULL ACCESS जरूरी है; सील, अज्ञात या असमर्थित स्थिति में अनुरोध नहीं भेजा जाता। स्वचालित पुनः प्रयास के बिना एक अनुरोध भेजा जाता है। ट्रांसपोर्ट की स्वीकृति का परिणाम `unverified` है, सत्यापित पुनः प्रारंभ नहीं; अनिश्चित परिणाम `unknown` है। इस जाँच में वास्तविक फ़र्मवेयर उत्तर दर्ज होता है, जबकि सामान्य SBS रीडिंग में फ़र्मवेयर अभी भी अनुपलब्ध है। स्वचालित Unseal, PF clearing या key transfer नहीं होता। सिमुलेशन परीक्षण वास्तविक hardware validation नहीं हैं; डिवाइस की बताई पहचान वही पहचान बताने वाले कस्टम फ़र्मवेयर को अलग नहीं पहचान सकती और DJI बैटरी संगतता सिद्ध नहीं करती।

`reference.state`: `declared` स्रोत में घोषणा, `excluded` उस स्रोत की विधि से बाहर, `unmapped` exact mapping नहीं। ये execution status नहीं हैं। `source_ids` reference catalog से जुड़ते हैं। Advanced `calibrate` का यह field मुख्य desktop route है; Android recognition/shared flow `advanced_calibration_review` में अलग हैं। Desktop exclusion Android exclusion नहीं; shared flow सफलता नहीं।

`required_mode`: `unknown`, `normal`, `factory`, `bootloader`, `any`; unknown अनुमान की अनुमति नहीं। `transport_hints` स्रोत की preference है। Profiles में command packets या executable imports नहीं। `python -m drone_service` के साथ `matrix device_modes`, `matrix advanced_gimbal_calibration`, `references` देखें।

## कमांड और API उदाहरण

```json
{
  "status": "planned",
  "firmware_versions": [],
  "evidence": [],
  "notes": "Hardware implementation and validation are pending.",
  "required_mode": "unknown",
  "reference": {
    "state": "unmapped",
    "source_ids": [],
    "notes": "No exact model-specific reference mapping established."
  }
}
```
