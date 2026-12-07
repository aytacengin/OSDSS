# Proje çalışma kuralları

<div dir="ltr">

[English](https://github.com/aytacengin/OSDSS/blob/main/AGENTS.md) · **Türkçe** · [简体中文](https://github.com/aytacengin/OSDSS/blob/main/AGENTS.zh.md) · [हिन्दी](https://github.com/aytacengin/OSDSS/blob/main/AGENTS.hi.md) · [العربية](https://github.com/aytacengin/OSDSS/blob/main/AGENTS.ar.md)

</div>

OSDSS, `01.00.1000` sürümü yüklü DJI Spark’ın (WM100A) seri numarasını ve firmware sürümünü COM üzerinden okudu. Gimbal, Eksen adımını 13 saniyede, Doğrusal adımını 27 saniyede tamamladığını bildirdi. Standart Gimbal Kalibrasyonu kartına bir kez bastığınızda iki adım sırayla çalışır. İlerleme yüzde olarak görünür. Cihaz işlemin tamamlandığını bildirdiğinde Bitti düğmesiyle pencereyi kapatabilirsiniz.

Kullanıcının en yüksek önceliği dil tutarlılığıdır. Her işe başlamadan `docs/languages.md` oku ve `python tools/check_languages.py` çalıştır. Eksik/eski çevirileri yayımdan önce iş kapsamında düzelt.


Beş metni inceledikten sonra `python tools/record_translation_review.py PAGE_ID` ile hash kayıtlarını güncelle; bu çeviri yapmaz. Eski içeriği saklamak için hash yenileme. Dil kontrolünü ve uygun testleri commit/yayım öncesinde tekrarla; kalan eksikleri dürüstçe bildir.

API kimliklerini, model kodlarını, çalıştırılabilir komutları ve özgün lisans metinlerini koru. Belgeler beş, katalog etiketleri on iki, PCB kontrolleri iki dilde; daha geniş uygulama dili veya cihaz desteği iddia etme. Kapsam DJI drone modelleridir. Yerel PCB bileşeni ve deneysel normal seri/LibUSB servis çalışma kodu vardır. Seçili parametre işlemleri çağrılabilir; cihaz testleri her profilde işlem ve firmware sürümüne göre kaydedilir. Tam 10016 onarımı ve tüm servis modüllerinin eksiksiz kapsamı gelecektedir; Windows paketi deneysel bir alpha sürümüdür. Kodun mevcut olmasıyla cihaz uyumluluğunu ayrı tut. Başka katkıcıların işini gereksiz değiştirme.

Gelişmiş kalibrasyon kılavuzda listelenen 18 modelde kullanılabilir. `127.0.0.1:40007` adresindeki yerel kumanda bağlantısını açın ve konum yönergelerini izleyin. Spark klasik kalibrasyonu kullanır. [Gelişmiş kalibrasyon rehberi](docs/advanced-gimbal.tr.md)

Referans arayüz ve katalog etiketleri 12 dildedir: `en`, `tr`, `zh`, `hi`, `ar`, `de`, `fr`, `it`, `ru`, `sw`, `th`, `zh_tw`. GitHub belgeleri/formları beş dildedir; mevcut PCB kontrolleri İngilizce/Türkçedir. CLI yardımı İngilizcedir; teknik günlükler kaynak dilini korur. OSDSS, DJI drone’u COM veya LibUSB üzerinden otomatik tanır. Model ve port sabit üst çubukta görünür. Bağlı kaldığı sürece portu yeniden açmadan varlığını kontrol eder. USB cihaz listesi müşterinin USB Bridge ekranındadır. `--demo` katalogdaki tüm profilleri çevrimdışı gösterir; görüntü/self-check kipleri donanımı sorgulamaz. Yerel Windows x64 alpha test paketi mevcuttur. GitHub’da OSDSS servis uygulamasının kararlı EXE sürümü yayımlanmadı. Bu alpha uygulanmış servisleri içerir; 11 modülün tümünü kapsayan uygulama için ek motorlar ve entegrasyon gereklidir. [Arayüz rehberi](examples/reference-ui/README.tr.md).
