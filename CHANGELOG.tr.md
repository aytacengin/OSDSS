# Değişiklik günlüğü

<div dir="ltr">

[English](https://github.com/aytacengin/OSDSS/blob/main/CHANGELOG.md) · **Türkçe** · [简体中文](https://github.com/aytacengin/OSDSS/blob/main/CHANGELOG.zh.md) · [हिन्दी](https://github.com/aytacengin/OSDSS/blob/main/CHANGELOG.hi.md) · [العربية](https://github.com/aytacengin/OSDSS/blob/main/CHANGELOG.ar.md)

</div>

## Henüz yayımlanmadı

## 0.1.0-alpha.21

Cihaz bağlamadan tüm model klasörlerine göz atabilir ve firmware indirebilirsiniz. Flash düğmesi bağlı drone’un paketlerinin yanında görünür. Parametreler sayfası her drone profili için açılır. Cihazdaki tabloyu okuyun ve değiştirmek istediğiniz desteklenen sayısal ayara çift tıklayın. OSDSS mevcut değeri, cihazın izin verdiği aralığı ve yazma yanıtını kontrol eder, ardından değeri cihazdan geri okur. Eklenen modellerde cihazın bildirdiği kumanda çubuğu tepkisi, hassasiyet ve kamera yatış ayarları düzenlenebilir. İşlem tamamlandığında ilerleme %100’e ulaşır.

Firmware ekranı artık Mavic Mini, Mini 2, Mini 4K (WA1617), Mavic 3 Enterprise/Thermal/Multispectral, Inspire 3, FPV, Avata, Air 3, Air 3S, Mini 5 Pro, Flip, Neo, Neo 2 ve Avata 2 için modelle eşleşen tam paketleri kabul ediyor. Liste 26 cihaz profilini kapsıyor. Eklenen 16 profil için aktarım, cihazın kurulumu onaylaması ve isteği reddetmesi benzetimle sınandı. Bu modellerde fiziksel kurulum henüz denenmedi. Mini 2 SE, Mini 3 ve Mavic 3 Classic kendi ayarlarını kullanıyor. Mavic 4 Pro için etkin bir yükleme yolu bulunmuyor.

## 0.1.0-alpha.20

Firmware sayfası açıldığında veya Yenile’ye basıldığında bağlı drone’un Google Drive klasörü okunur. Dosyalar önce sayısal ARB seviyesine, sonra sürüme göre sıralanır. Flash, seçilen paketi indirir, SHA-256 değerini ve paketin içindeki model, sürüm ve ARB bilgisini kontrol eder. Desteklenen cihazda yüklemeyi başlatır. İndirme, aktarım ve kurulum ilerlemesi yüzde olarak görünür.

Kategori sütunu ve filtresi, gimbal kalibrasyon paketlerini standart firmware’den ayırır. Kalibrasyon paketlerinin adında `Calibration` bulunması yeterlidir. Katalog model, sürüm ve o sürüme ait sayısal ARB değerini paket başlığından okur. Dosya adına ARB yazmanız gerekmez. ARB okunamazsa tabloda “Okunamadı” görünür ve dosya indirilebilir.

## 0.1.0-alpha.19

Firmware Flasher, bilgisayardaki tam paketi veya model kataloğundan indirilen dosyayı kullanabilir. Yerel paketin içindeki model, sürüm ve ARB bilgisi aktarımdan önce denetlenir. Mini 2 SE ve Mini 3, Mini ailesinin eski güncelleme protokolünü kullanır. Mavic 3 Classic için ayrı profil vardır. Eklenen üç aktarım yolu sanal cihazlarla denendi. Bu sürümde söz konusu üç drone üzerinde gerçek kurulum denenmedi.

Bilgisayardan seçilen paketler ve katalogdakiler Firmware sayfasında listelenir. Bağlı drone’a yüklemeyi başlatmak için ilgili satırdaki Flash düğmesine basın. Pencere ilerlemeyi yüzde olarak gösterir. İşlem tamamlandığında Bitti ile kapatabilirsiniz.

## 0.1.0-alpha.18

Bağlantı paneli, sürüm bilgileri cihaz yanıtının üçüncü bölümünde geldiğinde de Spark’ın firmware sürümünü ve ARB seviyesini okur. Cihaz Modları sol menüden kaldırıldı. Fabrika modu düğmeleri desteklenen modellerde üst çubukta yer alır.

## 0.1.0-alpha.17

Standart Gimbal Kalibrasyonu kartına bir kez bastığınızda iki adım sırayla çalışır. İlerleme yüzde olarak görünür. Cihaz işlemin tamamlandığını bildirdiğinde Bitti düğmesiyle pencereyi kapatabilirsiniz.

Cihaz bağlı değilken servis kartları görünür. Bir karta tıklamak ancak desteklenen drone bağlandıktan sonra cihaz işlemi başlatabilir. Kullanılabilir menüleri bağlı cihazın profili belirler. Üç Phantom 3 Professional KiCad çizimi merkez ESC kartını, uçuş kontrolcüsünü ve gimbal üst kartını kapsar. Bir hattı incelemek için bileşene veya lehim pedine tıklayın. OSDSS’nin çizdiği beş konnektör şeması, bataryaya karşıdan ve konnektör üstte olacak şekilde bakıldığında etiketli kontakları soldan sağa gösterir.

## 0.1.0-alpha.15

Fabrika moduna giriş ve çıkış düğmeleri yalnızca bağlanan drone bu modu destekliyorsa görünür. Bu sürümde mod değiştirilemez.

## 0.1.0-alpha.14

Modüller arasında geçerken üst çubuk bağlı drone ve bağlantı bilgilerini korur. Cihazı tekrar algılamak için dairesel oka tıklayın. Bu sürümde fabrika moduna geçiş düğmeleri pasiftir. Vision ve ToF sensörlerinin kalibrasyon işlemleri hazırlanıyor.

Bağlı drone için açılan gimbal menüsünün ilk kartı Standart Gimbal Kalibrasyonu veya Gelişmiş Gimbal Kalibrasyonu işlemini başlatır. Altındaki hata kartları modele göre değişir. 40021, Spark, Mavic Pro ve Mavic Air hariç katalogdaki tüm drone modellerinde görünür. 40011, standart kalibrasyon kullanan modellerde görünür. 10016 / 10017 kamera kartı şu 15 modelde görünür — Mavic Air 2, Air 2S, Mini 3 Pro, Mini 4 Pro, Mini 5 Pro, Mavic 4 Pro, Air 3, Air 3S, Flip, Neo, Neo 2, Avata 2, Avata 360, Lito 1, Lito X1.

## 0.1.0-alpha.13

Üst çubukta drone modeli, bağlantı, firmware ve seri numarası görünür. Menü değiştirirken bağlantı korunur. Cihazı yeniden algılamak için adının yanındaki ⋯ menüsünü açın.

Cihaz profiline göre Gimbal İşlemleri veya Gelişmiş Gimbal İşlemleri açılır. Her iki sayfada da 40021 ve 10016 hata kodlarının açıklamaları yer alır.

34 model görseli en fazla 384 × 192 piksel boyutundadır ve toplam 361 KiB yer kaplar. Kaynak arşivi EXE içinde lisans paketiyle birlikte tek kopya olarak saklanır.

Cihaz kartı, görseli bulunan modellerde bağlı drone’un fotoğrafını gösterir. Gelişmiş kalibrasyon menüsü algılanan modele göre açılır. İlerleme ölçülebilen işlemlerde yüzde gösterilir. Kalibrasyon tamamlandığında Bitti düğmesi pencereyi kapatır.

Bağlantı kartı, cihazın firmware kaydında bildirilen ARB seviyesini de gösterir.

OSDSS, `01.00.1000` sürümü yüklü DJI Spark’ın (WM100A) seri numarasını ve firmware sürümünü COM üzerinden okudu. Gimbal, Eksen adımını 13 saniyede, Doğrusal adımını 27 saniyede tamamladığını bildirdi. Kalibrasyon penceresinde çalışan adım, geçen süre ve yanıt sayısı görünür.

OSDSS, DJI drone’u COM veya LibUSB üzerinden otomatik tanır. Model ve port sabit üst çubukta görünür. Bağlı kaldığı sürece portu yeniden açmadan varlığını kontrol eder. USB cihaz listesi müşterinin USB Bridge ekranındadır.

Müşteri uygulaması açılışta sekiz karakterli kodu alır. Teknisyen kodu girince internet tünelini teknisyenin bilgisayarı açar ve müşteri buraya bağlanır. Seçilen USB cihazını paylaşmadan önce iki ekrandaki eşleştirme kodunu karşılaştırın.

Klasik gimbal kalibrasyonu 60 drone profilinde kullanılabilir. Servis, seçilen Joint veya Linear adımını başlatmadan önce drone kimliğini ve gimbalın bağlantısını kontrol eder. Spark, WM100A kodunu bildirebilir. Kalibrasyonun tamamlandığı, ilgili cihaz ve firmware üzerinde sınanmalıdır. Sıfır noktası merkezleme, gimbal giriş isteğini kabul edince başlar. Ret veya zaman aşımı ekranda gösterilir.

Gelişmiş kalibrasyon kılavuzda listelenen 18 modelde kullanılabilir. `127.0.0.1:40007` adresindeki yerel kumanda bağlantısını açın ve konum yönergelerini izleyin. Spark klasik kalibrasyonu kullanır.

Alpha.8 — Ana Windows derlemesi artık uygulama DLL’lerini, PCB/PDF dosyalarını, kaynakları, lisans bildirimlerini ve derleme bilgilerini içeren tek `OSDSS-Service-Test.exe` üretir. Müşteri ayrı `customer.exe` bağlantı sihirbazını kullanır. Tek dosyalı paketler, Windows USB sürücüsü/hizmeti kurulumunu ortadan kaldırmaz; yönetici onayı veya yeniden başlatma yine gerekebilir.

Alpha.8 — USB Bridge hazırlık hatasının oturum durumu düzeltildi: durdurulan eşleştirme denemesi artık yanlış biçimde aktif kalıp kurulum ve yeniden denemeyi engellemez. Girilen kod ve hata mesajı korunur. İki bilgisayarda da role uygun USB desteği gerektiği ve müşterinin bekleme ekranının tünel bağlantısını kanıtlamadığı açıklandı; müşteri onayı ve cihazı açıkça seçip bağlama adımları korunur.

Alpha.7 — PCB/PDF çalışma alanında drone bağlantı seçicisi, bağlantıları yenile/bağlan düğmeleri ve Servis işlemleri düğmesi gösterilmez. Dosyalar drone bağlamadan incelenebilir. Model filtresi, PCB/PDF sekmeleri, geniş/normal görünüm kontrolleri ve coder alt bağlantısı korunur; servis modülüne dönünce seçili drone bağlantısı korunur.

Alpha.6, USB Nexus’un bildirdiği tüm USB cihazlarını DJI üretici filtresi olmadan listeler. Tek cihaz olsa bile cihazı açıkça seçin; Yenile listeyi yeniden yükler. Kaybolan seçim başka cihaza geçmez. USB seri adaptörleri temel USB cihazı olarak görünebilir; tek başına bir COM portu paylaşılabilir USB cihazı değildir. USB Nexus envanterinde olmayan Windows cihazları bu listeden paylaşılamaz. Listelenmek DJI servis uyumluluğunu kanıtlamaz. Paylaşım için seçilen teknisyenin onaylanması gerekir.

## Yayımlanmamış

<!-- usb-bridge:start -->
- Alpha.5 ile ortak OSDSS drone simgesi iki Windows EXE dosyasına, pencere başlıklarına ve görev çubuğuna eklendi. Özgün SVG, PNG ve çok çözünürlüklü ICO dosyaları `assets/branding` içindedir. Uygulamanın 12 arayüz dili ve belgelerin beş dili korunur.
- Teknisyenin indirme ve bağlantı kopyalama düğmeleri [djiservicetool.com/api/download/customer.exe](https://djiservicetool.com/api/download/customer.exe) adresini kullanır. EXE, GitHub yönlendirmesi olmadan doğrudan djiservicetool.com sunucusundan iner. Bu bağlantıyı müşteriye gönderin; müşteri tek dosyayı indirip açsın. İlk kullanımda **Hazırla ve devam et** seçilir; Windows onayı veya istenen yeniden başlatma tamamlanır.
- Ana masaüstü çalışma alanı elle COM/USB/LibUSB seçimine geçirildi: keşif cihazları sorgulamaz, Bağlan yalnız seçilen bağlantıyı sorgular, bağlantı kopunca başka cihaza geçilmez ve uzak kaynak etiketleri kanıt gerektirir.
- Temiz Windows Sandbox'ta Microsoft Visual C++ Minimum ve Additional bileşenlerinin kurulumu 242 saniyede başarıyla tamamlandığından, erken zaman aşımı hatasını önlemek için yalnız bu kurulumun bekleme sınırı 180 saniyeden 600 saniyeye çıkarıldı; güvenlik kontrolleri değiştirilmedi ve kurulum işlemi sonlandırılmadı.
- Alpha.4 ile müşteri bağlantı sihirbazı tek dosya `customer.exe` olarak sunuldu; teknisyen paneli aynı sürümün EXE dosyasına bağlantı verir. Teknisyenin ana OSDSS servis paketi ve USB Bridge çalışma alanı korunur. Müşteri onayı, 12 arayüz dili ve `coder: aytacengin` alt bilgisi devam eder. USB desteği hazırlığı açıkça başlatılır; Windows onayı veya yeniden başlatma gerekebilir. [USB Bridge kılavuzu](docs/usb-bridge.tr.md)
- Python 3.13'te etkin bağlantılar varken USB Bridge kapanışı düzeltildi: dinleyicinin kapanması beklenmeden önce etkin veri akışları kapatılarak kapanışta zaman aşımı önlendi.
- Yazılım, Sandbox ve sanal cihaz kontrolleri gerçek drone uyumluluğundan ayrı raporlanır. Hiçbir OSDSS model/firmware birleşimi donanım üzerinde doğrulanmış değildir.
<!-- usb-bridge:end -->


- Açıkça seçilen TI bq40z50 profili için deneysel normal BMS yeniden başlatma eklendi. Taze kimlik ve firmware gözlemleri R2 sözleşmesiyle eşleşmeli; servis erişimi zaten açık olmalıdır. Kilitli, bilinmeyen veya desteklenmeyen denetleyicilere reset gönderilmez. Arayüz onay ister; komutun iletilmesiyle doğrulanmış yeniden başlatmayı ayrı gösterir ve belirsiz isteği otomatik tekrarlamaz. Unseal ve PF temizleme uygulanmadı. Donanım uyumluluğu doğrulanmamıştır. [Batarya servisleri](docs/battery-service.tr.md).

- Verilen 13/26 Haziran 2021 Battery Killer sürümlerinin servis işleyicileri incelendi. Unseal, Clear PF ve Reset Chip cihaz yazma kodu içerir; ayrı Reset işlemi CP2112 köprüsünü sıfırlar. İncelenen işleyicilerdeki çip/firmware eşleştirmesi ve cihaz durumu doğrulaması eksikleri belgelendi. Bunlar statik bulgulardır; OSDSS'ye yeni servis veya donanım desteği eklendiği anlamına gelmez. [Referans karşılaştırması](docs/battery-service.tr.md#battery-killer-service-review).

- Batarya paneli, seçilen CP2112 adaptörü üzerinden 32 standart SBS alanını okur; dört hücre kaydı yalnız açıkça seçilen çip/referans profiliyle okunur. Gerçek değerler, okunamayan alanlar ve hatalar gösterilir; yerel JSON/CSV raporları ve beş özgün batarya pinout görseli vardır. Türetilmiş oranlar ve hücre farkları ölçümdür, sağlık kararı değildir; firmware kullanılamaz ve donanım uyumluluğu doğrulanmamıştır. [Batarya rehberi](docs/battery-service.tr.md).

- PCB görünümü artık Bileşen yerleşimi moduyla açılır: kaynak bileşen gövdesi çizgi/yayları, kayıtlı boyut/dönüşüyle desteklenen yuvarlak/dikdörtgen pad’ler ve varsa kapalı 28. katman kart konturu çizilir. Yollar modu sayısal kaynak katman yollarını gösterir. Desteklenmeyen pad şekilleri küçük ekran işaretçisi olarak kalır. Özgün koordinatlar ve kesikli mantıksal net bağlantıları korunur; fotoğraf, parça değeri/BOM veya ön/arka yüz kimliği çıkarılmaz. Görüntüleyici kontrolleri İngilizce/Türkçe kalır.

- PCB görüntülemede açık gri tuval kullanılır. Dosya başarıyla açılınca dosya listesi gizlenir; Dosyalar düğmesi geri getirir, model/tür değişiminde liste yeniden görünür. Geniş görünüm genel gezinme alanlarını gizler; kart kontrolleri, Normal görünüm ve coder alt bağlantısı görünür kalır.

- Özgün DJI 4P IMU PCB/PDF çifti, proje sahibinin doğrulamasıyla DJI Phantom 4 Pro — IMU (P02073.05) olarak tanımlandı. Okunabilir model adları standartlaştırıldı; kaynak yolları, dosya adları ve dosya özetleri değişmedi.

Kart kütüphanesinde model seçimi yapılarak PCB/PDF dosyaları ayrı sekmelerde listelenir. Servis profili olmayanlar dahil manifestteki tüm koleksiyonlar seçilebilir. Seçim, bağlı cihazın servis profilinden bağımsız olarak belgeleri süzer; model/tür değişince eski belge temizlenir ve başka dosya otomatik açılmaz. Metinler ve aralıklar daha kompakt hale getirildi; küçük pencereler için PCB kontrolleri kaydırılabilir.


Kalıcı yerel işlem günlükleri, otomatik tanılama raporları ve GitHub kaynak revizyon kontrolü Günlükler ve güncellemeler bölümündedir. Kurulu firmware yalnız gerçekten okunursa kaydedilir; merkezi alıcı 2026-12-06 tarihinde kuruldu. [Tanılama ve güncelleme kontrolü](docs/diagnostics.tr.md). Üretim masaüstü istemcisi, sistemi geliştirmek ve servis hatalarını araştırmak için kayıt ve otomatik raporlamayı zorunlu tutar. İlk ekran djiservicetool.com’a gönderilen bilgisayar/konum ve tanılama alanlarını açıklar; kaydı tamamlamak güncel bilgilendirmenin kabulüdür. Bunun yerine uygulamadan çıkabilirsiniz. Servis araçları yerel kabulden sonra açılır; çevrimdışı kullanımda raporlar bağlantıyı bekler.

Ana pencerenin kayıt kartı, kayıtlı bilgisayar adını, ülke/şehri ve yerel kayıt durumunu gösterir. Düzenle düğmesi formu açar; kaydedince kart güncellenir. Kayıt tamamlandı, güncel bilgilendirmenin yerelde kabul edildiği anlamına gelir; sunucuya teslim onayı değildir.

Önceki paylaşım onayı veya kaydı atlama, yeni bilgilendirmenin kabulü sayılmaz. Mevcut bilgiler korunur; servis araçları açılmadan güncel bilgilendirme bir kez kabul edilmelidir. İlk kayıtta Çıkış, X veya Escape uygulamayı kabul vermeden kapatır. Sonraki bir düzenlemeyi iptal etmek kayıtlı bilgileri korur.

Kullanım kaydı, 250 ülke/bölge ve 155.262 konum kaydını içeren aranabilir çevrimdışı listeler sunar; ülke adları 12 arayüz dilindedir. Türkiye’de artık yalnız 81 il gösterilir, ilçe ve semtler listelenmez; diğer 249 ülke/bölge değiştirilmedi. 26 ülke/bölgenin şehir kaydı yoktur; bilgisayar adı ve ülke, listesi varsa şehir zorunludur; eski değerler incelemek için korunur.

Python/PySide6 arayüzünde **12 arayüz dili, tanıma için 60 drone kod profili ve 11 modül grubu** vardır. Yerel profil bilgilerini okur ve artık mevcut normal servis motorunu açar. Modüllerdeki bütün işlemler henüz uygulanmış değildir. Servis paneli drone modelini, Air 2/Air 2S kamera seri numarasını okuyabilir; WM231/WM232/WM162/WA140 için parametre okuma/sayma/listeleme/yedekleme ve desteklenen sayısal parametre yazma işlemlerini, WM162 için gimbal merkezlemeyi çalıştırabilir. İşlemler deneyseldir; cihaz testleri her profilde işlem ve firmware sürümüne göre kaydedilir. Kalibrasyon firmware kataloğu başlangıçta boştur; henüz indirilecek veya yüklenecek paket satırı yoktur. Kataloğu yenileme ve dosya indirme kullanıcı işlemiyle yapılır. İndirme tam boyutu ve SHA-256’yı doğrular; firmware yükleme ayrıca açık cihaz seçimi ve model/ARB eşleşmesi onayı gerektirir. ARB otomatik okunmaz. Yerel Windows x64 alpha test paketi mevcuttur. GitHub’da OSDSS servis uygulamasının kararlı EXE sürümü yayımlanmadı. Bu alpha uygulanmış servisleri içerir; 11 modülün tümünü kapsayan uygulama için ek motorlar ve entegrasyon gereklidir. [Arayüz rehberi](examples/reference-ui/README.tr.md).

Varsayılan masaüstü arayüzü kullanılabilir tüm COM ve USB/LibUSB bağlantılarını listeler. Listeleme veya yenileme yalnız keşif yapar; model ya da firmware sorgusu göndermez. Tam bağlantıyı seçip **Bağlan** dediğinizde yalnız o cihazın model ve firmware bilgisi sorgulanır, kimliği 59 profillik katalogla eşleştirilir. Seçili bağlantı koparsa veya bulunamazsa başka cihaza geçilmez. Bir bağlantının listelenmesi cihaz desteğini kanıtlamaz; seçilmesi fiziksel kimliğini veya uzak kaynağını doğrulamaz, yazma ya da hareket izni vermez. `--demo` dört çevrimdışı örnek kullanır; ekran görüntüsü ve öz denetim kipleri donanımı sorgulamaz.

Deneysel klasik Joint/Linear kalibrasyonu WM231, WM232, WM162 ve WA140 için hareket onayıyla çağrılabilir. Sonuç, doğrulanmış kalibrasyon değil tamamlanmış gözlem bildirir; kalibrasyonun başarıyla bittiğini doğrulayan terminal kanıt yoktur.


`fastboot.exe`, `libusbex.exe`, `libusb0.dll` ve iki Android yardımcı DLL'sini içeren ayrı Windows x86 Air referans paketi eklendi. Air 2 ve Air 2S sayfaları doğrudan indirme bağlantıları sunar. Bu ekleme dosya yayınıdır; cihaz akışı veya Mini eşleştirmesi içermez.

`transport` ek bağımlılığı artık mevcut PyUSB sistem altyapısından sonra `libusb-package` ile alternatif yerel kütüphane sağlar. Google Platform-Tools 33.0.3 Windows x86 fastboot paketi, yardımcı DLL'leri ve orijinal bildirimleriyle ayrıca sunulur. Bunlar işletim sistemine USB sürücüsü kurmaz veya 10016 onarımını tamamlamaz; `libusbex.exe` dahil Air referans dosyaları ayrı sunulur; OSDSS çalıştırma adaptörü uygulanmadı. [Air yardımcı dosyaları ve ayrıntılar](assets/tools/windows-x86/air-camera-service/README.tr.md). [Fastboot dosyaları](assets/tools/windows-x86/fastboot/README.tr.md) · [Normal servis rehberi](docs/normal-services.tr.md).

Dil denetimi artık `assets/` altındaki Markdown belgelerinde de beş dil kaydı ister; kayıtsız asset README dosyaları için regresyon testi eklendi.

Mini 3 Pro (`WM162`) ve Mini 4 Pro (`WA140`) için ayrıca değiştirilmemiş, bağımsız `.sig` firmware dosyaları `camera-service-firmware-v1` yayınında indirilir. Dosyalar 100 MiB sınırını aştığı için `git clone` veya Download ZIP içinde bulunmaz. E1E imajı veya tamamlanmış 10016 onarımı değildir; dosya kimliği üretici imzasının özgünlüğünü veya cihaz uyumluluğunu kanıtlamaz.

[DJI Mini 3 Pro (WM162)](assets/camera-service/dji-mini-3-pro/README.tr.md) · [DJI Mini 4 Pro (WA140)](assets/camera-service/dji-mini-4-pro/README.tr.md)

Kamera servis indirmeleri artık `assets/camera-service` altındaki dört cihaz klasöründedir: `dji-air-2/`, `dji-air-2s/`, `dji-mini-3-pro/` ve `dji-mini-4-pro/`. Air klasörlerinde ayrı `factory.img` / `cali.img` arşivleri ve aynı 163.840 baytlık `e1e-bootarea.img.pro.enc` boot/recovery referansı bulunur. Mini klasörleri modele özel `mini3p.cali` / `mini4p.cali` JSON şablonlarını içerir; bunlar E1E boot imajı değildir. Bunlar referans dosyalarıdır; otomatik 10016 onarımı veya cihaz uyumluluğu doğrulanmış değildir. [Dosya rehberi](docs/air-camera-files.tr.md).

Deneysel gelişmiş kalibrasyon, Android kaynağından aktarılan motoru ve kumandada mevcut `127.0.0.1:40007` relay servisini kullanır. CLI deneme profilleri WM231, WM232, WM162 ve WA140'tır; donanım desteği iddiası değildir. Fiziksel konum yönergeleri olaylarla iletilir. İptal, cihazın durduğunu onaylamadan izlemeyi bırakır; cihaz tarafı `cancel` planlanmış durumdadır. OSDSS içinde hiçbir model/firmware bileşimi donanımda doğrulanmamıştır. [Gelişmiş kalibrasyon rehberi](docs/advanced-gimbal.tr.md).

Deneysel seri/COM ve LibUSB bağlantı sınıfları, açık uç/model kontrolü ve normal servis CLI eklendi. Dört belirtilen profilde indeksli parametre okuma/yedekleme ve denetimli sayısal yazma; ayrıca yeni çalışma durumuyla tamamlanmayı doğrulayan, iptal ve çıkış sonucunu bildiren deneysel WM162 sıfır noktası merkezleme eklendi. [Servis rehberi](docs/normal-services.tr.md).

Air 2 için orijinal `factory.img`, Air 2S için orijinal `cali.img` referans arşivleri; ayrı model kayıtları ve SHA-256 manifestleri eklendi. Ayrı `camera_service.air2` / `camera_service.air2s` Python modülleri, salt okunur kamera kimliği sorgusu ve yerel imaj kimliği incelemesi sağlar. [Dosya rehberi](docs/air-camera-files.tr.md) beş dilde sunulur. Bu bileşenler 10016 onarımını uygulamaz.

Eklenenler: çevrimdışı Python katalog/CLI; 11 modül ve 60 drone kod profili; işlem başına durum/firmware/kanıt; testler, GitHub Actions ve katkı şablonları; beş dilde tüm belgeler/formlar ve sayfa dil seçimi; eksik/eski çeviri incelemesini denetleyen öncelikli dil kontrolü; ASCII logo ve DJI kapsamı; yeni başlayan rehberleri; yerel PDF/PCB indeksleme ve arama; 12 katalog dili; kart/batarya tanımları; standart/gelişmiş gimbal ayrımı; cihaz modu beyanları, kaynak kökeni ve kod farkları; ortak taşıma sözleşmeleri ve sentetik yeniden bağlantı modeli.

XZZPCB bileşen/pin/net okuma, arama, SVG; PDF metin/PNG; isteğe bağlı `boards` bağımlılıkları, sentetik testler, yerel arşiv kontrolü ve OpenBoardView MIT atfı eklendi. Yerel PySide6 bileşeni tıklanabilir pin/bileşen, mantıksal net çizgileri ve katman anahtarları sağlar.

Şema 2, kaynak beyanlarını uygulamadan ayırır ve mod ön koşulunu belirtir; dış şema 1 profilleri taşınmalıdır. Temel bağlantı, parametre, gimbal ve normal firmware işlemleri deneyseldir; tam 10016 onarımı, gelişmiş kalibrasyonda cihaz tarafı durdurma ve fabrika modu otomasyonu uygulanmadı. Doğrulanmış model/firmware veya kararlı sürüm yoktur. Yerel arayüz ve test paketi mevcuttur; GitHub’da OSDSS servis uygulamasının kararlı EXE sürümü yayımlanmadı.

Dört sekmeli Batarya panelinde durum bayrakları, türetilmiş ölçümler, JSON/CSV dışa aktarımı, oturumdaki son 200 elle okuma, beş model görseli ve özgün CP2112 şeması vardır. Adaptör/profil değişimi geçmişi temizler.

Bağlantı rehberi, sekiz çeşidin üretici gerilim özelliklerini doğrulanmamış haricî güç kaynağı ayarlarından ayrı gösterir.

Sola/sağa döndür, PCB görünümünü 90° çevirip alana sığdırır; Kartı sığdır seçilen açıyı korur. Kaynak koordinatlar ve net ilişkileri değişmez. Bileşen yerleşimi/Yollar geçişi dönüşü korur; yeni PCB başarıyla açılınca açı 0° olur.
