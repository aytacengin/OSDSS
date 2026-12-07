# Uzaktaki drone bağlantıları için USB Bridge

<div dir="ltr">

[English](https://github.com/aytacengin/OSDSS/blob/main/docs/usb-bridge.md) · **Türkçe** · [简体中文](https://github.com/aytacengin/OSDSS/blob/main/docs/usb-bridge.zh.md) · [हिन्दी](https://github.com/aytacengin/OSDSS/blob/main/docs/usb-bridge.hi.md) · [العربية](https://github.com/aytacengin/OSDSS/blob/main/docs/usb-bridge.ar.md)

</div>

USB Bridge, müşterinin seçtiği USB drone'u teknisyenin OSDSS servis çalışma alanına bağlar. **Müşteri tek dosya `customer.exe` uygulamasını, teknisyen ana OSDSS uygulamasını kullanır.** Müşteri onayı ve seçilen drone'a erişim izni gereklidir.

Paketlenmiş USB Nexus 1.1.3 CLI, yerel JSON API'si üzerinden eşleştirilmiş USB aktarımını sağlar. Arayüz, bağımlılık kurulumu ve geçici internet aktarımını OSDSS yönetir. Kullanıcı ayrı bir USB Nexus masaüstünü kullanmaz. Bu, bağlantı altyapısıdır; yeni kalibrasyon motoru veya donanım uyumluluğu iddiası eklemez.

<!-- customer-preview:start -->
![OSDSS müşteri bağlantı modu — Türkçe](images/usb-bridge/customer-tr.png)

`customer.exe` içinde paketlenen aynı Qt bileşenleriyle oluşturulmuş çevrimdışı müşteri bağlantı sihirbazı önizlemesi.
<!-- customer-preview:end -->

Teknisyen kurulumu sırasında Windows yeniden başlatma isterse USB Bridge, kurulum ve eşleştirme düğmelerini devre dışı bırakır. Teknisyen bilgisayarını yeniden başlatın, OSDSS’yi açın ve **USB desteğini hazırla** ile devam edin.

## Gereksinimler ve ilk hazırlık

Teknisyenin indirme ve bağlantı kopyalama düğmeleri [djiservicetool.com/api/download/customer.exe](https://djiservicetool.com/api/download/customer.exe) adresini kullanır. EXE, GitHub yönlendirmesi olmadan doğrudan djiservicetool.com sunucusundan iner. Bu bağlantıyı müşteriye gönderin; müşteri tek dosyayı indirip açsın. İlk kullanımda **Hazırla ve devam et** seçilir; Windows onayı veya istenen yeniden başlatma tamamlanır.

- Alpha.8 derleme biçiminde teknisyen; uygulama DLL’lerini, dosyalarını, kaynaklarını, lisanslarını ve derleme bilgilerini içeren tek `OSDSS-Service-Test.exe` dosyasını çalıştırır. Müşteri ayrı `customer.exe` bağlantı sihirbazını kullanır. Her bilgisayarda role uygun Windows USB sürücüsü/hizmeti kurulumu yine gereklidir.
- Müşteri `customer.exe` dosyasını indirip doğrudan açar. Teknisyen `OSDSS-Service-Test.exe` dosyasını normal başlatıp USB Bridge bölümüne girer.
- Paketlenmiş USB desteğini açıkça kurmak için **Hazırla** seçeneğini kullanın. Gerekli USB servisi, sürücü ve Microsoft çalışma zamanı bileşenlerini OSDSS yönetir; Windows yönetici onayı veya yeniden başlatma gerekebilir. Yalnız EXE'yi kopyalamak sürücüleri kurmaz.
- Alpha.6, USB Nexus’un bildirdiği tüm USB cihazlarını DJI üretici filtresi olmadan listeler. Tek cihaz olsa bile cihazı açıkça seçin; Yenile listeyi yeniden yükler. Kaybolan seçim başka cihaza geçmez. USB seri adaptörleri temel USB cihazı olarak görünebilir; tek başına bir COM portu paylaşılabilir USB cihazı değildir. USB Nexus envanterinde olmayan Windows cihazları bu listeden paylaşılamaz. Listelenmek DJI servis uyumluluğunu kanıtlamaz. Paylaşım için seçilen teknisyenin onaylanması gerekir.

İki modda da 12 arayüz dili bulunur: `en`, `tr`, `zh`, `hi`, `ar`, `de`, `fr`, `it`, `ru`, `sw`, `th` ve `zh_tw`. GitHub belgeleri beş dildedir. Üçüncü taraf kurulum mesajları özgün dilini koruyabilir.

## Müşteri ekranı beklemede kalırsa

Bağlantı istemeden önce USB desteğini **iki bilgisayarda da** hazırlayın: müşteri tarafında USB Nexus sunucu rolü, teknisyen tarafında istemci rolü ve Windows USB alma sürücüsü gerekir. Müşterinin bağlantı kodu oluşturması, teknisyen tarafının hazır olduğunu doğrulamaz. Bağlantı kodunun gösterildiği adımda müşterideki bekleme mesajı henüz eşleştirme isteği gelmediğini belirtir; internet tünelinin teknisyene bağlandığını kanıtlamaz.

Teknisyen ekranında `setup_required` görünüyorsa yerel hazırlık kontrolü eşleştirme isteğini durdurmuştur. **USB desteğini hazırla** seçeneğini kullanın; Windows onayını ve istenen yeniden başlatmayı tamamladıktan sonra durumu yenileyip yeniden bağlantı isteyin. Girilen kodu yalnız hâlâ geçerliyse kullanın; süresi dolduysa müşteriden yeni kod oluşturmasını isteyin. İstek ulaştığında doğrulama kodlarını karşılaştırıp müşteri onayını alın, ardından paylaşılan USB cihazını açıkça seçip bağlayın.

Alpha.8, eşleştirme başlamadan hazırlık başarısız olduğunda kurulum ve yeniden deneme kontrollerini açar. Başarısız deneme artık aktif oturum olarak kalmaz; girilen kod ve hata mesajı korunur. Bu düzeltme müşteri isteğini kendiliğinden onaylamaz veya cihazı otomatik bağlamaz.

## Farklı internet bağlantıları

Müşteri modu, yerel aktarım uç noktasına doğru dışarı bağlantı kuran geçici bir Cloudflare tüneli açar. Özel bağlantı kodu, tünel adresini ve rastgele erişim anahtarını taşır. Teknisyen bilgisayarındaki OSDSS, USB Nexus TLS bağlantısını WSS üzerinden iletir. Bu dışarı bağlantı yolunu sağlayan bileşen müşteri modudur; yalnız standart USB Nexus kurmak genel NAT/CGNAT geçişi sağlamaz.

Bu tasarım, modemden elle port yönlendirmeyi veya cPanel servisini gerektirmez. Çalışan dış internet erişimi ve Cloudflare tünel hizmetinin kullanılabilirliğine bağlıdır. Kalıcı kısa sayısal müşteri ID'si değildir. Sertifika doğrulaması açık kalır. Bağlantı kodlarını özel tutun; herkese açık issue'lara veya işlem günlüklerine eklemeyin.

## Bağlanma ve bitirme

1. Müşteri modunda drone'u bağlayıp **Hazırla ve ilerle** seçeneğine basın. Gerekli Windows kurulum onayını tamamlayın.
2. Listede tek cihaz olsa bile paylaşacağınız cihazı seçin.
3. Geçici kodu oluşturup teknisyene özel olarak gönderin.
4. Teknisyen, ana OSDSS USB Bridge paneline kodu girip bağlantı ister.
5. İki ekrandaki doğrulama kodunu karşılaştırın. Müşteri eşleşen isteği onaylayıp yalnız seçtiği drone'a o teknisyen için erişim verir.
6. Teknisyen uzak listeyi yenileyip paylaşılan cihazı bağlar. Panel bekleme, bağlanma ve bağlı durumlarını ayrı gösterir.
7. Servis çalışma alanına dönün, COM ve USB/LibUSB listesini yenileyin, ilgili bağlantıyı seçip **Bağlan** deyin. Model ve firmware bilgisi yalnız o bağlantıdan sorgulanır. Yazma veya hareket için mevcut kontroller ve onaylar geçerlidir.

Varsayılan masaüstü arayüzü kullanılabilir tüm COM ve USB/LibUSB bağlantılarını listeler. Listeleme veya yenileme yalnız keşif yapar; model ya da firmware sorgusu göndermez. Tam bağlantıyı seçip **Bağlan** dediğinizde yalnız o cihazın model ve firmware bilgisi sorgulanır, kimliği 59 profillik katalogla eşleştirilir. Seçili bağlantı koparsa veya bulunamazsa başka cihaza geçilmez. Bir bağlantının listelenmesi cihaz desteğini kanıtlamaz; seçilmesi fiziksel kimliğini veya uzak kaynağını doğrulamaz, yazma ya da hareket izni vermez.

Teknisyen bilgisayarında servis çalışma alanının bağlantılarını yenileyin, ilgili COM veya USB/LibUSB bağlantısını seçin ve **Bağlan** deyin. Yalnız seçilen bağlantı sorgulanır. **Doğrulanmış uzak bağlantı** etiketi için kaynağı köprüyle ilişkilendiren kanıt gerekir; elle seçim tek başına yeterli değildir ve doğrulanmamış kaynak **Kaynak doğrulanmadı** olarak gösterilir. Bağlantı koptuğunda hedef başka bir cihaza geçirilmez.

Gelişmiş kalibrasyon, önceden bulunan ayrı `127.0.0.1:40007` kumanda relay'ini gerektirmeye devam eder; COM/LibUSB bağlantısı seçmek veya USB Bridge kullanmak bu relay'i oluşturmaz. Flash veya mod değişimi USB PID'sini, arayüzünü ya da COM bağlantı adresini değiştirebilir. Bu değişikliklerden sonra otomatik devam vaat edilmez: listeyi yenileyin, geri gelen bağlantıyı açıkça seçin ve sonraki işlemden önce kimliğini kontrol edin. Uzak aktarımın kullanılabilir olması her servis modülünün uzaktan çalıştığını veya model/firmware birleşiminin donanımda doğrulandığını göstermez.

Bağlantıyı bitirmeden önce etkin drone işlemlerini durdurun. Müşteri modunda **Bağlantıyı bitir** veya teknisyen panelinde **Oturumu bitir**, tüneli kapatır ve bu oturumun paylaşımlarıyla bağlantılarını kaldırmayı dener. Güvenilen eş kayıtları korunur. Oturum boyunca müşteri modunu açık tutun; teknisyen USB oturumunu bitirmeden OSDSS modülleri arasında geçebilir. Kodlar bir saat sonra sona erer.

Zorla kapatma, yerel USB servisinde durum bırakabilir. Temizleme doğrulanmazsa yeni oturumdan önce bağlantı durumunu inceleyin. Bitiş mesajının kaybolması, drone işleminin başarılı olduğu anlamına gelmez.

## Doğrulama ve mevcut sınırlar

Otomatik kontroller API işleme, yerel TLS eşleştirmesi, seçili eş erişimi, ikili veri aktarımı ve temizlemeyi kapsar. İki gerçek USB Nexus demo süreciyle eşleştirme ve benzetim bağlantı yaşam döngüsü doğrulandı; bunlar gerçek cihaz testleri değildir.

`d3f3c0674adce2de23f32d22dc60b3e906ad310d` kaynağı için kaydedilen doğrulamalar, paketlenmiş ana EXE öz denetimini ve 12 müşteri modu dilinin tamamını içerir. Windows Sandbox'ta üretimde kullanılan Python `CustomerTunnel` ve `TechnicianTunnel` kodu, normal TLS sertifika doğrulamasıyla **genel internet WSS üzerinden toplam 196.896 baytlık beş gidiş-dönüş aktarımını** tamamladı; tüm veriler eşleşti ve iki aktarım süreci de durdu. Bu, önceki ayrı .NET denemesinin ötesinde gerçek üretim Python aktarımı kanıtıdır; yerel USB aktarımı veya drone işlemi değildir.

Kurulum da o paketle denendi. Microsoft Visual C++ Minimum ve Additional bileşenlerinin ilk kurulumu **242 saniye** sürdü; yardımcının eski 180 saniyelik sınırı 600 saniyeye düzeltildi. Aynı Sandbox'ta Visual C++ 14.52 zaten kuruluyken ana EXE'nin sunucu kurulum yardımcısı **4,01 saniyede çıkış kodu 0** verdi. İlk imzalı istemci sürücüsü kurulumu normal yeniden başlatma için 3010 döndürdü; yeniden başlatma işaretçisini elle değiştirmeden yeniden başlatıldıktan sonra istemci yardımcısı **1,90 saniyede çıkış kodu 0** verdi ve `usbnexus`, `VBoxUSBMon`, `usbip2_ude`, `usbip2_filter` Running durumundaydı. USB Nexus masaüstü veya NSIS kurulum arayüzü açılmadı. Sandbox görüntüsü yanıt vermediğinden kurulum, normal Windows oturumundan ana EXE'nin komut girişiyle başlatıldı; arayüzde kurulum düğmesine tıklama yolu denenmedi.

Kayıtlı d3f3c067 sonuçları önceki kurulum ve tünel bileşenlerini anlatır; yeni tek dosyalı müşteri dağıtımını veya güncel kurulum yöneticisini doğrulamaz. Her sürüm kendi paketlenmiş EXE ve kurulum kontrollerini ayrı kaydeder. Önceki sanal USB denemesi toplam 4.450 baytlık beş WinUSB aktarımını geçti, ancak USB Nexus bu içe aktarılan cihazı listelemedi. Yerel USB aktarımı, fiziksel DJI işlemleri ve model/firmware uyumu doğrulanmış değildir. Eşleştirme, kurulum, USB bağlama ve tamamlanmış servis işlemi ayrı sonuçlardır.

## Müşteri indirme yolunu kurma

Aynı derlemenin doğrulanmış `customer.exe` ve `customer-build-manifest.json` dosyalarını GitHub Releases ile `/public_html/api/download/` klasörüne yükleyin. `server/download/.htaccess` dosyasını da bu klasöre koyun. Site gerçek EXE dosyasını HTTPS üzerinden sunar; PHP gerekmez. Geçiş sırasında eski `customer.php` yönlendirmesini kaldırın.

Her sürümde iki kopyayı aynı yayınlama çalışmasında yükleyin. Yeni sunucu EXE dosyasını önce geçici adla yükleyin, yükleme tamamlanınca `customer.exe` olarak yeniden adlandırın; yarım yükleme mevcut indirmeyi değiştirmesin. Otomatik GitHub-cPanel eşitlemesi yoktur: iki yükleme ve doğrulamaları birlikte tamamlanmalıdır.

Site yanıtının Location başlığı olmadan HTTP 200 verdiğini doğrulayın; dosyanın tamamını indirip boyut ve SHA-256 değerini derleme manifestiyle ve GitHub dosyasıyla karşılaştırın. İkisi eşleşmeden yayını tamamlandı saymayın. Sitenin mevcut hotlink/User-Agent kuralları geçerlidir; normal tarayıcı veya OSDSS-Digitech yayın doğrulama istemcisi kullanın.

## Kaynaktan çalıştırma ve derleme

Derleme bilgisayarında Windows x64, Python 3.11 ve 7-Zip gerekir. 7-Zip yalnız derleme sırasında doğrulanmış özgün kurucuyu açmak için kullanılır; müşteride gerekmez. Özel konum için `python tools/prepare_usb_bridge.py --seven-zip ABSOLUTE_PATH_TO_7Z_EXE` kullanın.

Depo kökünde sabitlenmiş bağımlılıkları hazırlayıp ana Windows paketini derleyin:

```powershell
python -m pip install -r tools/windows-build-requirements.txt
python tools/prepare_usb_bridge.py
python tools/build_windows.py
```

Yukarıdaki sabitlenmiş bağımlıkları hazırladıktan sonra müşteri EXE'sini derleyin. `FULL_COMMIT_SHA` yerine tam 40 karakterli kaynak revizyonunu yazın. Müşteri bilgisayarında yalnız üretilen `customer.exe` gerekir:

```powershell
python tools/build_usb_bridge_customer.py --offline --source-commit FULL_COMMIT_SHA --version 0.1.0-alpha.8 --output-dir .test-output/usb-bridge-customer
```

`.test-output/usb-bridge-customer/dist/customer.exe`

Müşteri sihirbazını kendi kaynak girişinden doğrudan çalıştırın:

```powershell
python apps/usb-bridge-customer/main.py --language tr
python apps/usb-bridge-customer/main.py --self-check customer-check.json --language tr
```

Alpha.8, teknisyen ana uygulaması için tek `OSDSS-Service-Test.exe`, müşteri bağlantı sihirbazı için ayrı tek `customer.exe` kullanır. Müşteri EXE'si `customer-package.json` ve uygulama kaynaklarını, lisans bildirimlerini, gerekli özgün kaynak arşivini içeren `customer-compliance.zip` dosyasını gömer. İsteğe bağlı dışa aktarma: `customer.exe --export-compliance customer-compliance.zip`; mevcut dosyanın üzerine yazılmaz. Ayrı kaynak, uygunluk ve derleme manifesti indirmeleri müşteri uygulamasını çalıştırmak için gerekmez. Dosyalar [Releases](https://github.com/aytacengin/OSDSS/releases) bölümündedir.

## Kaynak ve bildirimler

Entegrasyon, `5607c00f30049df88dad6d1fbc92449eb50ff681` kaynak revizyonundaki USB Nexus 1.1.3'ü hedefler. Değiştirilmemiş CLI ve eksiksiz özgün kaynak, GPL-3.0-or-later bildirimlerini korur. USB sürücüleri, usbip-win2, cloudflared ve Microsoft çalışma zamanı kendi üretici lisanslarını korur. AirForge EXE'leri veya değiştirilmiş servisleri gerekmez.

[Üçüncü taraf bildirimleri](../THIRD_PARTY_NOTICES.tr.md) · [Arayüz rehberi](../examples/reference-ui/README.tr.md) · [Bağlantı mimarisi](architecture.tr.md)

[coder: aytacengin](https://github.com/aytacengin/OSDSS)

## DNS ve sanal cihaz sorunlarını giderme

2026-12-07 tarihinde test Sandbox’ının DNS’i, geçici tünel adı için modem adresi `192.168.1.1` yanıtını verdi. Modemin sunduğu ZTE sertifikasını TLS doğru şekilde reddetti. Cloudflare DNS sorgusu ise tünelin internet adreslerini döndürdü. Yalnız Sandbox ağ bağdaştırıcısını `1.1.1.1` / `1.0.0.1` kullanacak şekilde ayarlayıp DNS önbelleğini temizlemek test ağındaki sorunu giderdi; ana bilgisayar ve modem ayarları değişmedi. Bu belirtiyi gidermek için sertifika doğrulamasını kapatmayın veya modem sertifikasına güven eklemeyin. Yeni oluşturulan geçici adresin çözümlenmesi de kısa süre alabilir.

Yayımlanmış alpha.6’nın değiştirilmemiş aktarım kodu ardından açık internet WSS tüneli üzerinden iki yeni tek-Sandbox testini ve bir ana-Windows–Sandbox testini geçti. Her testte sanal USB/IP cihazı imzalı Windows sürücüsüyle bağlandı; beş WinUSB yankı aktarımında test başına toplam 4.450 bayt doğrulandı. Cihaz bağlantısını ayırma ve tünel temizliği tamamlandı. USB kaynağı test düzeneğiydi; Nexus fiziksel cihaz paylaşımı ve Nexus eşleştirmesi test edilmedi. Bu sonuç, farklı internetlerdeki iki fiziksel bilgisayarı veya drone servis işlemlerini doğrulamaz. Bilerek kısa tutulan başlık sorgusu ayrıca bağlantı sıfırlama kaydı oluşturdu; ardından sürücüyle bağlantı ve tüm yankı aktarımları başarılı oldu.

USB Nexus 1.1.3, döngüsel paylaşımı önlemek için `usbip2_ude` üzerinden zaten bağlanmış cihazları yerel paylaşım listesine almaz. Sanal USB/IP cihazının Windows’ta görünmesi, Nexus’un onu yeniden paylaşabileceği anlamına gelmez. Bu testte söz konusu filtre kaldırılmadı. DNS düzeltmesi için yeni EXE gerekmedi.

### Nexus eşleştirme entegrasyon testi — 2026-12-07

Sonraki test, tek Windows Sandbox içinde iki ayrı USB Nexus 1.1.3 kimliği ve Nexus’un `--demo` sanal USB altyapısıyla yapıldı. Teknisyen yayımlanmış alpha.6 ana EXE’sini kullandı; müşteri ise ayrı yerel named pipe seçen API çalıştırıcısına sahip, açıkça test olarak işaretlenmiş başlatıcıda OSDSS’nin değiştirilmemiş müşteri panelini kullandı. OSDSS’nin çevrimdışı önizleme modu kullanılmadı. Gerçek Nexus eşleştirme ve cihaz erişim protokolü açık internet WSS tünelinden geçti. İki ekranda aynı doğrulama kodu göründü; müşteri onayı dört test cihazından yalnız seçilen sanal Cruzer Blade’i paylaştı. Ana OSDSS paneli bağlantı istedi, Nexus `attached` bildirdi ve müşteri ekranında teknisyenin bağlandığı görüldü. Bağımsız API okumaları karşılıklı güveni, ayrı kimlikleri ve yalnız seçilen teknisyene verilen izni doğruladı. Müşteri bağlantıyı kapatınca paylaşım kaldırıldı; teknisyen oturumu bitince bağlantı kaydı da silindi. İki test hizmeti kapatıldı ve normal Sandbox hizmeti geri başlatıldı. Bu test eşleştirme, seçim, erişim izni ve arayüz oturum akışını doğrular; fiziksel USB paylaşımı/bağlantısı, drone komutları, iki fiziksel PC veya yayımlanmış customer.exe paketinin tamamını doğrulamaz. Bu izole test için ana bilgisayarı yeniden başlatmak veya sürücü kurmak gerekmedi.
