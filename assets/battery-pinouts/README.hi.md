# बैटरी पिनआउट संदर्भ

<div dir="ltr">

[English](https://github.com/aytacengin/OSDSS/blob/main/assets/battery-pinouts/README.md) · [Türkçe](https://github.com/aytacengin/OSDSS/blob/main/assets/battery-pinouts/README.tr.md) · [简体中文](https://github.com/aytacengin/OSDSS/blob/main/assets/battery-pinouts/README.zh.md) · **हिन्दी** · [العربية](https://github.com/aytacengin/OSDSS/blob/main/assets/battery-pinouts/README.ar.md)

</div>

OSDSS के मूल आरेखों में बैटरी को सामने से, कनेक्टर ऊपर रखकर दिखाया गया है। चिह्नित संपर्क बाएँ से दाएँ दिए गए हैं। तार जोड़ने से पहले बैटरी का संस्करण जाँचें।

| मॉडल | संपर्क, बाएँ से दाएँ |
| --- | --- |
| [DJI Mavic 2 Pro / Zoom](mavic-2-pro-zoom.png) | <bdi dir="ltr">+ · + · + · + · SDA · SCL · GND · GND · GND · GND</bdi> |
| [DJI Mavic Air](mavic-air.png) | <bdi dir="ltr">+ · + · + · + · SCL · SDA · GND · GND · GND · GND</bdi> |
| [DJI Air 2](mavic-air-2.png) | <bdi dir="ltr">+ · + · + · + · SCL · SDA · GND · GND · GND · GND</bdi> |
| [DJI Mini 2](mini-2.png) | <bdi dir="ltr">SCL · GND · + · + · GND · SDA</bdi> |
| [DJI Mavic Mini](mavic-mini.png) | <bdi dir="ltr">SCL · GND · + · + · GND · SDA</bdi> |

## CP2112 कनेक्शन सार

![CP2112 कनेक्शन सार](cp2112-connection.svg)

मूल OSDSS चित्र USB → CP2112 और SDA/SCL/GND सिग्नल कनेक्शन दिखाता है। यह सांकेतिक चित्र है, फ़ोटो या वास्तविक पिन क्रम का चित्र नहीं। अडैप्टर लेबल और बैटरी-विशिष्ट चित्र से वास्तविक पिन सत्यापित करें। लॉजिक/पुल-अप स्तर बैटरी के अनुकूल होना चाहिए; Silicon Labs मूल्यांकन बोर्ड के अंतर्निहित पुल-अप हर अडैप्टर में होने का अनुमान न लगाएँ। [CP2112 datasheet](https://www.silabs.com/documents/public/data-sheets/cp2112-datasheet.pdf) · [CP2112-EK](https://www.silabs.com/documents/public/user-guides/CP2112-EK.pdf).

कनेक्शन गाइड में आठ बैटरी संस्करणों के निर्माता स्रोत लिंक, नाममात्र वोल्टेज और चार्ज वोल्टेज सीमा भी हैं। ये विनिर्देश हैं, बाहरी बिजली स्रोत की सेटिंग नहीं। सभी बाहरी सप्लाई मान असत्यापित (`null`) हैं; Mini 2 स्रोतों का अंतर स्पष्ट दर्ज है। सटीक बैटरी लेबल और रिविज़न मिलाएँ; दी गई चार्ज सीमा सीधे टर्मिनलों पर लागू न करें। [battery-specs.json](battery-specs.json).
