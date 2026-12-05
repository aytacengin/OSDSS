# Değişiklik günlüğü

<div dir="ltr">

[English](https://github.com/aytacengin/OSDSS/blob/main/CHANGELOG.md) · **Türkçe** · [简体中文](https://github.com/aytacengin/OSDSS/blob/main/CHANGELOG.zh.md) · [हिन्दी](https://github.com/aytacengin/OSDSS/blob/main/CHANGELOG.hi.md) · [العربية](https://github.com/aytacengin/OSDSS/blob/main/CHANGELOG.ar.md)

</div>

## Yayımlanmamış

`fastboot.exe`, `libusbex.exe`, `libusb0.dll` ve iki Android yardımcı DLL'sini içeren ayrı Windows x86 Air referans paketi eklendi. Air 2 ve Air 2S sayfaları doğrudan indirme bağlantıları sunar. Bu ekleme dosya yayınıdır; cihaz akışı veya Mini eşleştirmesi içermez.

`transport` ek bağımlılığı artık mevcut PyUSB sistem altyapısından sonra `libusb-package` ile alternatif yerel kütüphane sağlar. Google Platform-Tools 33.0.3 Windows x86 fastboot paketi, yardımcı DLL'leri ve orijinal bildirimleriyle ayrıca sunulur. Bunlar işletim sistemine USB sürücüsü kurmaz veya 10016 onarımını tamamlamaz; `libusbex.exe` dahil Air referans dosyaları ayrı sunulur; OSDSS çalıştırma adaptörü uygulanmadı. [Air yardımcı dosyaları ve ayrıntılar](assets/tools/windows-x86/air-camera-service/README.tr.md). [Fastboot dosyaları](assets/tools/windows-x86/fastboot/README.tr.md) · [Normal servis rehberi](docs/normal-services.tr.md).

Dil denetimi artık `assets/` altındaki Markdown belgelerinde de beş dil kaydı ister; kayıtsız asset README dosyaları için regresyon testi eklendi.

Mini 3 Pro (`WM162`) ve Mini 4 Pro (`WA140`) için ayrıca değiştirilmemiş, bağımsız `.sig` firmware dosyaları `camera-service-firmware-v1` yayınında indirilir. Dosyalar 100 MiB sınırını aştığı için `git clone` veya Download ZIP içinde bulunmaz. E1E imajı veya tamamlanmış 10016 onarımı değildir; dosya kimliği üretici imzasının özgünlüğünü veya cihaz uyumluluğunu kanıtlamaz.

[DJI Mini 3 Pro (WM162)](assets/camera-service/dji-mini-3-pro/README.tr.md) · [DJI Mini 4 Pro (WA140)](assets/camera-service/dji-mini-4-pro/README.tr.md)

Kamera servis indirmeleri artık `assets/camera-service` altındaki dört cihaz klasöründedir: `dji-air-2/`, `dji-air-2s/`, `dji-mini-3-pro/` ve `dji-mini-4-pro/`. Air klasörlerinde ayrı `factory.img` / `cali.img` arşivleri ve aynı 163.840 baytlık `e1e-bootarea.img.pro.enc` boot/recovery referansı bulunur. Mini klasörleri modele özel `mini3p.cali` / `mini4p.cali` JSON şablonlarını içerir; bunlar E1E boot imajı değildir. Bunlar referans dosyalarıdır; otomatik 10016 onarımı veya cihaz uyumluluğu doğrulanmış değildir. [Dosya rehberi](docs/air-camera-files.tr.md).

Deneysel gelişmiş kalibrasyon, Android kaynağından aktarılan motoru ve kumandada mevcut `127.0.0.1:40007` relay servisini kullanır. CLI deneme profilleri WM231, WM232, WM162 ve WA140'tır; donanım desteği iddiası değildir. Fiziksel konum yönergeleri olaylarla iletilir. İptal, cihazın durduğunu onaylamadan izlemeyi bırakır; cihaz tarafı `cancel` planlanmış durumdadır. OSDSS içinde hiçbir model/firmware bileşimi donanımda doğrulanmamıştır. [Gelişmiş kalibrasyon rehberi](docs/advanced-gimbal.tr.md).

Deneysel seri/COM ve LibUSB bağlantı sınıfları, açık uç/model kontrolü ve normal servis CLI eklendi. Dört belirtilen profilde indeksli parametre okuma/yedekleme ve denetimli sayısal yazma; ayrıca yeni çalışma durumuyla tamamlanmayı doğrulayan, iptal ve çıkış sonucunu bildiren deneysel WM162 sıfır noktası merkezleme eklendi. [Servis rehberi](docs/normal-services.tr.md).

Air 2 için orijinal `factory.img`, Air 2S için orijinal `cali.img` referans arşivleri; ayrı model kayıtları ve SHA-256 manifestleri eklendi. Ayrı `camera_service.air2` / `camera_service.air2s` Python modülleri, salt okunur kamera kimliği sorgusu ve yerel imaj kimliği incelemesi sağlar. [Dosya rehberi](docs/air-camera-files.tr.md) beş dilde sunulur. Bu bileşenler 10016 onarımını uygulamaz.

Eklenenler: çevrimdışı Python katalog/CLI; 11 modül ve 59 drone kod profili; işlem başına durum/firmware/kanıt; testler, GitHub Actions ve katkı şablonları; beş dilde tüm belgeler/formlar ve sayfa dil seçimi; eksik/eski çeviri incelemesini denetleyen öncelikli dil kontrolü; ASCII logo ve DJI kapsamı; yeni başlayan rehberleri; yerel PDF/PCB indeksleme ve arama; 12 katalog dili; kart/batarya tanımları; standart/gelişmiş gimbal ayrımı; cihaz modu beyanları, kaynak kökeni ve kod farkları; ortak taşıma sözleşmeleri ve sentetik yeniden bağlantı modeli.

XZZPCB bileşen/pin/net okuma, arama, SVG; PDF metin/PNG; isteğe bağlı `boards` bağımlılıkları, sentetik testler, yerel arşiv kontrolü ve OpenBoardView MIT atfı eklendi. Yerel PySide6 bileşeni tıklanabilir pin/bileşen, mantıksal net çizgileri ve katman anahtarları sağlar.

Şema 2, kaynak beyanlarını uygulamadan ayırır ve mod ön koşulunu belirtir; dış şema 1 profilleri taşınmalıdır. Temel bağlantı, parametre ve merkezleme uygulamaları deneyseldir; tam 10016 onarımı, gelişmiş kalibrasyonda cihaz tarafı durdurma, fabrika modu otomasyonu veya firmware yazma akışı uygulanmadı; doğrulanmış model/firmware, kararlı sürüm veya dağıtılan EXE yok. Genel uygulama arayüzü ve EXE paketlemesi gelecektedir.
