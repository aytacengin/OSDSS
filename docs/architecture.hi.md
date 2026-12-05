# वास्तुकला

<div dir="ltr">

[English](https://github.com/aytacengin/OSDSS/blob/main/docs/architecture.md) · [Türkçe](https://github.com/aytacengin/OSDSS/blob/main/docs/architecture.tr.md) · [简体中文](https://github.com/aytacengin/OSDSS/blob/main/docs/architecture.zh.md) · **हिन्दी** · [العربية](https://github.com/aytacengin/OSDSS/blob/main/docs/architecture.ar.md)

</div>

दायरा DJI ड्रोन है; कंट्रोलर और अन्य ब्रांड अलग भविष्य का निर्णय हैं। Python API/CLI सटीक प्रोफ़ाइल चुनता है। स्वतंत्र मॉड्यूल साझा session उपयोग करते हैं; भविष्य के protocol adapters सामान्य transport contract से LibUSB/COM drivers तक पहुँचेंगे। स्थानीय दस्तावेज़ उपकरण से स्वतंत्र हैं।

Schema 2 स्रोत के कथन और OSDSS कार्यान्वयन अलग रखता है। मुख्य स्रोत के 57 और Android के 2 अतिरिक्त कोड कुल 59 रिकॉर्ड हैं, 59 प्रमाणित उत्पाद नहीं। 11 मॉड्यूल सामान्य/उन्नत गिम्बल और device modes अलग रखते हैं। `transport.py` में `Endpoint`, `Transport`, `TransportBackend` contracts हैं; वास्तविक drivers नहीं। `device_session.py` synthetic observations से जाँचा offline identity/reconnect model है।

Transport bytes, partial writes, timeout और disconnect संभालता है, गिम्बल अर्थ या mode नहीं चुनता। Protocol adapter framing और मॉडल-विशिष्ट उत्तर संभालेगा। भविष्य का runtime एक connection रखेगा और transactions क्रम से चलाएगा।

`DeviceSession` प्रोफ़ाइल, कई प्रमाणों से पुष्ट पहचान और physical topology रखता है। हर reconnect नया discovery generation माँगता है। USB address, PID या COM नाम पहचान नहीं है। कई matches, उसी port पर दूसरा device, अपूर्ण प्रमाण या गलत mode session को तैयार नहीं बनाते। Offline model केवल दिए observations जाँचता है; hardware authenticate नहीं करता। Adapter नई पहचान/mode evidence ले; bootloader पर्याप्त प्रमाण न दे तो अपने आप आगे न बढ़े।

`device_modes` में `read_mode`, `enter_factory`, `exit_factory` हैं। `expect_reconnect()` पुराने observations हटाता है, command नहीं भेजता; `reconnect()` अपेक्षित उपकरण/mode की नई जानकारी लेता है। Connection न mode परिवर्तन सिद्ध करता है, न कार्य पूरा होना। `required_mode`: `unknown`, `normal`, `factory`, `bootloader`, `any`। 40021 repair की शर्तें Android calibration पर लागू न मानें। `session.ready` या `verified` command नहीं चलाते। विफलता पर वास्तविक परिणाम और अंतिम ज्ञात mode बताएँ।

`board_reader` decode करता है, `board_model` exact pin/net और layers index करता है, वैकल्पिक `board_widget.BoardWidget` Qt view देता है। Host window/event loop का स्वामी है; EXE भविष्य में। Position change प्रक्रिया का चरण है, अलग प्रमाणित क्षमता नहीं; STOP से device abort सिद्ध नहीं होता। Errors, parameters, Vision/ToF, firmware, radio, board और battery अलग मॉड्यूल हैं। Battery को अपनी controller पहचान और board को सही revision चाहिए। [PCB](pcb-widget.hi.md), [प्रोफ़ाइल](device-profiles.hi.md), [मॉडल](model-matrix.hi.md), [गिम्बल](advanced-gimbal.hi.md), [कनेक्शन](transport-and-modes.hi.md)।
