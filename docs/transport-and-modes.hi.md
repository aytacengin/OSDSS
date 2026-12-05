# कनेक्शन, सत्र और फ़ैक्टरी मोड

<div dir="ltr">

[English](https://github.com/aytacengin/OSDSS/blob/main/docs/transport-and-modes.md) · [Türkçe](https://github.com/aytacengin/OSDSS/blob/main/docs/transport-and-modes.tr.md) · [简体中文](https://github.com/aytacengin/OSDSS/blob/main/docs/transport-and-modes.zh.md) · **हिन्दी** · [العربية](https://github.com/aytacengin/OSDSS/blob/main/docs/transport-and-modes.ar.md)

</div>

LibUSB और serial/COM साझा connection layer में हैं; factory mode हर aircraft profile का अलग service module है।

`transport.py` discovery/read/write/close contracts है, real drivers port नहीं हुए। Protocol adapters की model-specific framing/replies planned हैं। `device_session.py` synthetic tests वाला offline identity/connection/mode model है। `device_modes` query/factory entry/normal return की definitions है, hardware commands नहीं। Gimbal, parameter, Vision और battery implementations भविष्य में हैं।

क्रम: exact profile चुनें→endpoints फिर खोजें→model, corroborated identity और physical topology जाँचें→implementation/firmware/required mode देखें→जरूरत पर reviewed model transition और पुराने observations invalid करें→उसी physical device को फिर पहचानकर expected mode जाँचें→shared session से operation→actual outcome और last known mode बताएँ। Connection/acknowledgement completion नहीं; normal return बिना verification सफल न कहें।

यह architectural contract है, कार्यशील device automation नहीं। Reboot में address/PID/interfaces/endpoints/COM बदल सकते हैं, उसी port पर दूसरा device हो सकता है। Missing/ambiguous identity पर automatic continuation रुके। Real drivers/adapters अलग बनने हैं।

`required_mode` prerequisite है, `unknown` अनिर्धारित है। अलग 40021 repair से advanced calibration की factory-mode शर्त सिद्ध नहीं होती।
