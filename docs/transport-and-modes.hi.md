# कनेक्शन, सत्र और फ़ैक्टरी मोड

<div dir="ltr">

[English](https://github.com/aytacengin/OSDSS/blob/main/docs/transport-and-modes.md) · [Türkçe](https://github.com/aytacengin/OSDSS/blob/main/docs/transport-and-modes.tr.md) · [简体中文](https://github.com/aytacengin/OSDSS/blob/main/docs/transport-and-modes.zh.md) · **हिन्दी** · [العربية](https://github.com/aytacengin/OSDSS/blob/main/docs/transport-and-modes.ar.md)

</div>

LibUSB और serial/COM साझा connection layer उपयोग करते हैं। Factory mode में जाना और लौटना अभी अलग, गैर-लागू service capabilities हैं, जो हर aircraft profile में घोषित हैं।

## लागू सामान्य कनेक्शन

- `transport.py`: साझा endpoint/discovery/read/write/close contracts।
- `live_transport.py`: optional `SerialBackend`, `LibUSBBackend`, सटीक endpoint चयन, समय-सीमित reads/writes, short-write/disconnect reporting और close। `LegacyTransportAdapter` इन्हें reference service interfaces से जोड़ता है।
- `identity.py` और `service_cli.py`: माँगे operation से पहले aircraft model पढ़कर तुलना करते हैं। हर command अपना connection रखता और अंत में बंद करता है। Model string authentication नहीं है।
- सामान्य सेवाएँ: Air 2/Air 2S camera identity queries; WM231/WM232/WM162/WA140 में experimental parameter operations; केवल WM162 में अलग experimental centering। [कमांड और Python API](normal-services.hi.md)।
- `device_session.py`: synthetic observations से जाँचा offline identity/reconnect/mode model। यह reconnect के बाद उसी physical device के होने का integrated proof नहीं है।
- `device_modes`: mode query, factory entry और normal return की profile definitions; device-mode commands का implementation नहीं है।

## Mode changes और reconnect भविष्य का काम

लक्षित क्रम है: exact profile चयन; current endpoints की खोज; model/identity/physical topology को कई प्रमाणों से जाँचना; implementation/firmware/required mode जाँचना; reviewed model-specific transition और पुराने observations invalid करना; expected mode में उसी physical device को फिर खोजना; operation तथा वास्तविक outcome/last known mode बताना। यह पूरा क्रम architectural contract है, मौजूदा सामान्य service commands का घोषित व्यवहार नहीं।

Reboot USB address/PID/interfaces/endpoints/COM बदल सकता है; उसी port पर दूसरा device हो सकता है। वर्तमान CLI अपने आप reconnect नहीं करता या factory-mode transition verify नहीं करता। Connection या acknowledgment अकेला completion नहीं है; missing/ambiguous identity का अनुमान न लगाएँ।

`required_mode` operation का prerequisite है; `unknown` अनिर्धारित है। अलग 40021 repair से advanced calibration की factory-mode आवश्यकता सिद्ध नहीं होती। सामान्य service source और offline tests हार्डवेयर/firmware compatibility सिद्ध नहीं करते। [संरचना](architecture.hi.md), [परीक्षण](testing.hi.md)।

Experimental advanced calibration अब Android स्रोत से आए engine और controller पर मौजूद `127.0.0.1:40007` relay का उपयोग करता है। CLI trial profiles WM231, WM232, WM162 और WA140 हैं; यह hardware support का दावा नहीं। भौतिक स्थिति के निर्देश events से आते हैं। Cancel केवल निगरानी रोकता है, device stop की पुष्टि नहीं; device-side `cancel` planned है। OSDSS में किसी model/firmware combination का hardware verification नहीं हुआ। [उन्नत कैलिब्रेशन गाइड](advanced-gimbal.hi.md)।

यह स्थानीय controller relay PC serial/COM और LibUSB से अलग transport है। Controller service profile नहीं जोड़ा गया और Android USB-host/permission layer port नहीं हुई। `controller_relay.open_controller_relay` standard library उपयोग करता है; relay स्थापित या forward नहीं करता।
