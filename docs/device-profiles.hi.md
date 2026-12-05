# उपकरण प्रोफ़ाइल

<div dir="ltr">

[English](https://github.com/aytacengin/OSDSS/blob/main/docs/device-profiles.md) · [Türkçe](https://github.com/aytacengin/OSDSS/blob/main/docs/device-profiles.tr.md) · [简体中文](https://github.com/aytacengin/OSDSS/blob/main/docs/device-profiles.zh.md) · **हिन्दी** · [العربية](https://github.com/aytacengin/OSDSS/blob/main/docs/device-profiles.ar.md)

</div>

हर मॉडल का JSON `src/drone_service/profiles/` में है। `mini-3-pro` जैसे exact ID उपयोग करें; समान नाम से अनुमान नहीं। Schema 2 fields: `schema_version`, `id`, `name`, `model_code`, `manufacturer`, `device_kind`, `reference_source_ids`, `transport_hints`, `modules`। हर मॉड्यूल/कार्य घोषित होना चाहिए; केवल aircraft स्वीकार हैं। बाहरी schema 1 को स्पष्ट migration चाहिए।

`planned` प्रस्तावित कार्य, `experimental` सीमाओं वाला विकास, `verified` निर्दिष्ट firmware के लिए reviewed evidence, `unsupported` कारण सहित अनुपलब्धता है। Loader missing/unknown operations, duplicate JSON keys और गलत schema अस्वीकार करता है। `verified` के लिए version/evidence जरूरी हैं, प्रमाण की सत्यता फिर भी समीक्षा माँगती है। खाली firmware list सभी versions नहीं; wildcard verification स्वीकार नहीं।

[59 code records](model-matrix.hi.md) पुराने/वैकल्पिक कोड रखते हैं, कंट्रोलर नहीं; विरोधी कोड अलग हैं। नया मॉडल जोड़ने के लिए संरचना कॉपी कर unique ID और सभी मॉडल डेटा बदलें, स्रोत लिखें और `planned` या कारणयुक्त `unsupported` रखें। दूसरे मॉडल की verification न लें। `python -m drone_service check-profiles` और tests चलाकर profile तथा संबंधित tests PR में दें।

अनुमानित USB endpoints या commands नहीं हैं। भविष्य की mapping में mode, firmware, identity और reconnect evidence चाहिए। फ़ोल्डर नाम PCB revision का प्रमाण नहीं; battery के लिए अलग battery/controller profile चाहिए।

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
