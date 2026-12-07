# Uzaktaki drone bağlantıları için USB Bridge

<div dir="ltr">

[English](https://github.com/aytacengin/OSDSS/blob/main/docs/usb-bridge.md) · **Türkçe** · [简体中文](https://github.com/aytacengin/OSDSS/blob/main/docs/usb-bridge.zh.md) · [हिन्दी](https://github.com/aytacengin/OSDSS/blob/main/docs/usb-bridge.hi.md) · [العربية](https://github.com/aytacengin/OSDSS/blob/main/docs/usb-bridge.ar.md)

</div>

USB Bridge, müşterinin seçtiği USB drone’u USB Nexus üzerinden teknisyenin bilgisayarına bağlar. Teknisyen ardından OSDSS’nin mevcut cihaz algılama ve servis kontrollerini kullanır. Bu bir bağlantı altyapısıdır; yeni bir kalibrasyon motoru eklemez ve modellerin desteklediği işlemleri değiştirmez.

Entegrasyon, `5607c00f30049df88dad6d1fbc92449eb50ff681` kaynak revizyonundaki **USB Nexus 1.1.3** sürümünü hedefler. OSDSS, yerel servisle resmî JSON API komutu üzerinden iletişim kurar. Bilgisayar eşleştirmesi ve şifreli USB bağlantısını USB Nexus yürütür. AirForge dosyaları veya değiştirilmiş servisleri gerekmez.

<!-- customer-preview:start -->
![Müşteri bağlantı sihirbazı — Türkçe](images/usb-bridge/customer-tr.png)

İlk adımın çevrimdışı önizlemesi; `customer.exe` ile aynı Qt arayüz bileşenlerinden oluşturulmuştur.
<!-- customer-preview:end -->


## İki bilgisayarda gerekenler

- Windows x64, USB Nexus servisi ve uygun USB sürücüleri. Değiştirilmemiş kaynak proje kurulumunu açıkça başlatın: müşteri, sunucu rolüyle cihaz paylaşır; teknisyen, istemci rolüyle uzaktaki cihazları kullanır. Yalnız `customer.exe` dosyasını kopyalamak bu gereksinimleri kurmaz.
- İki bilgisayarda internet erişimi. Müşteri başlatıcısı yerel yönlendirme noktasını geçici bir Cloudflare tüneli üzerinden erişilebilir kılar; bağlantı kodu tünel adresini ve rastgele erişim anahtarını içerir. Teknisyenin yerel yönlendiricisi USB Nexus TLS bağlantısını WSS üzerinden taşır. Modemde elle port açmak veya cPanel servisi kurmak gerekmez. Tünelin kullanılabilirliği Cloudflare’a bağlıdır; bu kalıcı, kısa sayısal bir müşteri kimliği değildir.
- Müşterinin USB ile bağladığı drone. Müşteri listesi DJI USB üretici kimliği `0x2ca3` ile sınırlıdır; bu kimlik bir filtredir, drone modelini kanıtlamaz. Servis işlemlerinden önce OSDSS model kimliğini yine okuyup kontrol eder.

Derleme, çalışma bileşenlerini içeren `customer.exe` ile ayrı `licenses/` ve `corresponding-source/` dizinlerini üretir. Alıcıların özgün bildirimleri ve karşılık gelen kaynağı edinmesi için klasörün tamamını dağıtın. USB destek kurucusu yalnız açık kurulum işlemiyle çalışır; yönetici onayı veya yeniden başlatma gerekebilir.

## Müşteri ve teknisyeni bağlama

1. Müşteri `customer.exe` dosyasını açar, dili seçer ve drone’u USB ile bağlar. Küçük yönlendirme penceresi her seferinde tek adım gösterir. **İleri** ile devam edilir; USB desteği eksikse kurulum adımı paket içindeki kurucuyu açıkça başlatma seçeneği sunar.
2. Tek DJI USB cihazı bulunursa otomatik seçilir. Birden fazla cihaz varsa müşteri devam etmeden önce doğru drone’u seçer. Bu adımda cihaz paylaşılmaz.
3. Sonraki adım özel bir bağlantı kodu oluşturur. Müşteri kodu kopyalayıp bağlanmasını istediği teknisyene gönderir. Kodu herkese açık issue veya günlüklere yapıştırmayın.
4. Teknisyen OSDSS içindeki USB Bridge bölümünü açar, kodu girer ve bağlantı ister. Müşteri penceresi gelen teknisyen isteğini ve doğrulama kodunu gösteren adıma geçer.
5. İki taraf doğrulama kodunu karşılaştırır. Müşteri **Onayla ve drone’u paylaş** düğmesiyle eşleşen isteği kabul eder ve seçilen drone’a o teknisyenin erişimini tek açık işlemle verir. Erişim listesinde o teknisyenin parmak izi bulunur; diğer yerel USB cihazları otomatik paylaşılmaz.
6. Teknisyen uzak listeyi yenileyip paylaşılan drone’a bağlanır. Gerçek bağlantı durumu, bekleniyor veya bağlanıyor durumlarından ayrı gösterilir. Müşteri penceresinde oturum durumu ve **Bağlantıyı sonlandır** düğmesi bulunur.
7. Teknisyen servis çalışma alanına dönüp OSDSS cihaz algılamasını çalıştırır. Mevcut model kontrolleri ile yazma veya hareket onayları geçerliliğini korur. Eşleştirme, USB bağlantısı ve tamamlanmış drone servis işlemi ayrı durumlardır.

Etkin drone servis işlemlerini durdurduktan sonra müşteri penceresindeki **Bağlantıyı sonlandır** veya OSDSS içindeki **Oturumu sonlandır** düğmesini kullanın. Normal temizlik tüneli kapatır ve bu oturumun paylaşımlarını/bağlantılarını kaldırmayı dener. Önceden güvenilen bilgisayarlar korunur. Zorla kapatma USB Nexus servis durumunu bırakabilir; temizlik doğrulanamazsa USB Nexus içindeki paylaşılan cihazları ve bağlantıları kontrol edin. Kullanım boyunca müşteri penceresini ve OSDSS’yi açık tutun. Teknisyen USB oturumunu sonlandırmadan OSDSS modülleri arasında geçiş yapabilir. Bağlantı kodları bir saat sonra sona erer; süre dolduğunda yeni bağlantı için yeni kod üretin.

## Bağlantı neyi doğrular?

Başarılı eşleştirme, bilgisayarlar arasında güven oluşturulduğunu gösterir. Bağlanmış USB cihazı, USB Nexus bağlantısının kurulduğunu gösterir. Bunların hiçbiri kalibrasyon, firmware kurulumu veya başka bir drone işleminin başarılı olduğuna kanıt değildir. Bu sonuçlar ilgili OSDSS servis günlüğünden alınır.

Yazılım kontrolleri entegrasyon sözleşmesini ve hata işlemeyi kapsar. Ayrı bir kontrolde, geçici kimliklerle yerel döngü TLS bağlantısı üzerinden değiştirilmemiş iki USB Nexus demo servisi kullanıldı: eşleşen kod onayı, paylaşım öncesi erişim reddi, seçili bilgisayara erişim, benzetilmiş USB bağlantısı, ayırma ve paylaşımı kaldırma doğrulandı. Bu kontrolde sürücü kurulmadı veya fiziksel USB cihazı kullanılmadı. Model/firmware uyumluluğu için gerçek DJI drone ile iki bilgisayarlı test hâlâ gereklidir. Ağ kesintisi veya drone’un USB modunu değiştirmesi bağlantıyı kesebilir; tamamlanma sonucu gelmemesini başarı olarak yorumlamayın.

Yerel WebSocket yönlendirme testleri de geçti. Test ortamında sertifika zincirine güvenilmediği için herkese açık Cloudflare üzerinden uçtan uca aktarım doğrulanamadı; sertifika doğrulaması kapatılmadı. Gerçek internet taşıması ve fiziksel drone servisi için uçtan uca doğrulama hâlâ gereklidir.

## Kaynaktan çalıştırma ve derleme

Sabitlenmiş Windows derleme ortamıyla depo kökünden doğrulanan bağımlılıkları hazırlayın ve müşteri uygulamasını derleyin. `--offline`, doğrulanmış önbelleğin tamamını gerektirir; dosya indirmez. Çıktı: `.test-output/usb-bridge-client/customer.exe`. Bağımlılık kilidi, derleme betikleri ve kaynaklar GitHub’da bulunur; test dağıtımları [Releases](https://github.com/aytacengin/OSDSS/releases) sayfasındadır.

```powershell
python -m pip install -r tools/windows-build-requirements.txt
python tools/prepare_usb_bridge.py
python tools/build_usb_bridge_client.py --offline
```

```powershell
python apps/usb-bridge-client/main.py --language tr
python apps/usb-bridge-client/main.py --self-check --language tr
```

## Kaynak ve lisanslar

[USB Nexus kaynak kodu](https://github.com/inversa-bilisim/usb-nexus/tree/5607c00f30049df88dad6d1fbc92449eb50ff681), GPL-3.0-or-later lisanslıdır. Bağımlılık kilit kaydı seçilen kaynak paketi ve özetlerini belirtir. Özgün kaynak arşivi ve bildirimleri müşteri dağıtımına eşlik eder. Sürücü bileşenlerinin kendi özgün bildirimleri korunur. [Üçüncü taraf bildirimleri](../THIRD_PARTY_NOTICES.tr.md).

[Arayüz rehberi](../examples/reference-ui/README.tr.md) · [Bağlantı mimarisi](architecture.tr.md)

[coder: aytacengin](https://github.com/aytacengin/OSDSS)
