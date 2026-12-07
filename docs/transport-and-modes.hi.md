# कनेक्शन, सत्र और फ़ैक्टरी मोड

<div dir="ltr">

[English](https://github.com/aytacengin/OSDSS/blob/main/docs/transport-and-modes.md) · [Türkçe](https://github.com/aytacengin/OSDSS/blob/main/docs/transport-and-modes.tr.md) · [简体中文](https://github.com/aytacengin/OSDSS/blob/main/docs/transport-and-modes.zh.md) · **हिन्दी** · [العربية](https://github.com/aytacengin/OSDSS/blob/main/docs/transport-and-modes.ar.md)

</div>

LibUSB और serial/COM साझा connection layer उपयोग करते हैं। Factory mode में जाना और लौटना अभी अलग, गैर-लागू service capabilities हैं, जो हर aircraft profile में घोषित हैं।

## डेस्कटॉप कनेक्शन का मैन्युअल चयन

डिफ़ॉल्ट डेस्कटॉप इंटरफ़ेस सभी उपलब्ध COM और USB/LibUSB कनेक्शन सूचीबद्ध करता है। सूची बनाना या ताज़ा करना केवल खोज है; इससे मॉडल या फर्मवेयर क्वेरी नहीं भेजी जाती। सटीक कनेक्शन चुनकर **जोड़ें** दबाने पर केवल उसी उपकरण का मॉडल और फर्मवेयर पूछा जाता है और पहचान को 59-प्रोफ़ाइल कैटलॉग से मिलाया जाता है। चुना कनेक्शन टूटने या गायब होने पर किसी दूसरे उपकरण पर नहीं जाता। कनेक्शन का सूचीबद्ध होना उपकरण समर्थन का प्रमाण नहीं; उसे चुनना भौतिक पहचान या दूरस्थ स्रोत को सत्यापित नहीं करता, न लिखने या गति की अनुमति देता है।

तकनीशियन के कंप्यूटर पर सर्विस कार्यक्षेत्र के कनेक्शन ताज़ा करें, इच्छित COM या USB/LibUSB एंडपॉइंट चुनें और **जोड़ें** दबाएँ। केवल चुने एंडपॉइंट से क्वेरी होती है। **सत्यापित दूरस्थ कनेक्शन** लेबल के लिए ब्रिज स्रोत से जुड़ा प्रमाण चाहिए; केवल मैन्युअल चयन पर्याप्त नहीं है और असत्यापित स्रोत को **स्रोत सत्यापित नहीं है** दिखाया जाता है। कनेक्शन टूटने पर लक्ष्य किसी दूसरे उपकरण पर नहीं बदलता।

उन्नत कैलिब्रेशन के लिए अलग, पहले से मौजूद नियंत्रक relay `127.0.0.1:40007` अभी भी आवश्यक है; COM/LibUSB कनेक्शन चुनना या USB Bridge उपयोग करना यह relay नहीं बनाता। फ्लैश या मोड बदलने से USB PID, इंटरफ़ेस या COM पता बदल सकता है। इन बदलावों के बाद अपने-आप जारी रहने का वादा नहीं है: सूची ताज़ा करें, वापस आए कनेक्शन को स्पष्ट रूप से चुनें और अगली कार्रवाई से पहले पहचान जाँचें। दूरस्थ परिवहन उपलब्ध होना यह साबित नहीं करता कि हर सर्विस मॉड्यूल दूर से काम करता है या मॉडल/फर्मवेयर संयोजन हार्डवेयर पर सत्यापित है।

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
