# OpenSource Drone Service Software (OSDSS)

<div dir="ltr">

[English](https://github.com/aytacengin/OSDSS/blob/main/README.md) · **Türkçe** · [简体中文](https://github.com/aytacengin/OSDSS/blob/main/README.zh.md) · [हिन्दी](https://github.com/aytacengin/OSDSS/blob/main/README.hi.md) · [العربية](https://github.com/aytacengin/OSDSS/blob/main/README.ar.md)

</div>

Cihaz bağlamadan tüm model klasörlerine göz atabilir ve firmware indirebilirsiniz. Flash düğmesi bağlı drone’un paketlerinin yanında görünür. Parametreler sayfası her drone profili için açılır. Cihazdaki tabloyu okuyun ve değiştirmek istediğiniz desteklenen sayısal ayara çift tıklayın. OSDSS mevcut değeri, cihazın izin verdiği aralığı ve yazma yanıtını kontrol eder, ardından değeri cihazdan geri okur. Eklenen modellerde cihazın bildirdiği kumanda çubuğu tepkisi, hassasiyet ve kamera yatış ayarları düzenlenebilir. İşlem tamamlandığında ilerleme %100’e ulaşır.

Firmware sayfası açıldığında veya Yenile’ye basıldığında bağlı drone’un Google Drive klasörü okunur. Dosyalar önce sayısal ARB seviyesine, sonra sürüme göre sıralanır. Flash, seçilen paketi indirir, SHA-256 değerini ve paketin içindeki model, sürüm ve ARB bilgisini kontrol eder. Desteklenen cihazda yüklemeyi başlatır. İndirme, aktarım ve kurulum ilerlemesi yüzde olarak görünür.

Kategori sütunu ve filtresi, gimbal kalibrasyon paketlerini standart firmware’den ayırır. Kalibrasyon paketlerinin adında `Calibration` bulunması yeterlidir. Katalog model, sürüm ve o sürüme ait sayısal ARB değerini paket başlığından okur. Dosya adına ARB yazmanız gerekmez. ARB okunamazsa tabloda “Okunamadı” görünür ve dosya indirilebilir.

Firmware Flasher, bilgisayardaki tam paketi veya model kataloğundan indirilen dosyayı kullanabilir. Yerel paketin içindeki model, sürüm ve ARB bilgisi aktarımdan önce denetlenir. Mini 2 SE ve Mini 3, Mini ailesinin eski güncelleme protokolünü kullanır. Mavic 3 Classic için ayrı profil vardır. Eklenen üç aktarım yolu sanal cihazlarla denendi. Bu sürümde söz konusu üç drone üzerinde gerçek kurulum denenmedi.

Bilgisayardan seçilen paketler ve katalogdakiler Firmware sayfasında listelenir. Bağlı drone’a yüklemeyi başlatmak için ilgili satırdaki Flash düğmesine basın. Pencere ilerlemeyi yüzde olarak gösterir. İşlem tamamlandığında Bitti ile kapatabilirsiniz.

Cihaz bağlı değilken servis kartları görünür. Bir karta tıklamak ancak desteklenen drone bağlandıktan sonra cihaz işlemi başlatabilir. Kullanılabilir menüleri bağlı cihazın profili belirler.

Modüller arasında geçerken üst çubuk bağlı drone ve bağlantı bilgilerini korur. Cihazı tekrar algılamak için dairesel oka tıklayın. Fabrika moduna giriş ve çıkış düğmeleri yalnızca bağlanan drone bu modu destekliyorsa görünür. Bu sürümde mod değiştirilemez. Vision ve ToF sensörlerinin kalibrasyon işlemleri hazırlanıyor.

Cihaz kartı, görseli bulunan modellerde bağlı drone’un fotoğrafını gösterir. Gelişmiş kalibrasyon menüsü algılanan modele göre açılır. İlerleme ölçülebilen işlemlerde yüzde gösterilir. Kalibrasyon tamamlandığında Bitti düğmesi pencereyi kapatır.

OSDSS, `01.00.1000` sürümü yüklü DJI Spark’ın (WM100A) seri numarasını ve firmware sürümünü COM üzerinden okudu. Gimbal, Eksen adımını 13 saniyede, Doğrusal adımını 27 saniyede tamamladığını bildirdi. Standart Gimbal Kalibrasyonu kartına bir kez bastığınızda iki adım sırayla çalışır. İlerleme yüzde olarak görünür. Cihaz işlemin tamamlandığını bildirdiğinde Bitti düğmesiyle pencereyi kapatabilirsiniz.

Bağlı drone için açılan gimbal menüsünün ilk kartı Standart Gimbal Kalibrasyonu veya Gelişmiş Gimbal Kalibrasyonu işlemini başlatır. Altındaki hata kartları modele göre değişir. 40021, Spark, Mavic Pro ve Mavic Air hariç katalogdaki tüm drone modellerinde görünür. 40011 (Spark hariç), standart kalibrasyon kullanan modellerde görünür. 10016 / 10017 kamera kartı şu 15 modelde görünür — Mavic Air 2, Air 2S, Mini 3 Pro, Mini 4 Pro, Mini 5 Pro, Mavic 4 Pro, Air 3, Air 3S, Flip, Neo, Neo 2, Avata 2, Avata 360, Lito 1, Lito X1.

Alpha.5 ile ortak OSDSS drone simgesi iki Windows EXE dosyasına, pencere başlıklarına ve görev çubuğuna eklendi. Özgün SVG, PNG ve çok çözünürlüklü ICO dosyaları `assets/branding` içindedir. Uygulamanın 12 arayüz dili ve belgelerin beş dili korunur.


<div dir="ltr">

```text
  ___  ____  ____  ____  ____
 / _ \/ ___||  _ \/ ___|/ ___|
| | | \___ \| | | \___ \___ \
| |_| |___) | |_| |___) |___) |
 \___/|____/|____/|____/|____/

 DJI DRONE SERVICE / OPEN SOURCE
```

</div>

**Mevcut odağımız DJI drone’larıdır. Kumandalar ve diğer markalar şu an kapsamda değildir.**

**Bilgi paylaşılsın. Drone'lar onarılabilsin. Araçlar herkes için ücretsiz olsun.**


| Drone kod profilleri | Bağımsız modüller | Katalog etiketi dilleri |
| --- | --- | --- |
| **60** referans kaydı | **11** servis modülü | **12** dil |

[Tüm drone kayıtları](docs/model-matrix.tr.md) · [Bağlantı ve fabrika modu](docs/transport-and-modes.tr.md) · [Gelişmiş gimbal](docs/advanced-gimbal.tr.md) · [Şema okuyucusu](docs/board-documents.tr.md)

[Katkı rehberi](CONTRIBUTING.tr.md) · [Yol haritası](ROADMAP.tr.md) · [GitHub'ı öğren](docs/github-rehberi.tr.md)

Drone bakım ve onarım bilgisini ortak bir yerde geliştirmek için kurulan açık kaynak **Python kütüphanesi ve komut satırı araçları** projesidir. Geliştiriciler, servis teknisyenleri ve araştırmacılar bilgi ve kod paylaşarak katkı verebilir.

Ana teknik referansımız daha önce geliştirdiğimiz **DJI Service Tool** projesidir. Oradaki birikimi cihaz profilleri, ayrı işlev modülleri ve tekrarlanabilir testlerle düzenliyoruz.

PCB modülünde model seçici, ayrı PCB ve PDF sekmeleri ve sağlanan 51 dosya (32 PCB, 19 PDF) için gömülü görüntüleyici bulunur. Model seçimi yalnız belgeleri süzer; bağlı drone’un servis profilini değiştirmez. Yerel dosya açma ve PDF sayfalama kullanılabilir. Klasör adları kaynak koleksiyonuna ilişkin ipucudur; kart revizyonu uyumluluğu doğrulanmış değildir. [Kütüphane ve dosyalar](assets/board-library/README.tr.md)


Kalıcı yerel işlem günlükleri, otomatik tanılama raporları ve GitHub kaynak revizyon kontrolü Günlükler ve güncellemeler bölümündedir. Kurulu firmware yalnız gerçekten okunursa kaydedilir; merkezi alıcı 2026-12-06 tarihinde kuruldu. [Tanılama ve güncelleme kontrolü](docs/diagnostics.tr.md). Üretim masaüstü istemcisi, sistemi geliştirmek ve servis hatalarını araştırmak için kayıt ve otomatik raporlamayı zorunlu tutar. İlk ekran djiservicetool.com’a gönderilen bilgisayar/konum ve tanılama alanlarını açıklar; kaydı tamamlamak güncel bilgilendirmenin kabulüdür. Bunun yerine uygulamadan çıkabilirsiniz. Servis araçları yerel kabulden sonra açılır; çevrimdışı kullanımda raporlar bağlantıyı bekler. Ülke ve şehir listeleri çevrimdışı çalışır. Türkiye’de yalnız 81 il gösterilir; ilçe ve semtler listelenmez, diğer ülkelerin veri kapsamı korunur.

Ana pencerenin kayıt kartı, kayıtlı bilgisayar adını, ülke/şehri ve yerel kayıt durumunu gösterir. Düzenle düğmesi formu açar; kaydedince kart güncellenir. Kayıt tamamlandı, güncel bilgilendirmenin yerelde kabul edildiği anlamına gelir; sunucuya teslim onayı değildir.

<!-- usb-bridge:start -->
## USB Bridge

Teknisyen, ana OSDSS servis uygulamasındaki USB Bridge bölümünü kullanır. Müşteri tek dosya olan **`customer.exe`** dosyasını indirip açarak sade bağlantı sihirbazını başlatır. Gerekli uygulama bileşenleri dosyanın içindedir ve 12 arayüz dili desteklenir. USB desteği hazırlığı kullanıcı tarafından başlatılır; Windows yönetici onayı veya yeniden başlatma gerekebilir.

Yapılandırılan müşteri indirme adresi [djiservicetool.com/api/download/customer.exe](https://djiservicetool.com/api/download/customer.exe) adresidir. EXE ve karşılık gelen kaynak dosyaları GitHub Releases'te barındırılır. Site kurulumu ve doğrulama için [USB Bridge kılavuzuna](docs/usb-bridge.tr.md) bakın.

Müşteri drone'u bağlar, USB desteğini hazırlar, geçici bağlantı kodunu gönderir ve eşleşen teknisyen isteğini onaylar. USB Nexus’un bildirdiği tüm USB cihazları DJI üretici filtresi olmadan listelenir. Tek cihaz olsa bile açıkça seçin; yeniden bağladıktan sonra listeyi yenileyin. Yalnız seçilen cihaz, onaylanan teknisyenle paylaşılır.

OSDSS, paketindeki USB bileşenlerinin kurulumunu açık bir işlem sonrasında yönetir; Windows yönetici onayı veya yeniden başlatma gerekebilir. Eşleştirilmiş USB aktarımını USB Nexus, geçici internet tünelini Cloudflare sağlar. OSDSS'nin iki modu da 12 arayüz dilini, GitHub belgeleri beş dili destekler. Bağlantı başarısı, drone servisinin başarısını veya model/firmware uyumluluğunu kanıtlamaz.

[USB Bridge kurulumu ve kaynaktan derleme](docs/usb-bridge.tr.md) · [Test indirmeleri](https://github.com/aytacengin/OSDSS/releases)
Servis modülüne dönün. OSDSS bağlanan drone’u otomatik tanır. USB kimliği değişirse işleme devam etmeden yeni bağlantıyı kontrol edin.

Gelişmiş kalibrasyon `127.0.0.1:40007` adresindeki ayrı kumanda bağlantısını kullanır. Fiziksel servis işlemlerinde ilgili işlem onayı gerekir.
<!-- usb-bridge:end -->


## Referans arayüz

Python/PySide6 arayüzünde **12 arayüz dili, tanıma için 60 drone kod profili ve 11 modül grubu** vardır. Yerel profil bilgilerini okur ve artık mevcut normal servis motorunu açar. Modüllerdeki bütün işlemler henüz uygulanmış değildir.

OSDSS, DJI drone’u COM veya LibUSB üzerinden otomatik tanır. Model ve port sabit üst çubukta görünür. Bağlı kaldığı sürece portu yeniden açmadan varlığını kontrol eder. USB cihaz listesi müşterinin USB Bridge ekranındadır. `--demo` çevrimdışı olarak katalogdaki tüm drone profillerini gösterir; ekran görüntüsü ve öz denetim kipleri donanımı sorgulamaz.

Servis paneli drone modelini, Air 2/Air 2S kamera seri numarasını okuyabilir; tüm drone profilleri için parametre okuma/sayma/listeleme/yedekleme ve desteklenen sayısal parametre yazma işlemlerini yapabilir. İşlemler deneyseldir; cihaz testleri her profilde işlem ve firmware sürümüne göre kaydedilir.



[![Açık gri ve turkuaz referans arayüz](examples/reference-ui/preview-tr.png)](examples/reference-ui/README.tr.md)

[Arayüz rehberi](examples/reference-ui/README.tr.md). Yerel Windows x64 alpha test paketi mevcuttur. GitHub’da OSDSS servis uygulamasının kararlı EXE sürümü yayımlanmadı. Bu alpha uygulanmış servisleri içerir; 11 modülün tümünü kapsayan uygulama için ek motorlar ve entegrasyon gereklidir.

## Bugün ne çalışıyor?

Cihaz kimliği, kamera ve parametre işlemleri COM veya LibUSB üzerinden çalışır. [Servis komutları ve API](docs/normal-services.tr.md)

`transport` ek bağımlılığı artık mevcut PyUSB sistem altyapısından sonra `libusb-package` ile alternatif yerel kütüphane sağlar. Google Platform-Tools 33.0.3 Windows x86 fastboot paketi, yardımcı DLL'leri ve orijinal bildirimleriyle ayrıca sunulur. Bunlar işletim sistemine USB sürücüsü kurmaz veya 10016 onarımını tamamlamaz; `libusbex.exe` dahil Air referans dosyaları ayrı sunulur; OSDSS çalıştırma adaptörü uygulanmadı. [Air yardımcı dosyaları ve ayrıntılar](assets/tools/windows-x86/air-camera-service/README.tr.md). [Fastboot dosyaları](assets/tools/windows-x86/fastboot/README.tr.md) · [Normal servis rehberi](docs/normal-services.tr.md).

Gelişmiş kalibrasyon kılavuzda listelenen 18 modelde kullanılabilir. `127.0.0.1:40007` adresindeki yerel kumanda bağlantısını açın ve konum yönergelerini izleyin. Spark klasik kalibrasyonu kullanır. [Gelişmiş kalibrasyon rehberi](docs/advanced-gimbal.tr.md)

**Air 2 / Air 2S dosyaları ve kodu:** modele özel referans imajları indirilebilir; kamera kimliği okumaya yönelik kod da mevcuttur. Air 2 (`WM231`) için `factory.img`, Air 2S (`WM232`) için `cali.img` referansı kullanılır. Bunlar tamamlanmış bir 10016 onarımı değildir. [İndirmeler ve API](docs/air-camera-files.tr.md).

Kamera servis indirmeleri artık `assets/camera-service` altındaki dört cihaz klasöründedir: `dji-air-2/`, `dji-air-2s/`, `dji-mini-3-pro/` ve `dji-mini-4-pro/`. Air klasörlerinde ayrı `factory.img` / `cali.img` arşivleri ve aynı 163.840 baytlık `e1e-bootarea.img.pro.enc` boot/recovery referansı bulunur. Mini klasörleri modele özel `mini3p.cali` / `mini4p.cali` JSON şablonlarını içerir; bunlar E1E boot imajı değildir. Bunlar referans dosyalarıdır; otomatik 10016 onarımı veya cihaz uyumluluğu doğrulanmış değildir.

Mini 3 Pro (`WM162`) ve Mini 4 Pro (`WA140`) için ayrıca değiştirilmemiş, bağımsız `.sig` firmware dosyaları `camera-service-firmware-v1` yayınında indirilir. Dosyalar 100 MiB sınırını aştığı için `git clone` veya Download ZIP içinde bulunmaz. E1E imajı veya tamamlanmış 10016 onarımı değildir; dosya kimliği üretici imzasının özgünlüğünü veya cihaz uyumluluğunu kanıtlamaz.

[DJI Mini 3 Pro (WM162)](assets/camera-service/dji-mini-3-pro/README.tr.md) · [DJI Mini 4 Pro (WA140)](assets/camera-service/dji-mini-4-pro/README.tr.md)

Python paketi ayrıca 60 drone kod profili, 11 modül tanımı, yerel kart araçları ve çevrimdışı testler sunar. Modül adları ve durum etiketleri 12 dilde mevcuttur. Katalog ve kart komutları çevrimdışıdır; açıkça seçilen `service` komutları seçilmiş drone'a bağlanabilir.

Uygulanan işlemler belirtilen kapsamda `experimental`, diğerleri `planned` veya `unsupported` durumundadır. OSDSS içinde hiçbiri donanımda doğrulanmış değildir. Katalogda model bulunması **uyumluluk iddiası değildir**; tam 10016 onarımı henüz uygulanmadı.

## Modüller

| Modül | İçindeki işlemler |
| --- | --- |
| Gimbal kalibrasyonu | Modele göre kalibrasyon |
| Gelişmiş gimbal kalibrasyonu | Dört CLI deneme profilinde deneysel Android kaynaklı relay akışı ve ilerleme; izleme iptal edilebilir, cihaz tarafı durdurma planlandı |
| Cihaz modları | Mod sorgulama, fabrika moduna giriş ve normal moda dönüş; destek her modelde ayrı |
| Gimbal hata işlemleri | Hata okuma, onarım sonrası uygun hataların temizlenmesi |
| Parametreler | Cihazdan okuma, desteklenen sayısal değerleri yazma ve geri okuma |
| NFZ ve irtifa | Belgelenmiş ayarların incelenmesi ve desteklenen yapılandırmaların araştırılması |
| FCC | Radyo bölgesi ayarlarının incelenmesi ve desteklenen yapılandırmaların araştırılması |
| Vision ve ToF | Vision kalibrasyonu ve ToF kalibrasyonu için ayrı işlemler |
| Firmware | WM231, WM232, WM162, WA140, WM1615, WM163, WM2605, WM1605, WM260, WM261, WM160, WM161, WA1617, WM265E, WM265T, WM265M, WM630, WM170, WM169, WA233, WA234, WA150, WA141, WA521, WA020, WA520 |
| Anakart şemaları ve PCB | Yerel XZZ PCB içeriği, bileşen/pin/net arama, PDF metni, PCB SVG ve PDF PNG çıktısı; model/kart eşleştirmesi doğrulanmadı |
| Batarya yönetimi | Salt okunur CP2112/SBS ölçümleri, hücre profilleri, JSON/CSV raporları, pinout galerisi ve koşullu BMS yeniden başlatma; deneysel TI bq40z50-R2 kapsamı, genel SBS okumalarında firmware kullanılamıyor, donanım uyumluluğu iddiası yok |

**Şema okuyucusu:** dosya arama, desteklenen XZZ PCB dosyalarından bileşen/pin/net okuma, PDF sayfa metni, PCB için SVG ve PDF için PNG görüntü çıktısı. Belgeler bilgisayarında kalır. Elektriksel şema, kart yerleşimi ve kart fotoğrafı ayrı türlerdir; model ve kart revizyonu ayrıca doğrulanmalıdır. Ayrıntılar: [şema modülü](docs/board-documents.tr.md).

**12 dil:** Türkçe, İngilizce, Rusça, Hintçe, Arapça, Almanca, Basitleştirilmiş Çince, Fransızca, İtalyanca, Svahili, Geleneksel Çince ve Tayca. Şu an modül adları ve durum etiketleri çevrilidir; tüm teknik belgeler ve hata mesajları 12 dile çevrilmiş değildir. [Çeviri kapsamı](docs/languages.tr.md).

Bu tanıtım sayfası İngilizce, Türkçe, Basitleştirilmiş Çince, Hintçe ve Arapça okunabilir. Tüm proje belgeleri ve issue formları da bu beş dilde sunulur. Her güncellemede önce dil kontrolü yapılır.

NFZ/irtifa ve FCC çalışmaları desteklenen, yetkili arayüzler ve geçerli kullanım sınırları kapsamında ele alınır. Şu anki depoda sınırlama atlatma, firmware yaması veya cihaza serbest komut gönderme kodu yoktur.

## Cihazlar ayrı profillerde

Katalogda özgün kaynaklardan gelen 59 cihaz kodu ile Matrice 4T (WA345T) dahil toplam 60 profil vardır. [Tüm kayıtlar ve çözülmemiş kod farkları](docs/model-matrix.tr.md)

Bir cihazın bir işlemi için dört durum kullanılabilir:

- `planned`: İncelenecek/geliştirilecek; destek iddiası yok.
- `experimental`: Uygulama üzerinde çalışılıyor; kapsam ve sınırlamalar açıklanmalı.
- `verified`: Belirtilen firmware sürümü için gözden geçirilmiş test kanıtı var.
- `unsupported`: Bu profil için işlem desteklenmiyor; nedeni belirtilmeli.

Bir modelin işlemini başka modele otomatik uygulamayacağız. Parametre okuma çalışsa bile yazma ayrı doğrulanacak. Vision ve ToF sonuçları da ayrı tutulacak.

## Nasıl denersin?

Python 3.11+ ve Git kurulu bir bilgisayar yeterlidir. İlk katalog denemesi için drone gerekmez.

```bash
git clone https://github.com/aytacengin/OSDSS.git
cd OSDSS
python -m venv .venv
```

Windows PowerShell'de aşağıdaki komutlar ortamı etkinleştirmeden çalışır:

```powershell
.venv\Scripts\python.exe -m pip install -e ".[boards]"
.venv\Scripts\python.exe -m drone_service profiles
.venv\Scripts\python.exe -m drone_service profile mini-3-pro
.venv\Scripts\python.exe -m unittest discover -s tests -v
```

Linux/macOS'ta ortamı `source .venv/bin/activate` ile etkinleştir; ardından aynı `python` kurulum ve test komutlarını kullan.

## Nasıl katkı verilir?

Yazılım geliştirme, teknik dokümantasyon, hata bildirimi, test hazırlama ve çeviri katkılarını bekliyoruz. Önce [katkı rehberini](CONTRIBUTING.tr.md) okuyup ilgili issue üzerinden konuşabiliriz. Küçük ve açıkça tanımlanmış işler ilk katkı için uygundur.

GitHub her değişiklikte cihaz gerektirmeyen testleri çalıştırır. Gerçek cihaz testi, o cihazı olan katkıcının bilgisayarında yapılır; model, firmware, işlem, kod sürümü ve sonuç raporlanır. Ayrıntılar: [test rehberi](docs/testing.tr.md).

Yazılımı ücretsiz sunuyoruz. [GPLv3 lisansı](LICENSE) ticari kullanıma da izin verir; dağıtılan değişiklikler lisansın kaynak paylaşımı koşullarına uymalıdır. Katkılar gönüllüdür. Proje DJI'dan bağımsızdır.

[Modele göre 10016 kamera onarımı referansları](docs/error-10016.tr.md).

Batarya paneli, seçilen CP2112 adaptörü üzerinden 32 standart SBS alanını okur; dört hücre kaydı yalnız açıkça seçilen çip/referans profiliyle okunur. Gerçek değerler, okunamayan alanlar ve hatalar gösterilir; yerel JSON/CSV raporları ve beş özgün batarya pinout görseli vardır. Türetilmiş oranlar ve hücre farkları ölçümdür, sağlık kararı değildir; genel SBS okumalarında firmware kullanılamaz ve donanım uyumluluğu doğrulanmamıştır. [Batarya rehberi](docs/battery-service.tr.md).

Ayrı deneysel yeniden başlatma yalnız `bq40z50` profili, açık onay, işlem anında eşleşen TI bq40z50-R2 kimlik/firmware kontrolü ve mevcut UNSEALED/FULL ACCESS servis erişimiyle kullanılabilir. Kilitli, bilinmeyen veya desteklenmeyen durumda yeniden başlatma isteği gönderilmez. Otomatik tekrar olmadan tek istek gönderilir; taşıma katmanı kabulü yeniden başlatma kanıtı değildir (`unverified` veya `unknown`). Unseal, PF temizleme veya anahtar aktarımı yoktur. Testler simülasyondur; cihaz doğrulaması veya tüm DJI bataryalarına destek değildir. Cihazın bildirdiği kimlik, aynı kimliği bildiren özel firmware’i ayırt edemez.

Dört sekmeli Batarya panelinde durum bayrakları, türetilmiş ölçümler, JSON/CSV dışa aktarımı, oturumdaki son 200 elle okuma, beş model görseli ve özgün CP2112 şeması vardır. Adaptör/profil değişimi geçmişi temizler.

Bağlantı rehberi, sekiz çeşidin üretici gerilim özelliklerini doğrulanmamış haricî güç kaynağı ayarlarından ayrı gösterir.
