# Proje çalışma kuralları

<div dir="ltr">

[English](https://github.com/aytacengin/OSDSS/blob/main/AGENTS.md) · **Türkçe** · [简体中文](https://github.com/aytacengin/OSDSS/blob/main/AGENTS.zh.md) · [हिन्दी](https://github.com/aytacengin/OSDSS/blob/main/AGENTS.hi.md) · [العربية](https://github.com/aytacengin/OSDSS/blob/main/AGENTS.ar.md)

</div>

Kullanıcının en yüksek önceliği dil tutarlılığıdır. Her işe başlamadan `docs/languages.md` oku ve `python tools/check_languages.py` çalıştır. Eksik/eski çevirileri yayımdan önce iş kapsamında düzelt.


Beş metni inceledikten sonra `python tools/record_translation_review.py PAGE_ID` ile hash kayıtlarını güncelle; bu çeviri yapmaz. Eski içeriği saklamak için hash yenileme. Dil kontrolünü ve uygun testleri commit/yayım öncesinde tekrarla; kalan eksikleri dürüstçe bildir.

API kimliklerini, model kodlarını, çalıştırılabilir komutları ve özgün lisans metinlerini koru. Belgeler beş, katalog etiketleri on iki, PCB kontrolleri iki dilde; daha geniş uygulama dili veya cihaz desteği iddia etme. Kapsam DJI drone modelleridir. Yerel PCB bileşeni ve deneysel normal seri/LibUSB servis çalışma kodu vardır. Seçili parametre işlemleri ve WM162 gimbal merkezleme çağrılabilir; OSDSS içinde hiçbir model/firmware bileşimi cihaz üzerinde doğrulanmış değildir. Tam 10016 onarımı ve tüm servis modüllerinin eksiksiz kapsamı gelecektedir; Windows paketi deneysel bir alpha sürümüdür. Kodun mevcut olmasıyla cihaz uyumluluğunu ayrı tut. Başka katkıcıların işini gereksiz değiştirme.

Deneysel gelişmiş kalibrasyon, Android kaynağından aktarılan motoru ve kumandada mevcut `127.0.0.1:40007` relay servisini kullanır. CLI deneme profilleri WM231, WM232, WM162 ve WA140'tır; donanım desteği iddiası değildir. Fiziksel konum yönergeleri olaylarla iletilir. İptal, cihazın durduğunu onaylamadan izlemeyi bırakır; cihaz tarafı `cancel` planlanmış durumdadır. OSDSS içinde hiçbir model/firmware bileşimi donanımda doğrulanmamıştır. [Gelişmiş kalibrasyon rehberi](docs/advanced-gimbal.tr.md).

Referans arayüz ve katalog etiketleri 12 dildedir: `en`, `tr`, `zh`, `hi`, `ar`, `de`, `fr`, `it`, `ru`, `sw`, `th`, `zh_tw`. GitHub belgeleri/formları beş dildedir; mevcut PCB kontrolleri İngilizce/Türkçedir. CLI yardımı İngilizcedir; teknik günlükler kaynak dilini korur. Varsayılan arayüz modu, açık cihaz seçiminden sonra uygulanmış deneysel servisleri çalıştırabilir; `--demo` cihaz işlemlerini kapatır. Windows x64 test sürümü: [v0.1.0-alpha.1](https://github.com/aytacengin/OSDSS/releases/tag/v0.1.0-alpha.1). Bu alpha uygulanmış servisleri içerir; 11 modülün tümünü kapsayan uygulama için ek motorlar ve entegrasyon gereklidir. [Arayüz rehberi](examples/reference-ui/README.tr.md).
