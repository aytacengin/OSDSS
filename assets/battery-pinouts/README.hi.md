# बैटरी पिनआउट संदर्भ

<div dir="ltr">

[English](https://github.com/aytacengin/OSDSS/blob/main/assets/battery-pinouts/README.md) · [Türkçe](https://github.com/aytacengin/OSDSS/blob/main/assets/battery-pinouts/README.tr.md) · [简体中文](https://github.com/aytacengin/OSDSS/blob/main/assets/battery-pinouts/README.zh.md) · **हिन्दी** · [العربية](https://github.com/aytacengin/OSDSS/blob/main/assets/battery-pinouts/README.ar.md)

</div>

दिए गए BatteryKiller संदर्भ प्रोग्रामों से पाँच मूल PNG पिनआउट चित्र। दर्शाए गए मॉडल का चित्र खोलने या डाउनलोड करने के लिए नीचे के लिंक उपयोग करें।

| मॉडल | PNG | आकार (बाइट) | मूल स्रोत शीर्षक |
| --- | --- | ---: | --- |
| DJI Mavic 2 Pro / Zoom | [खोलें / डाउनलोड](https://github.com/aytacengin/OSDSS/raw/refs/heads/main/assets/battery-pinouts/mavic-2-pro-zoom.png) | 200233 | `Mavic 2 pro/zoom` |
| DJI Mavic Air | [खोलें / डाउनलोड](https://github.com/aytacengin/OSDSS/raw/refs/heads/main/assets/battery-pinouts/mavic-air.png) | 204379 | `Mavic Air 1` |
| DJI Air 2 | [खोलें / डाउनलोड](https://github.com/aytacengin/OSDSS/raw/refs/heads/main/assets/battery-pinouts/mavic-air-2.png) | 201061 | `Mavic Air 2` |
| DJI Mini 2 | [खोलें / डाउनलोड](https://github.com/aytacengin/OSDSS/raw/refs/heads/main/assets/battery-pinouts/mini-2.png) | 168149 | `Mavic 2 mini` |
| DJI Mavic Mini | [खोलें / डाउनलोड](https://github.com/aytacengin/OSDSS/raw/refs/heads/main/assets/battery-pinouts/mavic-mini.png) | 259639 | `Mavic 1 mini` |

[manifest.json](manifest.json) प्रत्येक चित्र का आकार, SHA-256, मूल managed-resource प्रविष्टि, स्रोत EXE हैश और स्रोत UI टैब/कंट्रोल संबंध दर्ज करता है। दोनों संदर्भ EXE में PNG डेटा बाइट-दर-बाइट समान है; उसे दोबारा एन्कोड किए बिना निकाला गया है।

स्पष्ट मॉडल नाम प्रोजेक्ट कैटलॉग के अनुसार हैं; मूल स्रोत शीर्षक ऊपर सुरक्षित हैं। विशेष रूप से “Mavic 2 mini” को DJI Mini 2 और “Mavic 1 mini” को DJI Mavic Mini दिखाया गया है।

मॉडल/प्रोफ़ाइल संबंध केवल स्रोत चित्र की पहचान करते हैं। उनसे हर बैटरी रिविज़न की संगतता या सफल हार्डवेयर संचार सिद्ध नहीं होता। इस फ़ोल्डर में संदर्भ चित्र, दस्तावेज़ और मेटाडेटा हैं; EXE, DLL या बैटरी नियंत्रण प्रक्रिया शामिल नहीं है।

## CP2112 कनेक्शन सार

![CP2112 कनेक्शन सार](cp2112-connection.svg)

मूल OSDSS चित्र USB → CP2112 और SDA/SCL/GND सिग्नल कनेक्शन दिखाता है। यह सांकेतिक चित्र है, फ़ोटो या वास्तविक पिन क्रम का चित्र नहीं। अडैप्टर लेबल और बैटरी-विशिष्ट चित्र से वास्तविक पिन सत्यापित करें। लॉजिक/पुल-अप स्तर बैटरी के अनुकूल होना चाहिए; Silicon Labs मूल्यांकन बोर्ड के अंतर्निहित पुल-अप हर अडैप्टर में होने का अनुमान न लगाएँ। [CP2112 datasheet](https://www.silabs.com/documents/public/data-sheets/cp2112-datasheet.pdf) · [CP2112-EK](https://www.silabs.com/documents/public/user-guides/CP2112-EK.pdf).

कनेक्शन गाइड में आठ बैटरी संस्करणों के निर्माता स्रोत लिंक, नाममात्र वोल्टेज और चार्ज वोल्टेज सीमा भी हैं। ये विनिर्देश हैं, बाहरी बिजली स्रोत की सेटिंग नहीं। सभी बाहरी सप्लाई मान असत्यापित (`null`) हैं; Mini 2 स्रोतों का अंतर स्पष्ट दर्ज है। सटीक बैटरी लेबल और रिविज़न मिलाएँ; दी गई चार्ज सीमा सीधे टर्मिनलों पर लागू न करें। [battery-specs.json](battery-specs.json).
