# Batarya pin bağlantı görselleri

<div dir="ltr">

[English](https://github.com/aytacengin/OSDSS/blob/main/assets/battery-pinouts/README.md) · **Türkçe** · [简体中文](https://github.com/aytacengin/OSDSS/blob/main/assets/battery-pinouts/README.zh.md) · [हिन्दी](https://github.com/aytacengin/OSDSS/blob/main/assets/battery-pinouts/README.hi.md) · [العربية](https://github.com/aytacengin/OSDSS/blob/main/assets/battery-pinouts/README.ar.md)

</div>

Verilen BatteryKiller referans uygulamalarından alınan beş özgün PNG pinout görseli. Belirtilen modelin görselini açmak veya indirmek için aşağıdaki bağlantıları kullanın.

| Model | PNG | Boyut (bayt) | Özgün kaynak başlığı |
| --- | --- | ---: | --- |
| DJI Mavic 2 Pro / Zoom | [Aç / indir](https://github.com/aytacengin/OSDSS/raw/refs/heads/main/assets/battery-pinouts/mavic-2-pro-zoom.png) | 200233 | `Mavic 2 pro/zoom` |
| DJI Mavic Air | [Aç / indir](https://github.com/aytacengin/OSDSS/raw/refs/heads/main/assets/battery-pinouts/mavic-air.png) | 204379 | `Mavic Air 1` |
| DJI Air 2 | [Aç / indir](https://github.com/aytacengin/OSDSS/raw/refs/heads/main/assets/battery-pinouts/mavic-air-2.png) | 201061 | `Mavic Air 2` |
| DJI Mini 2 | [Aç / indir](https://github.com/aytacengin/OSDSS/raw/refs/heads/main/assets/battery-pinouts/mini-2.png) | 168149 | `Mavic 2 mini` |
| DJI Mavic Mini | [Aç / indir](https://github.com/aytacengin/OSDSS/raw/refs/heads/main/assets/battery-pinouts/mavic-mini.png) | 259639 | `Mavic 1 mini` |

[manifest.json](manifest.json), her görselin boyutunu, SHA-256 değerini, özgün yönetilen kaynak kaydını, kaynak EXE özetlerini ve kaynak arayüzdeki sekme/kontrol ilişkisini kaydeder. PNG akışları verilen iki referans EXE’de de bayt bayt aynıdır; yeniden kodlanmadan çıkarılmıştır.

Okunabilir model adları proje kataloğunu izler; özgün kaynak başlıkları yukarıda korunur. Özellikle “Mavic 2 mini”, DJI Mini 2; “Mavic 1 mini” ise DJI Mavic Mini olarak gösterilir.

Model/profil ilişkileri yalnız kaynak görseli tanımlar. Her batarya revizyonuyla uyumluluk veya başarılı cihaz iletişimi doğrulanmış değildir. Bu klasör referans görselleri, belgelerini ve metadatasını içerir; EXE, DLL veya batarya kontrol akışı içermez.

## CP2112 bağlantı özeti

![CP2112 bağlantı özeti](cp2112-connection.svg)

Özgün OSDSS çizimi USB → CP2112 ve SDA/SCL/GND sinyal bağlantılarını gösterir. Fotoğraf veya fiziksel pin sırası çizimi değil, şematik gösterimdir. Gerçek pinleri adaptör etiketleri ve bataryaya özel şemayla doğrulayın. Mantık/pull-up seviyesi bataryaya uygun olmalıdır; Silicon Labs değerlendirme kartındaki yerleşik pull-up dirençleri her adaptörde varsayılamaz. [CP2112 datasheet](https://www.silabs.com/documents/public/data-sheets/cp2112-datasheet.pdf) · [CP2112-EK](https://www.silabs.com/documents/public/user-guides/CP2112-EK.pdf).

Bağlantı rehberinde ayrıca sekiz batarya çeşidi için üretici kaynak bağlantıları, nominal gerilim ve şarj gerilimi sınırları bulunur. Bunlar teknik özelliklerdir, haricî güç kaynağı ayarı değildir. Bütün haricî besleme değerleri doğrulanmamış (`null`) kalır; Mini 2 kaynakları arasındaki fark açıkça kaydedilir. Bataryanın tam etiketini ve revizyonunu eşleştirin; listelenen şarj sınırını doğrudan uçlara uygulamayın. [battery-specs.json](battery-specs.json).
