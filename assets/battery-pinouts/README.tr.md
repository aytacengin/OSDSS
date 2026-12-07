# Batarya pin bağlantı görselleri

<div dir="ltr">

[English](https://github.com/aytacengin/OSDSS/blob/main/assets/battery-pinouts/README.md) · **Türkçe** · [简体中文](https://github.com/aytacengin/OSDSS/blob/main/assets/battery-pinouts/README.zh.md) · [हिन्दी](https://github.com/aytacengin/OSDSS/blob/main/assets/battery-pinouts/README.hi.md) · [العربية](https://github.com/aytacengin/OSDSS/blob/main/assets/battery-pinouts/README.ar.md)

</div>

OSDSS çizimleri, bataryaya karşıdan ve konnektör üstte olacak şekilde bakıldığında etiketli kontakları soldan sağa gösterir. Bağlantıdan önce batarya revizyonunu kontrol edin.

| Model | Soldan sağa kontaklar |
| --- | --- |
| [DJI Mavic 2 Pro / Zoom](mavic-2-pro-zoom.png) | <bdi dir="ltr">+ · + · + · + · SDA · SCL · GND · GND · GND · GND</bdi> |
| [DJI Mavic Air](mavic-air.png) | <bdi dir="ltr">+ · + · + · + · SCL · SDA · GND · GND · GND · GND</bdi> |
| [DJI Air 2](mavic-air-2.png) | <bdi dir="ltr">+ · + · + · + · SCL · SDA · GND · GND · GND · GND</bdi> |
| [DJI Mini 2](mini-2.png) | <bdi dir="ltr">SCL · GND · + · + · GND · SDA</bdi> |
| [DJI Mavic Mini](mavic-mini.png) | <bdi dir="ltr">SCL · GND · + · + · GND · SDA</bdi> |

## CP2112 bağlantı özeti

![CP2112 bağlantı özeti](cp2112-connection.svg)

Özgün OSDSS çizimi USB → CP2112 ve SDA/SCL/GND sinyal bağlantılarını gösterir. Fotoğraf veya fiziksel pin sırası çizimi değil, şematik gösterimdir. Gerçek pinleri adaptör etiketleri ve bataryaya özel şemayla doğrulayın. Mantık/pull-up seviyesi bataryaya uygun olmalıdır; Silicon Labs değerlendirme kartındaki yerleşik pull-up dirençleri her adaptörde varsayılamaz. [CP2112 datasheet](https://www.silabs.com/documents/public/data-sheets/cp2112-datasheet.pdf) · [CP2112-EK](https://www.silabs.com/documents/public/user-guides/CP2112-EK.pdf).

Bağlantı rehberinde ayrıca sekiz batarya çeşidi için üretici kaynak bağlantıları, nominal gerilim ve şarj gerilimi sınırları bulunur. Bunlar teknik özelliklerdir, haricî güç kaynağı ayarı değildir. Bütün haricî besleme değerleri doğrulanmamış (`null`) kalır; Mini 2 kaynakları arasındaki fark açıkça kaydedilir. Bataryanın tam etiketini ve revizyonunu eşleştirin; listelenen şarj sınırını doğrudan uçlara uygulamayın. [battery-specs.json](battery-specs.json).
