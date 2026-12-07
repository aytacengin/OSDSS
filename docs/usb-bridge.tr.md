# Uzaktaki drone bağlantıları için USB Bridge

<div dir="ltr">

[English](https://github.com/aytacengin/OSDSS/blob/main/docs/usb-bridge.md) · **Türkçe** · [简体中文](https://github.com/aytacengin/OSDSS/blob/main/docs/usb-bridge.zh.md) · [हिन्दी](https://github.com/aytacengin/OSDSS/blob/main/docs/usb-bridge.hi.md) · [العربية](https://github.com/aytacengin/OSDSS/blob/main/docs/usb-bridge.ar.md)

</div>

USB Bridge, müşterinin seçtiği USB drone'u teknisyenin OSDSS servis çalışma alanına bağlar. **İki rol de aynı OSDSS EXE'sini kullanır.** Müşteri modu küçük bir bağlantı sihirbazıdır; teknisyen modu mevcut servis uygulamasıdır. Ayrı `customer.exe` dağıtılmaz.

Paketlenmiş USB Nexus 1.1.3 CLI, yerel JSON API'si üzerinden eşleştirilmiş USB aktarımını sağlar. Arayüz, bağımlılık kurulumu ve geçici internet aktarımını OSDSS yönetir. Kullanıcı ayrı bir USB Nexus masaüstünü kullanmaz. Bu, bağlantı altyapısıdır; yeni kalibrasyon motoru veya donanım uyumluluğu iddiası eklemez.

<!-- customer-preview:start -->
![OSDSS müşteri bağlantı modu — Türkçe](images/usb-bridge/customer-tr.png)

Ana OSDSS EXE'sinin kullandığı aynı Qt bileşenleriyle oluşturulmuş çevrimdışı müşteri modu önizlemesi.
<!-- customer-preview:end -->

## Gereksinimler ve ilk hazırlık

- İki bilgisayarda da tam Windows x64 OSDSS paketini kullanın. EXE, `_internal`, lisanslar ve yanındaki dosyaları birlikte tutun.
- Müşteri, `OSDSS-Service-Test.exe --customer` komutunu başlatan `OSDSS Customer Mode.cmd` dosyasını açar. Teknisyen `OSDSS-Service-Test.exe` dosyasını normal başlatıp USB Bridge bölümüne girer.
- Paketlenmiş USB desteğini açıkça kurmak için **Hazırla** seçeneğini kullanın. Gerekli USB servisi, sürücü ve Microsoft çalışma zamanı bileşenlerini OSDSS yönetir; Windows yönetici onayı veya yeniden başlatma gerekebilir. Yalnız EXE'yi kopyalamak sürücüleri kurmaz.
- Müşterinin DJI drone'unu USB ile bağlayın. Liste, DJI USB üretici kimliği `0x2ca3` ile süzülür; bu kimlik doğrulanmış modeli değil bir adayı belirtir. OSDSS, servis işlemlerinden önce gerçek model kimliğini yine denetler.

İki modda da 12 arayüz dili bulunur: `en`, `tr`, `zh`, `hi`, `ar`, `de`, `fr`, `it`, `ru`, `sw`, `th` ve `zh_tw`. GitHub belgeleri beş dildedir. Üçüncü taraf kurulum mesajları özgün dilini koruyabilir.

## Farklı internet bağlantıları

Müşteri modu, yerel aktarım uç noktasına doğru dışarı bağlantı kuran geçici bir Cloudflare tüneli açar. Özel bağlantı kodu, tünel adresini ve rastgele erişim anahtarını taşır. Teknisyen bilgisayarındaki OSDSS, USB Nexus TLS bağlantısını WSS üzerinden iletir. Bu dışarı bağlantı yolunu sağlayan bileşen müşteri modudur; yalnız standart USB Nexus kurmak genel NAT/CGNAT geçişi sağlamaz.

Bu tasarım, modemden elle port yönlendirmeyi veya cPanel servisini gerektirmez. Çalışan dış internet erişimi ve Cloudflare tünel hizmetinin kullanılabilirliğine bağlıdır. Kalıcı kısa sayısal müşteri ID'si değildir. Sertifika doğrulaması açık kalır. Bağlantı kodlarını özel tutun; herkese açık issue'lara veya işlem günlüklerine eklemeyin.

## Bağlanma ve bitirme

1. Müşteri modunda drone'u bağlayıp **Hazırla ve ilerle** seçeneğine basın. Gerekli Windows kurulum onayını tamamlayın.
2. Tek DJI USB adayı otomatik seçilir. Birden fazla varsa ilgili drone'u seçin. Sadece algılama hiçbir cihazı paylaşmaz.
3. Geçici kodu oluşturup teknisyene özel olarak gönderin.
4. Teknisyen, ana OSDSS USB Bridge paneline kodu girip bağlantı ister.
5. İki ekrandaki doğrulama kodunu karşılaştırın. Müşteri eşleşen isteği onaylayıp yalnız seçtiği drone'a o teknisyen için erişim verir.
6. Teknisyen uzak listeyi yenileyip paylaşılan cihazı bağlar. Panel bekleme, bağlanma ve bağlı durumlarını ayrı gösterir.
7. Servis çalışma alanına dönüp normal OSDSS cihaz algılamasını çalıştırın. Mevcut model kontrolleri ve yazma/hareket onayları geçerlidir.

Bağlantıyı bitirmeden önce etkin drone işlemlerini durdurun. Müşteri modunda **Bağlantıyı bitir** veya teknisyen panelinde **Oturumu bitir**, tüneli kapatır ve bu oturumun paylaşımlarıyla bağlantılarını kaldırmayı dener. Güvenilen eş kayıtları korunur. Oturum boyunca müşteri modunu açık tutun; teknisyen USB oturumunu bitirmeden OSDSS modülleri arasında geçebilir. Kodlar bir saat sonra sona erer.

Zorla kapatma, yerel USB servisinde durum bırakabilir. Temizleme doğrulanmazsa yeni oturumdan önce bağlantı durumunu inceleyin. Bitiş mesajının kaybolması, drone işleminin başarılı olduğu anlamına gelmez.

## Doğrulama ve mevcut sınırlar

Otomatik kontroller API işleme, yerel TLS eşleştirmesi, seçili eş erişimi, ikili veri aktarımı ve temizlemeyi kapsar. İki gerçek USB Nexus demo süreciyle eşleştirme ve benzetim bağlantı yaşam döngüsü doğrulandı; bunlar gerçek cihaz testleri değildir.

Önceki müşteri modu kodu, temiz Windows Sandbox'ta 12 dil öz denetimini ve beş ekran görüntüsü kontrolünü geçti. Ayrı bir .NET ClientWebSocket denemesi, normal TLS doğrulamasıyla 30 baytlık herkese açık WSS echo testini geçti; bu, paketlenmiş Python uygulamasının tüm uzak USB yolunu kanıtlamaz. Ana bilgisayarın test ortamında sertifika zinciri hatası oluştu; doğrulama kapatılmadı.

Sanal USB aygıtı Windows'ta başarıyla tanındı ve toplam 4.450 baytlık beş WinUSB echo aktarımını geçti. USB Nexus içeri alınmış bu sanal aygıtı listelemediği için bu test OSDSS müşteri cihaz seçimini veya gerçek DJI işlemini doğrulamadı. Önceki özgün servis kurulumu, servis başlangıcında zaman aşımından sonra tekrar deneme gerektirdi. Entegre kurulum ve birleşik EXE'nin ayrıca temiz kurulum doğrulaması gerekir.

Hiçbir OSDSS drone/model/firmware birleşimi donanım üzerinde doğrulanmış değildir. Eşleştirme, USB bağlantısı ve tamamlanmış drone servis işlemi ayrı sonuçlardır.

## Kaynaktan çalıştırma ve derleme

Derleme bilgisayarında Windows x64, Python 3.11 ve 7-Zip gerekir. 7-Zip yalnız derleme sırasında doğrulanmış özgün kurucuyu açmak için kullanılır; müşteride gerekmez. Özel konum için `python tools/prepare_usb_bridge.py --seven-zip ABSOLUTE_PATH_TO_7Z_EXE` kullanın.

Depo kökünde sabitlenmiş bağımlılıkları hazırlayıp ana Windows paketini derleyin:

```powershell
python -m pip install -r tools/windows-build-requirements.txt
python tools/prepare_usb_bridge.py
python tools/build_windows.py
```

Müşteri modunu aynı kaynak giriş noktasından doğrudan açın:

```powershell
python examples/reference-ui/main.py --customer --language tr
python examples/reference-ui/main.py --customer --self-check customer-check.json --language tr
```

Ana paket, müşteri modu için USB destek yükü ve cloudflared ile özgün bildirimleri, kaynak arşivlerini ve derleme manifestini içerir. Tam paketi birlikte dağıtın. Mevcut test paketleri [Releases](https://github.com/aytacengin/OSDSS/releases) bölümündedir.

## Kaynak ve bildirimler

Entegrasyon, `5607c00f30049df88dad6d1fbc92449eb50ff681` kaynak revizyonundaki USB Nexus 1.1.3'ü hedefler. Değiştirilmemiş CLI ve eksiksiz özgün kaynak, GPL-3.0-or-later bildirimlerini korur. USB sürücüleri, usbip-win2, cloudflared ve Microsoft çalışma zamanı kendi üretici lisanslarını korur. AirForge EXE'leri veya değiştirilmiş servisleri gerekmez.

[Üçüncü taraf bildirimleri](../THIRD_PARTY_NOTICES.tr.md) · [Arayüz rehberi](../examples/reference-ui/README.tr.md) · [Bağlantı mimarisi](architecture.tr.md)

[coder: aytacengin](https://github.com/aytacengin/OSDSS)
