# Üçüncü taraf bildirimleri

<div dir="ltr">

[English](https://github.com/aytacengin/OSDSS/blob/main/THIRD_PARTY_NOTICES.md) · **Türkçe** · [简体中文](https://github.com/aytacengin/OSDSS/blob/main/THIRD_PARTY_NOTICES.zh.md) · [हिन्दी](https://github.com/aytacengin/OSDSS/blob/main/THIRD_PARTY_NOTICES.hi.md) · [العربية](https://github.com/aytacengin/OSDSS/blob/main/THIRD_PARTY_NOTICES.ar.md)

</div>

XZZPCB okuyucusu `src/drone_service/board_reader.py`, OpenBoardView biçim okuyucusu referans alınarak geliştirildi; Python uygulaması sınırlı kayıt ayrıştırma ve açık metadata sınırları ekler, FlexBV kodu içermez.

`cc76e697c85efd2285134dfe2df0b7809e4a49d0`

- [XZZPCBFile.cpp](https://github.com/OpenBoardView/OpenBoardView/blob/cc76e697c85efd2285134dfe2df0b7809e4a49d0/src/openboardview/FileFormats/XZZPCBFile.cpp)
- [MIT license](https://github.com/OpenBoardView/OpenBoardView/blob/cc76e697c85efd2285134dfe2df0b7809e4a49d0/LICENSE)
[XZZ format specification](https://github.com/AlexeyInwerp/BoardRipper/blob/293e3a973559d8fcd891bb00747be53289389bcb/docs/formats/XZZ_FORMAT.md)

Copyright (c) 2016 Chloridite and OpenBoardView contributors

The MIT License (MIT)

Permission is hereby granted, free of charge, to any person obtaining a copy
of this software and associated documentation files (the "Software"), to deal
in the Software without restriction, including without limitation the rights
to use, copy, modify, merge, publish, distribute, sublicense, and/or sell
copies of the Software, and to permit persons to whom the Software is
furnished to do so, subject to the following conditions:

The above copyright notice and this permission notice shall be included in all
copies or substantial portions of the Software.

THE SOFTWARE IS PROVIDED "AS IS", WITHOUT WARRANTY OF ANY KIND, EXPRESS OR
IMPLIED, INCLUDING BUT NOT LIMITED TO THE WARRANTIES OF MERCHANTABILITY,
FITNESS FOR A PARTICULAR PURPOSE AND NONINFRINGEMENT. IN NO EVENT SHALL THE
AUTHORS OR COPYRIGHT HOLDERS BE LIABLE FOR ANY CLAIM, DAMAGES OR OTHER
LIABILITY, WHETHER IN AN ACTION OF CONTRACT, TORT OR OTHERWISE, ARISING FROM,
OUT OF OR IN CONNECTION WITH THE SOFTWARE OR THE USE OR OTHER DEALINGS IN THE
SOFTWARE.

Yayımlanmış XZZ tanımı alan düzeni, metin kodlaması ve biçim uyumluluğu anahtarı için incelendi; BoardRipper kodu veya belge metni aktarılmadı. Ofsetler yerel dosyalarla da kontrol edildi. Bu bildirimler yazılım referansları içindir; özel PDF/PCB belgeleri için değildir. Verilen kart koleksiyonu ve metadatası [kart kütüphanesinde](assets/board-library/README.tr.md) açıklanır. FlexBV EXE veya APK dağıtılmaz.

## İsteğe bağlı USB kütüphanesi bağımlılığı

`libusb-package`, isteğe bağlı `transport` bağımlılığıdır. Python kodu Apache 2.0, yerel libusb kütüphanesi/kaynağı LGPLv2.1 lisanslıdır. [Kaynağın lisans bilgisine](https://github.com/pyocd/libusb-package/blob/main/README.md#license) bakın.

## Google Android SDK Platform-Tools dosyaları

Resmî 33.0.3 arşivinden seçilen Windows x86 dosyaları değiştirilmeden korunur. Kaynaktaki [NOTICE.txt](assets/tools/windows-x86/fastboot/NOTICE.txt) ve [source.properties](assets/tools/windows-x86/fastboot/source.properties) dosyaları da bulunur; [manifest.json](assets/tools/windows-x86/fastboot/manifest.json) kaynak arşivi ve dosya özetlerini kaydeder. Bunlar kaynak bildirimleri korunan ayrı üçüncü taraf dosyalarıdır.

## Air referans yardımcı dosyaları

Air yardımcı klasöründe referanstaki `fastboot.exe` / `libusbex.exe`, eski `libusb0.dll` ve resmî Google yardımcı DLL'leri korunur. Orijinal bildirimler ve libusb lisans metni [klasördedir](assets/tools/windows-x86/air-camera-service/README.tr.md); [manifest.json](assets/tools/windows-x86/air-camera-service/manifest.json) dosya bazında kaynak ve doğrulama sınırlarını kaydeder. Verilen `libusbex.exe` dosyasının ayrı kökeni/lisansı belirlenmedi; bu dosyalar projenin lisansıyla yeniden lisanslanmaz. Korunan `COPYING_LGPL.txt`, güncel kaynaktaki LGPLv3 metnidir; 1.2.6.0 sürümünün bildirimiyle eşleşmesi doğrulanmadı.

## Çevrimdışı ülke ve şehir verileri

Veri: [Countries States Cities Database](https://github.com/dr5hn/countries-states-cities-database), v5.2.0-export.1 sürümü. Uyarlanan ülke/şehir veritabanı [ODbL 1.0](src/drone_service/location_data/LICENSE-ODbL-1.0.txt) lisansında kalır. Ülke görüntüleme etiketleri [Unicode CLDR 48.0.0](https://github.com/unicode-org/cldr-json/tree/48.0.0) kaynağından gelir; Copyright © 2015-2024 Unicode, Inc., [Unicode License v3](src/drone_service/location_data/LICENSE-Unicode-3.0.txt). Kaynağın özgün bildirimleri ve README dosyası [location_data](src/drone_service/location_data) içinde korunur; [provenance.json](src/drone_service/location_data/provenance.json) kaynakları, özetleri, uyarlamaları ve kapsamı kaydeder. Veri topluluk tarafından sürdürülür; şehir ve bölge adları kaynak yazımını korur, her yerleşim dahil değildir.

## İsteğe bağlı batarya HID bağımlılığı

İsteğe bağlı `battery` paketi [hidapi 0.15.0 / cython-hidapi](https://pypi.org/project/hidapi/0.15.0/) kullanır. Kurulu `LICENSE.txt`, GPLv3, BSD tarzı veya özgün cython-hidapi lisansı seçeneklerini sunar. Yerel Windows derlemesi kurulu dağıtımdan `LICENSE.txt`, `LICENSE-gpl3.txt`, `LICENSE-bsd.txt` ve `LICENSE-orig.txt` dosyalarını toplar; özgün bildirimler korunur. BatteryKiller EXE’leri ve referans Silicon Labs DLL’leri OSDSS batarya çalışma motoru değildir.

<!-- usb-bridge:start -->
## USB Nexus / cloudflared / Microsoft çalışma zamanı

USB Bridge adaptörü, **GPL-3.0-or-later** lisanslı değiştirilmemiş **USB Nexus 1.1.3** komut satırı servisinin yerel API'sini kullanır; kaynak revizyonu `5607c00f30049df88dad6d1fbc92449eb50ff681`'dir. Derleme, CLI ve Windows USB destek dosyalarını özeti sabitlenmiş özgün paketten çıkarır; kurulum ve kullanımlarını OSDSS yönetir. Ayrı USB Nexus masaüstü ve kurulum arayüzü, OSDSS'nin kullanıcı arayüzü değildir. Dağıtım, karşılık gelen eksiksiz özgün kaynağı ve bildirimleri korur.

Müşteri tarafındaki VirtualBox 7.2.20 USB sürücüleri özgün **GPL-3.0** bildirimlerini; teknisyen tarafındaki **usbip-win2** kurucusu **BSD-2-Clause** lisansını korur. İnternet aktarımı, **Apache-2.0** lisanslı değiştirilmemiş **cloudflared 2026.12.0** ve Python `websockets==17.4` bağımlılığını kullanır. Windows kurulum yükü ayrıca Microsoft'un kendi lisansı altında değiştirilmemiş **Microsoft Visual C++ x64 Redistributable 14.52.37029.0** paketini içerir. Bileşenler `third_party/usb-nexus/dependency-lock.json` ve üretilen destek manifestinde kayıtlıdır. Tam paketi yeniden dağıtırken üretici bildirimlerini koruyun. AirForge kodu veya değiştirilmiş AirForge servisi kullanılmaz.

[USB Nexus kaynağı](https://github.com/inversa-bilisim/usb-nexus/tree/5607c00f30049df88dad6d1fbc92449eb50ff681) · [usbip-win2](https://github.com/vadimgrn/usbip-win2) · [cloudflared](https://github.com/cloudflare/cloudflared/tree/2026.12.0) · [Microsoft çalışma zamanı](https://learn.microsoft.com/en-us/cpp/windows/latest-supported-vc-redist/)
Tek dosyalı `customer.exe`, `application-source.zip`, `LICENSES/` ve USB Nexus'un karşılık gelen kaynak ZIP'ini içeren `customer-compliance.zip` dosyasını gömer. İsteğe bağlı `--export-compliance` komutu arşivi mevcut bir dosyanın üzerine yazmadan dışa aktarır. Sürüm ayrıca karşılık gelen kaynak, uygunluk ve derleme manifesti dosyalarını ayrı sunar; müşteri EXE'sini çalıştırmak için bunlar gerekmez. Yeniden dağıtımda bu bildirimleri ve karşılık gelen kaynakları koruyun.

Müşteriye gösterilecek site adresi GitHub Release dosyasına yönlendirecek şekilde yapılandırılır; EXE ve karşılık gelen kaynak indirmeleri GitHub'da barındırılır. Bu yönlendirme, lisans ve kaynak dağıtımı gerekliliklerinin yerini almaz.
<!-- usb-bridge:end -->
