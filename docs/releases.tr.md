# Kaynak ve masaüstü sürümleri

<div dir="ltr">

[English](https://github.com/aytacengin/OSDSS/blob/main/docs/releases.md) · **Türkçe** · [简体中文](https://github.com/aytacengin/OSDSS/blob/main/docs/releases.zh.md) · [हिन्दी](https://github.com/aytacengin/OSDSS/blob/main/docs/releases.hi.md) · [العربية](https://github.com/aytacengin/OSDSS/blob/main/docs/releases.ar.md)

</div>

Alpha.6, USB Nexus’un bildirdiği tüm USB cihazlarını DJI üretici filtresi olmadan listeler. Tek cihaz olsa bile cihazı açıkça seçin; Yenile listeyi yeniden yükler. Kaybolan seçim başka cihaza geçmez. USB seri adaptörleri temel USB cihazı olarak görünebilir; tek başına bir COM portu paylaşılabilir USB cihazı değildir. USB Nexus envanterinde olmayan Windows cihazları bu listeden paylaşılamaz. Listelenmek DJI servis uyumluluğunu kanıtlamaz. Paylaşım için seçilen teknisyenin onaylanması gerekir.

Alpha.5 ile ortak OSDSS drone simgesi iki Windows EXE dosyasına, pencere başlıklarına ve görev çubuğuna eklendi. Özgün SVG, PNG ve çok çözünürlüklü ICO dosyaları `assets/branding` içindedir. Uygulamanın 12 arayüz dili ve belgelerin beş dili korunur.


Proje Python kütüphanesini, yerel Qt teknisyen uygulamasını ve Windows x64 için tek dosyalı müşteri uygulaması **`customer.exe`** dosyasını içerir. Teknisyen ana OSDSS paketini kullanır; müşteri yalnız `customer.exe` indirip açar. USB desteği hazırlığı Windows yönetici onayı veya yeniden başlatma gerektirebilir. Deneysel dosyalar [GitHub Releases](https://github.com/aytacengin/OSDSS/releases) üzerinden dağıtılır; eşleşen sürümün dosyalarını ve doğrulama notlarını kontrol edin. Bunlar kararlı sürüm veya donanım uyumluluğu kanıtı değildir. [USB Bridge kılavuzuna](usb-bridge.tr.md) bakın.

Yapılandırılan müşteri indirme adresi [djiservicetool.com/api/download/customer.exe](https://djiservicetool.com/api/download/customer.exe) adresidir. EXE ve karşılık gelen kaynak dosyaları GitHub Releases'te barındırılır. Site kurulumu ve doğrulama için [USB Bridge kılavuzuna](usb-bridge.tr.md) bakın.

Her değişiklik ve sürümden önce dil kontrolünü çalıştır, etkilenen beş metni birlikte güncelle.

Geliştirirken CHANGELOG içindeki `Unreleased` bölümünü kullan. Uyumlu ve test edilmiş bir ilerleme oluşunca sürüm hazırla; her commit için gerekmez. Erken `0.x` API değişebilir, açıkça anlat. Temiz kurulum, testler, paketlenen profiller/çeviriler, belge örnekleri ve etiketlenecek tam commit kontrol edilir. Cihaz iddiaları ayrı model/firmware kanıtı ister.

Sürüm notunda numara, somut değişiklikler, çalışan özelliklerin kapsamı, cihaz/firmware uyumu ve kanıt (veya henüz cihaz işlemi yok), çevrimdışı test bağlantısı/platformlar, ayrı cihaz raporları, bilinen eksikler, denenmemiş ortamlar, yükseltmede gereken API/ayar değişimleri ve katkıcılar bulunmalıdır.

Kaynak anlık görüntüsünü test edilmiş firmware paketi sayma. GitHub'ın otomatik ZIP'i depo dosyalarının arşividir, çalıştırılabilir uygulama değildir.
