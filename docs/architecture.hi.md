# वास्तुकला

<div dir="ltr">

[English](https://github.com/aytacengin/OSDSS/blob/main/docs/architecture.md) · [Türkçe](https://github.com/aytacengin/OSDSS/blob/main/docs/architecture.tr.md) · [简体中文](https://github.com/aytacengin/OSDSS/blob/main/docs/architecture.zh.md) · **हिन्दी** · [العربية](https://github.com/aytacengin/OSDSS/blob/main/docs/architecture.ar.md)

</div>

दायरा DJI ड्रोन है; controllers और अन्य brands अलग भविष्य का निर्णय हैं। Python API/CLI सटीक profile चुनती है। `service_cli` सामान्य operations में स्पष्ट रूप से चुना endpoint खोलता है, मॉडल जाँचता है और अंत में connection बंद करता है। स्थानीय board/document tools डिवाइस से स्वतंत्र हैं।

Schema 2 reference declarations और OSDSS implementation अलग रखता है। मुख्य source के 57 तथा Android के 2 अतिरिक्त codes मिलाकर 59 records हैं, 59 verified products नहीं। 11 modules standard/advanced gimbal और device modes अलग रखते हैं। `transport.py` साझा contracts और `live_transport.py` optional serial/COM तथा LibUSB backends देता है। `device_session.py` अभी भी synthetic observations से जाँचा offline identity/reconnect model है।

Transport bytes, partial writes, timeout और disconnect संभालता है; gimbal अर्थ या mode नहीं चुनता। सामान्य service code `camera_service.protocol` framing और `LegacyTransportAdapter` उपयोग करता है। हर CLI command एक connection का स्वामी है; Python API caller भी operations क्रम से चलाए। Camera queries, चार घोषित profiles में parameter operations और केवल WM162 का अलग experimental zero-point centering code है। सामान्य automatic calibration तथा mode-changing/reconnect का पूर्ण runtime अभी नहीं बना; advanced calibration का अलग experimental relay engine है। Model check hardware authentication या firmware compatibility सिद्ध नहीं करता। [सामान्य सेवाएँ](normal-services.hi.md)।

`DeviceSession` प्रोफ़ाइल, कई प्रमाणों से पुष्ट पहचान और physical topology रखता है। हर reconnect नया discovery generation माँगता है। USB address, PID या COM नाम पहचान नहीं है। कई matches, उसी port पर दूसरा device, अपूर्ण प्रमाण या गलत mode session को तैयार नहीं बनाते। Offline model केवल दिए observations जाँचता है; hardware authenticate नहीं करता। Adapter नई पहचान/mode evidence ले; bootloader पर्याप्त प्रमाण न दे तो अपने आप आगे न बढ़े।

`device_modes` में `read_mode`, `enter_factory`, `exit_factory` हैं। `expect_reconnect()` पुराने observations हटाता है, command नहीं भेजता; `reconnect()` अपेक्षित उपकरण/mode की नई जानकारी लेता है। Connection न mode परिवर्तन सिद्ध करता है, न कार्य पूरा होना। `required_mode`: `unknown`, `normal`, `factory`, `bootloader`, `any`। 40021 repair की शर्तें Android calibration पर लागू न मानें। `session.ready` या `verified` command नहीं चलाते। विफलता पर वास्तविक परिणाम और अंतिम ज्ञात mode बताएँ।

`board_reader` decode करता है, `board_model` exact pin/net और layers index करता है, वैकल्पिक `board_widget.BoardWidget` Qt view देता है। Host window/event loop का स्वामी है; EXE भविष्य में। Position change प्रक्रिया का चरण है, अलग प्रमाणित क्षमता नहीं; STOP से device abort सिद्ध नहीं होता। Errors, parameters, Vision/ToF, firmware, radio, board और battery अलग मॉड्यूल हैं। Battery को अपनी controller पहचान और board को सही revision चाहिए। [PCB](pcb-widget.hi.md), [प्रोफ़ाइल](device-profiles.hi.md), [मॉडल](model-matrix.hi.md), [गिम्बल](advanced-gimbal.hi.md), [कनेक्शन](transport-and-modes.hi.md)।

Experimental advanced calibration अब Android स्रोत से आए engine और controller पर मौजूद `127.0.0.1:40007` relay का उपयोग करता है। CLI trial profiles WM231, WM232, WM162 और WA140 हैं; यह hardware support का दावा नहीं। भौतिक स्थिति के निर्देश events से आते हैं। Cancel केवल निगरानी रोकता है, device stop की पुष्टि नहीं; device-side `cancel` planned है। OSDSS में किसी model/firmware combination का hardware verification नहीं हुआ। [उन्नत कैलिब्रेशन गाइड](advanced-gimbal.hi.md)।

यह स्थानीय controller relay PC serial/COM और LibUSB से अलग transport है। Controller service profile नहीं जोड़ा गया और Android USB-host/permission layer port नहीं हुई। `controller_relay.open_controller_relay` standard library उपयोग करता है; relay स्थापित या forward नहीं करता।
