# Kaynak ve masaüstü sürümleri

<div dir="ltr">

[English](https://github.com/aytacengin/OSDSS/blob/main/docs/releases.md) · **Türkçe** · [简体中文](https://github.com/aytacengin/OSDSS/blob/main/docs/releases.zh.md) · [हिन्दी](https://github.com/aytacengin/OSDSS/blob/main/docs/releases.hi.md) · [العربية](https://github.com/aytacengin/OSDSS/blob/main/docs/releases.ar.md)

</div>

Proje Python kütüphanesini, yerel Qt masaüstü uygulamasını ve deneysel Windows x64 paketini içerir. Aynı masaüstü EXE'si teknisyen çalışma alanını ve `--customer` ile USB Bridge müşteri modunu sağlar; `OSDSS Customer Mode.cmd` bu modu açar. Deneysel test paketleri [GitHub Releases](https://github.com/aytacengin/OSDSS/releases) üzerinden dağıtılır; kullanılabilir paketleri ve doğrulama notlarını oradan kontrol edin. Bu paketler kararlı sürüm veya donanım uyumluluğu kanıtı değildir. Kurulum ve mevcut doğrulama sınırları için [USB Bridge kılavuzuna](usb-bridge.tr.md) bakın.

Her değişiklik ve sürümden önce dil kontrolünü çalıştır, etkilenen beş metni birlikte güncelle.

Geliştirirken CHANGELOG içindeki `Unreleased` bölümünü kullan. Uyumlu ve test edilmiş bir ilerleme oluşunca sürüm hazırla; her commit için gerekmez. Erken `0.x` API değişebilir, açıkça anlat. Temiz kurulum, testler, paketlenen profiller/çeviriler, belge örnekleri ve etiketlenecek tam commit kontrol edilir. Cihaz iddiaları ayrı model/firmware kanıtı ister.

Sürüm notunda numara, somut değişiklikler, çalışan özelliklerin kapsamı, cihaz/firmware uyumu ve kanıt (veya henüz cihaz işlemi yok), çevrimdışı test bağlantısı/platformlar, ayrı cihaz raporları, bilinen eksikler, denenmemiş ortamlar, yükseltmede gereken API/ayar değişimleri ve katkıcılar bulunmalıdır.

Kaynak anlık görüntüsünü test edilmiş firmware paketi sayma. GitHub'ın otomatik ZIP'i depo dosyalarının arşividir, çalıştırılabilir uygulama değildir.
