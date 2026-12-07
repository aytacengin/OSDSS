# Referans arayüz ve deneysel servisler

<div dir="ltr">

[English](https://github.com/aytacengin/OSDSS/blob/main/examples/reference-ui/README.md) · **Türkçe** · [简体中文](https://github.com/aytacengin/OSDSS/blob/main/examples/reference-ui/README.zh.md) · [हिन्दी](https://github.com/aytacengin/OSDSS/blob/main/examples/reference-ui/README.hi.md) · [العربية](https://github.com/aytacengin/OSDSS/blob/main/examples/reference-ui/README.ar.md)

</div>

Cihaz bağlamadan tüm model klasörlerine göz atabilir ve firmware indirebilirsiniz. Flash düğmesi bağlı drone’un paketlerinin yanında görünür. Parametreler sayfası her drone profili için açılır. Cihazdaki tabloyu okuyun ve değiştirmek istediğiniz desteklenen sayısal ayara çift tıklayın. OSDSS mevcut değeri, cihazın izin verdiği aralığı ve yazma yanıtını kontrol eder, ardından değeri cihazdan geri okur. Eklenen modellerde cihazın bildirdiği kumanda çubuğu tepkisi, hassasiyet ve kamera yatış ayarları düzenlenebilir. İşlem tamamlandığında ilerleme %100’e ulaşır.

Firmware Flasher, bilgisayardaki tam paketi veya model kataloğundan indirilen dosyayı kullanabilir. Yerel paketin içindeki model, sürüm ve ARB bilgisi aktarımdan önce denetlenir. Mini 2 SE ve Mini 3, Mini ailesinin eski güncelleme protokolünü kullanır. Mavic 3 Classic için ayrı profil vardır. Eklenen üç aktarım yolu sanal cihazlarla denendi. Bu sürümde söz konusu üç drone üzerinde gerçek kurulum denenmedi.

Bilgisayardan seçilen paketler ve katalogdakiler Firmware sayfasında listelenir. Bağlı drone’a yüklemeyi başlatmak için ilgili satırdaki Flash düğmesine basın. Pencere ilerlemeyi yüzde olarak gösterir. İşlem tamamlandığında Bitti ile kapatabilirsiniz.

Bağlantı paneli, sürüm bilgileri cihaz yanıtının üçüncü bölümünde geldiğinde de Spark’ın firmware sürümünü ve ARB seviyesini okur. Cihaz Modları sol menüden kaldırıldı. Fabrika modu düğmeleri desteklenen modellerde üst çubukta yer alır.

Cihaz bağlı değilken servis kartları görünür. Bir karta tıklamak ancak desteklenen drone bağlandıktan sonra cihaz işlemi başlatabilir. Kullanılabilir menüleri bağlı cihazın profili belirler.

Modüller arasında geçerken üst çubuk bağlı drone ve bağlantı bilgilerini korur. Cihazı tekrar algılamak için dairesel oka tıklayın. Fabrika moduna giriş ve çıkış düğmeleri yalnızca bağlanan drone bu modu destekliyorsa görünür. Bu sürümde mod değiştirilemez. Vision ve ToF sensörlerinin kalibrasyon işlemleri hazırlanıyor.

OSDSS, `01.00.1000` sürümü yüklü DJI Spark’ın (WM100A) seri numarasını ve firmware sürümünü COM üzerinden okudu. Gimbal, Eksen adımını 13 saniyede, Doğrusal adımını 27 saniyede tamamladığını bildirdi. Standart Gimbal Kalibrasyonu kartına bir kez bastığınızda iki adım sırayla çalışır. İlerleme yüzde olarak görünür. Cihaz işlemin tamamlandığını bildirdiğinde Bitti düğmesiyle pencereyi kapatabilirsiniz.

Bağlı drone için açılan gimbal menüsünün ilk kartı Standart Gimbal Kalibrasyonu veya Gelişmiş Gimbal Kalibrasyonu işlemini başlatır. Altındaki hata kartları modele göre değişir. 40021, Spark, Mavic Pro ve Mavic Air hariç katalogdaki tüm drone modellerinde görünür. 40011 (Spark hariç), standart kalibrasyon kullanan modellerde görünür. 10016 / 10017 kamera kartı şu 15 modelde görünür — Mavic Air 2, Air 2S, Mini 3 Pro, Mini 4 Pro, Mini 5 Pro, Mavic 4 Pro, Air 3, Air 3S, Flip, Neo, Neo 2, Avata 2, Avata 360, Lito 1, Lito X1.

PCB/PDF çalışma alanında drone bağlantı seçicisi, bağlantıları yenile/bağlan düğmeleri ve Servis işlemleri düğmesi gösterilmez. Dosyalar drone bağlamadan incelenebilir. Model filtresi, PCB/PDF sekmeleri, geniş/normal görünüm kontrolleri ve coder alt bağlantısı korunur; servis modülüne dönünce seçili drone bağlantısı korunur.

![PCB / PDF](pcb-preview/preview-tr.png)

Alpha.5 ile ortak OSDSS drone simgesi iki Windows EXE dosyasına, pencere başlıklarına ve görev çubuğuna eklendi. Özgün SVG, PNG ve çok çözünürlüklü ICO dosyaları `assets/branding` içindedir. Uygulamanın 12 arayüz dili ve belgelerin beş dili korunur.


Python/PySide6 arayüzünde **12 arayüz dili, tanıma için 60 drone kod profili ve 11 modül grubu** vardır. Yerel profil bilgilerini okur ve artık mevcut normal servis motorunu açar. Modüllerdeki bütün işlemler henüz uygulanmış değildir.

OSDSS, DJI drone’u COM veya LibUSB üzerinden otomatik tanır. Model ve port sabit üst çubukta görünür. Bağlı kaldığı sürece portu yeniden açmadan varlığını kontrol eder. USB cihaz listesi müşterinin USB Bridge ekranındadır. `--demo` çevrimdışı olarak katalogdaki tüm drone profillerini gösterir; ekran görüntüsü ve öz denetim kipleri donanımı sorgulamaz.


Yerel Windows x64 alpha test paketi mevcuttur. GitHub’da OSDSS servis uygulamasının kararlı EXE sürümü yayımlanmadı. Bu alpha uygulanmış servisleri içerir; 11 modülün tümünü kapsayan uygulama için ek motorlar ve entegrasyon gereklidir.

Alpha.8 derlemesi ana servis uygulamasını tek **`OSDSS-Service-Test.exe`** dosyası olarak üretir. Python/Qt DLL’leri, PCB/PDF dosyaları, uygulama kaynakları, lisans bildirimleri ve derleme bilgileri dosyanın içindedir; bu derleme için ayrı `_internal` klasörü gerekmez. Müşteri ayrı **`customer.exe`** bağlantı sihirbazını kullanmaya devam eder. Windows USB sürücülerinin kurulumu ayrı bir adımdır; yönetici onayı veya yeniden başlatma gerekebilir. Alpha.7 dahil önceki klasörlü derlemelerde yan dosyalar hâlâ gereklidir; yalnız EXE’yi kopyalamak onları tek dosyalı derlemeye dönüştürmez.

![Açık gri ve turkuaz referans arayüz](preview-tr.png)

Kayıt kartındaki bilgisayar adı ve konum, kurmaca örnek verilerdir.

Servis paneli drone modelini, Air 2/Air 2S kamera seri numarasını okuyabilir; tüm drone profilleri için parametre okuma/sayma/listeleme/yedekleme ve desteklenen sayısal parametre yazma işlemlerini yapabilir. İşlemler deneyseldir; cihaz testleri her profilde işlem ve firmware sürümüne göre kaydedilir.



Algılanan drone için servis kontrollerini açıp istediğiniz işlemi açıkça başlatın. Parametre yazmak mevcut değer ve yazma onayı; gimbal hareketi onay gerektirir. Servis motorları modele özgü sınırlarını korur ve işlem bağlantılarını kapatır. Teknik günlükler kaynak dilini korur.

PCB modülünde model seçici, ayrı PCB ve PDF sekmeleri ve sağlanan 51 dosya (32 PCB, 19 PDF) için gömülü görüntüleyici bulunur. Model seçimi yalnız belgeleri süzer; bağlı drone’un servis profilini değiştirmez. Yerel dosya açma ve PDF sayfalama kullanılabilir. Klasör adları kaynak koleksiyonuna ilişkin ipucudur; kart revizyonu uyumluluğu doğrulanmış değildir. [Kütüphane ve dosyalar](../../assets/board-library/README.tr.md)

Uygulamanın PCB modülünde dosya başarıyla açılınca belgeye daha fazla alan bırakmak için dosya listesi gizlenir. Dosyalar düğmesi listeyi gösterir/gizler; model veya PCB/PDF sekmesi değişince liste tekrar görünür. Geniş görünüm, ana üst çubuğu, servis menüsünü ve genel başlığı gizler. Kartın model/tür kontrolleri, Dosyalar ve Normal görünüm düğmeleri ile coder alt bağlantısı görünür kalır; Normal görünüm olağan yerleşime döndürür. PCB tuvali açık gri zemin ve kontrastlı bileşen, pin ve bağlantı vurguları kullanır.

Depoyu klonlayın veya indirin ve kök klasöründe çalıştırın; örnek Python wheel paketine dahil değildir:

```bash
python -m pip install ".[boards,board-ui,transport,battery]"
python examples/reference-ui/main.py --language tr
```

Varsayılan dil `tr` olur. Cihaz servis işlemlerini kapatıp örnek oturumu kullanmak için `--demo` ekleyin. Pencere ve `--language` şu dilleri destekler: `en`, `tr`, `zh`, `hi`, `ar`, `de`, `fr`, `it`, `ru`, `sw`, `th`, `zh_tw`.

Önizlemeyi aynı Qt bileşenleri ve koduyla kaydedin. Yazı tipi, işletim sistemi ve DPI küçük farklar oluşturabilir:

```bash
python examples/reference-ui/main.py --screenshot reference-ui-tr.png --language tr
```

<!-- usb-bridge:start -->
## USB Bridge

Teknisyen, ana OSDSS servis uygulamasındaki USB Bridge bölümünü kullanır. Müşteri tek dosya olan **`customer.exe`** dosyasını indirip açarak sade bağlantı sihirbazını başlatır. Gerekli uygulama bileşenleri dosyanın içindedir ve 12 arayüz dili desteklenir. USB desteği hazırlığı kullanıcı tarafından başlatılır; Windows yönetici onayı veya yeniden başlatma gerekebilir.

Yapılandırılan müşteri indirme adresi [djiservicetool.com/api/download/customer.exe](https://djiservicetool.com/api/download/customer.exe) adresidir. EXE ve karşılık gelen kaynak dosyaları GitHub Releases'te barındırılır. Site kurulumu ve doğrulama için [USB Bridge kılavuzuna](../../docs/usb-bridge.tr.md) bakın.

Müşteri drone'u bağlar, USB desteğini hazırlar, geçici bağlantı kodunu gönderir ve eşleşen teknisyen isteğini onaylar. USB Nexus’un bildirdiği tüm USB cihazları DJI üretici filtresi olmadan listelenir. Tek cihaz olsa bile açıkça seçin; yeniden bağladıktan sonra listeyi yenileyin. Yalnız seçilen cihaz, onaylanan teknisyenle paylaşılır.

OSDSS, paketindeki USB bileşenlerinin kurulumunu açık bir işlem sonrasında yönetir; Windows yönetici onayı veya yeniden başlatma gerekebilir. Eşleştirilmiş USB aktarımını USB Nexus, geçici internet tünelini Cloudflare sağlar. OSDSS'nin iki modu da 12 arayüz dilini, GitHub belgeleri beş dili destekler. Bağlantı başarısı, drone servisinin başarısını veya model/firmware uyumluluğunu kanıtlamaz.

[USB Bridge kurulumu ve kaynaktan derleme](../../docs/usb-bridge.tr.md) · [Test indirmeleri](https://github.com/aytacengin/OSDSS/releases)
Servis modülüne dönün. OSDSS bağlanan drone’u otomatik tanır. USB kimliği değişirse işleme devam etmeden yeni bağlantıyı kontrol edin.

Gelişmiş kalibrasyon `127.0.0.1:40007` adresindeki ayrı kumanda bağlantısını kullanır. Fiziksel servis işlemlerinde ilgili işlem onayı gerekir.
<!-- usb-bridge:end -->

[coder: aytacengin](https://github.com/aytacengin/OSDSS)

Firmware sayfası açıldığında veya Yenile’ye basıldığında bağlı drone’un Google Drive klasörü okunur. Dosyalar önce sayısal ARB seviyesine, sonra sürüme göre sıralanır. Flash, seçilen paketi indirir, SHA-256 değerini ve paketin içindeki model, sürüm ve ARB bilgisini kontrol eder. Desteklenen cihazda yüklemeyi başlatır. İndirme, aktarım ve kurulum ilerlemesi yüzde olarak görünür.

Kategori sütunu ve filtresi, gimbal kalibrasyon paketlerini standart firmware’den ayırır. Kalibrasyon paketlerinin adında `Calibration` bulunması yeterlidir. Katalog model, sürüm ve o sürüme ait sayısal ARB değerini paket başlığından okur. Dosya adına ARB yazmanız gerekmez. ARB okunamazsa tabloda “Okunamadı” görünür ve dosya indirilebilir. [Kalibrasyon firmware kataloğu](../../assets/gimbal-calibration-firmware/README.tr.md).

Aktarım öncesinde çalışma motoru gerçek drone modelini okuyup kontrol eder. Yalnız aktarımın bitmesi başarı sayılmaz: aktarım, kurulum ve sürüm doğrulama kanıtları ayrı tutulur. `--demo` modunda Firmware bu panel yerine yerel işlem bilgilerini gösterir; ağ veya cihaz işlemi yapmaz.

[GPLv3](../../LICENSE) · [Qt/PySide6](https://doc.qt.io/qtforpython-6/licenses.html)

Aynı Windows x64 test paketini Python 3.11 ile depo kökünde derleyin:

```bash
python -m pip install -r tools/windows-build-requirements.txt
python tools/build_windows.py
```

Varsayılan EXE çıktısı: `.test-output/windows-release/dist/OSDSS-Service-Test.exe`. Ana derlemede varsayılan paketleme tek dosyadır. `--prepare-only` yalnız metadata/lisans hazırlığı yapar; EXE üretmez.

Kalıcı yerel işlem günlükleri, otomatik tanılama raporları ve GitHub kaynak revizyon kontrolü Günlükler ve güncellemeler bölümündedir. Kurulu firmware yalnız gerçekten okunursa kaydedilir; merkezi alıcı 2026-12-06 tarihinde kuruldu. [Tanılama ve güncelleme kontrolü](../../docs/diagnostics.tr.md).
Üretim masaüstü istemcisi, sistemi geliştirmek ve servis hatalarını araştırmak için kayıt ve otomatik raporlamayı zorunlu tutar. İlk ekran djiservicetool.com’a gönderilen bilgisayar/konum ve tanılama alanlarını açıklar; kaydı tamamlamak güncel bilgilendirmenin kabulüdür. Bunun yerine uygulamadan çıkabilirsiniz. Servis araçları yerel kabulden sonra açılır; çevrimdışı kullanımda raporlar bağlantıyı bekler. Ülke ve şehir listeleri çevrimdışı çalışır. Türkiye’de yalnız 81 il gösterilir; ilçe ve semtler listelenmez, diğer ülkelerin veri kapsamı korunur.

Ana pencerenin kayıt kartı, kayıtlı bilgisayar adını, ülke/şehri ve yerel kayıt durumunu gösterir. Düzenle düğmesi formu açar; kaydedince kart güncellenir. Kayıt tamamlandı, güncel bilgilendirmenin yerelde kabul edildiği anlamına gelir; sunucuya teslim onayı değildir.

Batarya paneli, seçilen CP2112 adaptörü üzerinden 32 standart SBS alanını okur; dört hücre kaydı yalnız açıkça seçilen çip/referans profiliyle okunur. Gerçek değerler, okunamayan alanlar ve hatalar gösterilir; yerel JSON/CSV raporları ve beş özgün batarya pinout görseli vardır. Türetilmiş oranlar ve hücre farkları ölçümdür, sağlık kararı değildir; genel SBS okumalarında firmware kullanılamaz ve donanım uyumluluğu doğrulanmamıştır. [Batarya rehberi](../../docs/battery-service.tr.md).

Ayrı deneysel yeniden başlatma yalnız `bq40z50` profili, açık onay, işlem anında eşleşen TI bq40z50-R2 kimlik/firmware kontrolü ve mevcut UNSEALED/FULL ACCESS servis erişimiyle kullanılabilir. Kilitli, bilinmeyen veya desteklenmeyen durumda yeniden başlatma isteği gönderilmez. Otomatik tekrar olmadan tek istek gönderilir; taşıma katmanı kabulü yeniden başlatma kanıtı değildir (`unverified` veya `unknown`). Unseal, PF temizleme veya anahtar aktarımı yoktur. Testler simülasyondur; cihaz doğrulaması veya tüm DJI bataryalarına destek değildir. Cihazın bildirdiği kimlik, aynı kimliği bildiren özel firmware’i ayırt edemez.

**BMS çipini yeniden başlat** düğmesi yalnız `bq40z50` için görünür; onay varsayılanı **Hayır**dır ve işlem arka plan işçisinde yürütülür. Yeniden başlatma kimlik kontrolü, gerçek firmware yanıtını genel SBS okumasından ayrı kaydeder.

PCB görünümü artık Bileşen yerleşimi moduyla açılır: kaynak bileşen gövdesi çizgi/yayları, kayıtlı boyut/dönüşüyle desteklenen yuvarlak/dikdörtgen pad’ler ve varsa kapalı 28. katman kart konturu çizilir. Yollar modu sayısal kaynak katman yollarını gösterir. Desteklenmeyen pad şekilleri küçük ekran işaretçisi olarak kalır. Özgün koordinatlar ve kesikli mantıksal net bağlantıları korunur; fotoğraf, parça değeri/BOM veya ön/arka yüz kimliği çıkarılmaz. Görüntüleyici kontrolleri İngilizce/Türkçe kalır.

Panelde dört sekme vardır: Ölçümler, Okuma geçmişi, Batarya bağlantıları ve CP2112 bağlantı rehberi. Geçmiş, mevcut oturumda elle başlatılan son 200 okumayı tutar ve temizlenebilir; adaptör veya okuma profili değişince temizlenir. Bağlantısı kesilen batarya değiştirilmiş olabilir; bu kalıcı bir batarya kimliği/geçmiş veritabanı değildir. Geçerli okuma JSON veya CSV düğmeleriyle kaydedilebilir.

Bağlantı rehberi, sekiz çeşidin üretici gerilim özelliklerini doğrulanmamış haricî güç kaynağı ayarlarından ayrı gösterir.

Sola/sağa döndür, PCB görünümünü 90° çevirip alana sığdırır; Kartı sığdır seçilen açıyı korur. Kaynak koordinatlar ve net ilişkileri değişmez. Bileşen yerleşimi/Yollar geçişi dönüşü korur; yeni PCB başarıyla açılınca açı 0° olur.
