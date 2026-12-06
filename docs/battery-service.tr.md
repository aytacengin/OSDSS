# Batarya okuma ve pin bağlantı görselleri

<div dir="ltr">

[English](https://github.com/aytacengin/OSDSS/blob/main/docs/battery-service.md) · **Türkçe** · [简体中文](https://github.com/aytacengin/OSDSS/blob/main/docs/battery-service.zh.md) · [हिन्दी](https://github.com/aytacengin/OSDSS/blob/main/docs/battery-service.hi.md) · [العربية](https://github.com/aytacengin/OSDSS/blob/main/docs/battery-service.ar.md)

</div>

Batarya modülü, açıkça seçilen **CP2112 USB–SMBus adaptörü** üzerinden bağlı bataryayı okur. Arayüzü, alan adları ve pinout galerisi uygulamanın 12 dilini kullanır. Standart okumalar salt-okunurdur; ayrı ve açık onay gerektiren bir R2 çip yeniden başlatma işlemi de vardır. Bu servisler deneyseldir; OSDSS içinde hiçbir batarya/model/firmware bileşimi cihaz üzerinde doğrulanmamıştır.

## Okumayı başlatma

Depo kökünde, arayüz bağımlılıklarıyla birlikte isteğe bağlı batarya bağımlılığını kurun:

```bash
python -m pip install ".[boards,board-ui,transport,battery]"
python examples/reference-ui/main.py --language tr
```

Batarya bölümünde Adaptörleri bul seçeneğini kullanın, gerçekten bağlı adaptörü ve okuma profilini seçin. Bataryayı oku tek bir anlık okuma başlatır; Okumayı iptal et okumayı durdurur. Pinout görseli seçmek okuma profilini seçmez veya bağlı bataryayı tanımlamaz.

| Okuma profili | Okuduğu veriler |
| --- | --- |
| `sbs` (varsayılan) | 32 standart SBS alanı; hücre gerilimi kayıtları okunmaz. |
| `bq40z50` | Standart alanlar ve çipe özgü dört hücre kaydı; yalnız çipi bağımsız olarak tanımladıysanız seçin. |
| `battery-killer-reference` | Standart alanlar ve verilen referansın ReadInfo akışında görülen dört hücre kaydı eşleşmesi; deneysel. |

Okuma; sıcaklık, paket gerilimi, işaretli akım, şarj/kapasite, döngü sayısı, bildirilen üretici/cihaz bilgileri ve durum bayraklarını içerir. Bilinmeyen ölçek veya birimler bilinmiyor olarak kalır; ham değerler korunur. Okunamayan, sıfır ve pozitif hücre değerleri ayrılır. Dört kayıt alanı, fiziksel hücre sayısını kanıtlamaz.

Türetilmiş sonuçlar bildirilen tam dolum/tasarım kapasitesi oranı, gerilim × işaretli akım ve en az iki pozitif hücre değerinin en büyük–en küçük farkıdır. Bunlar ölçüm hesaplarıdır, batarya sağlığı kararı değildir. Standart okumada firmware sürüm alanı yoktur; referansın ayrı ReadFW işleyicisi boştur. Ayrı yeniden başlatma ön denetimi BMS firmware kimliğini okur.

## Sonuçlar ve raporlar

Okuma sonuçları `success`, `partial`, `failed` veya `cancelled` olur; `success` batarya sağlığını değil okumanın tamamlanmasını belirtir. Her alan gerçek değer/birim/ham verisini veya hatasını korur. Taşıma çağrılarının süre sınırı vardır; yerel çağrı temizlenmeyi bekliyorsa dönene kadar aynı adaptör yeniden açılamaz.

Python API’si `battery_service.read_battery(adapter, gauge_profile="sbs", timeout=2.0)`; seçilebilecek adaptörler `battery_transport.discover_adapters()` ile alınır. Yerel `export_battery_report(result, path)` ve `export_battery_csv(result, path)` gözlem zamanını ve veriyi korur; mevcut dosyanın üzerine yazmaz. CSV metni elektronik tablo formüllerine karşı kaçışlanır. Yerel raporlar seri numarası içerebilir; işlem günlüklerine ölçüm raporu yerine okuma sonucu ve hatalar kaydedilir.

[Beş özgün bağlantı görseli](../assets/battery-pinouts/README.tr.md), DJI Mavic 2 Pro / Zoom, Mavic Air, Air 2, Mini 2 ve Mavic Mini içindir. Kaynak arayüzdeki sekme/kontrol ilişkileri, görsel hashleri ve iki kaynak EXE’nin hashleri manifestte kayıtlıdır. Özgün PNG baytları korunur; görsel ilişkisi her batarya revizyonuyla uyumluluk kanıtı değildir. Modeli ve konektör yönünü gerçek bataryayla karşılaştırın.

Modül Unseal, Clear PF veya koruma değişikliği uygulamaz. Aşağıda anlatılan, kullanıcı tarafından açıkça onaylanan R2 yeniden başlatması tek çip yeniden başlatma işlemidir. Kaynak binary’ler çalıştırılmadan statik olarak incelendi. Otomatik testler simüle adaptör verileri ve gerçek yerel görseller kullanır; cihaz doğrulaması yerine geçmez.

## CP2112 bağlantı özeti

![CP2112 bağlantı özeti](../assets/battery-pinouts/cp2112-connection.svg)

Özgün OSDSS çizimi USB → CP2112 ve SDA/SCL/GND sinyal bağlantılarını gösterir. Fotoğraf veya fiziksel pin sırası çizimi değil, şematik gösterimdir. Gerçek pinleri adaptör etiketleri ve bataryaya özel şemayla doğrulayın. Mantık/pull-up seviyesi bataryaya uygun olmalıdır; Silicon Labs değerlendirme kartındaki yerleşik pull-up dirençleri her adaptörde varsayılamaz. [CP2112 datasheet](https://www.silabs.com/documents/public/data-sheets/cp2112-datasheet.pdf) · [CP2112-EK](https://www.silabs.com/documents/public/user-guides/CP2112-EK.pdf).

Panelde dört sekme vardır: Ölçümler, Okuma geçmişi, Batarya bağlantıları ve CP2112 bağlantı rehberi. Geçmiş, mevcut oturumda elle başlatılan son 200 okumayı tutar ve temizlenebilir; adaptör veya okuma profili değişince temizlenir. Bağlantısı kesilen batarya değiştirilmiş olabilir; bu kalıcı bir batarya kimliği/geçmiş veritabanı değildir. Geçerli okuma JSON veya CSV düğmeleriyle kaydedilebilir.

Bağlantı rehberinde ayrıca sekiz batarya çeşidi için üretici kaynak bağlantıları, nominal gerilim ve şarj gerilimi sınırları bulunur. Bunlar teknik özelliklerdir, haricî güç kaynağı ayarı değildir. Bütün haricî besleme değerleri doğrulanmamış (`null`) kalır; Mini 2 kaynakları arasındaki fark açıkça kaydedilir. Bataryanın tam etiketini ve revizyonunu eşleştirin; listelenen şarj sınırını doğrudan uçlara uygulamayın. [battery-specs.json](../assets/battery-pinouts/battery-specs.json).

<a id="normal-bms-restart"></a>

## Koşullu R2 BMS yeniden başlatma

`battery_service.reset_battery_chip(adapter, gauge_profile="bq40z50", confirmed=False, ...)` okumadan ayrıdır. Arayüzde **BMS çipini yeniden başlat** işlemi, açıkça seçilmiş adaptör, `bq40z50` profili ve varsayılanı Hayır olan onay gerektirir. Modül açıldığında veya okuma sonrasında otomatik yeniden başlatma yapılmaz.

İstekten önce, aynı yeni açılmış bağlantıda DeviceType, FirmwareVersion ve OperationStatus okunur. DeviceType ile firmware DeviceNumber tutarlı biçimde `0x4500` bildirmeli; yanıt R2 biçiminde ve firmware ana sürümü 2 olmalı; çip zaten unsealed veya full-access durumunu bildirmelidir. Sealed, bilinmeyen veya desteklenmeyen kimlik, firmware ya da erişim durumu isteği engeller. Otomatik Unseal, PF temizleme, anahtar dizisi veya güvenlik durumu yazması yoktur.

Uygulama en fazla tek yeniden başlatma isteği gönderir; otomatik tekrar denemez. `request_sent`, HID isteğinin gönderimini belirtir: `False`, `True` veya belirsizse `None`; SMBus aktarımının tamamlanması ayrıca `transport_status` alanındadır. Bu nedenle süre aşımında `request_sent=True` olsa da tamamlanma belirsiz olabilir. Gönderimden sonra iptal, çip işlemini değil izlemeyi durdurur. Sonuçlar `blocked`, `failed`, `cancelled`, `unverified` ve `unknown` durumlarını ayırır; `reset_verified` değeri `False` kalır. Aktarım onayı, yeniden başlatmanın gerçekleştiğini veya tamamlandığını kanıtlamaz. Firmware alt sürümü ham onaltılık veri olarak korunur; aynı kimliği bildiren özel firmware bu kontrollerle ayırt edilemez. Bu çip profili, DJI batarya modelleri için uyumluluk beyanı değildir.

İşlem günlükleri, gözlenen BMS/firmware bilgileriyle `battery-reset` kullanır; adaptör yolları, seri numaraları ve sabit yazma verileri dahil edilmez. Arayüz metinleri 12, bu rehber beş dildedir. Doğrulama simüle I/O kullanır; cihaz üzerinde test yapılmamıştır. Kimlik biçimi [TI bq40z50-R2 referansı, bölüm 14.1.3](https://www.ti.com/lit/ug/sluubk0b/sluubk0b.pdf) temelindedir.

<a id="battery-killer-service-review"></a>

## BatteryKiller kaynak işlem bulguları

Verilen 13 ve 26 Haziran 2021 binary’lerinin statik incelemesinde beş batarya işlem işleyicisinin gövdeleri dolu ve iki sürümde aynı bulundu; ayrı adaptör Reset düğmesi karşılaştırma için listelenmiştir. İki binary de çalıştırılmadı. Bunlar kaynak kod bulgularıdır; doğrulanmış batarya sonucu değildir. [Kaynak kimlikleri ve aktarım kapsamı](reference-migration.tr.md).

| Kaynak düğme | İşleyici | Gövdede görülen davranış |
| --- | --- | --- |
| Unseal | `button2_Click` | Gömülü sabit verilerle yazma yapar. |
| Unseal 2 | `unseal_old_button_Click` | Ayrı, gövdesi dolu bir unseal uygulamasıdır; iki sürümde gövdesi aynıdır. |
| Clear PF | `button3_Click` | Yazma yapar ve aktarım sonucunu kontrol eder. |
| Clear PF 2 | `button5_Click_1` | Okuma, yazma ve tanı çıktısı içerir; beklenen PF sonucuna bağlı kontrol görülmedi. |
| Reset Chip | `button6_Click` | Erişim/koruma akışlarından ayrı, tek bir SMBus yazmasıdır. |
| Reset | Ayrı adaptör düğmesi | CP2112 köprüsünü sıfırlar ve bağlantıyı kapatır; Reset Chip’ten farklıdır. |

Seçili gövdelerde model/çip/firmware, gerilim veya sıcaklık koşulu ve beklenen son cihaz durumunu doğrulayan geri okuma yoktur. Aktarımın başarılı olması tek başına kilidin açıldığını, PF’nin temizlendiğini veya yeniden başlatmanın başarılı olduğunu göstermez. Özellikle Clear PF 2 içindeki okumalar, doğrulanmış PF sonucu kanıtı değildir. İncelenen başlangıç/bağlantı gövdeleri yalnız CP2112’yi açıp ayarlar; bu gövdelerde çip/firmware okuması veya model seçimi görülmedi.

**Unseal ve Clear PF, OSDSS’de uygulanmış değildir.** Standart batarya okuması salt-okunur kalır; ayrı R2 yeniden başlatma API’si, denetimsiz kaynak işleyicisini kopyalamak yerine güncel kimlik/erişim kontrolleri ekler. Kaynaktaki adaptör Reset işlemi ayrı bir arayüz işlemi olarak uygulanmaz. Referansta dolu bir işleyici bulunması model uyumluluğunu kanıtlamaz.

TI kaynağında erişim seviyesi, cihazı sıfırlama ve PF verisini sıfırlama ayrı kavramlardır; çipe özgü bu açıklama bütün DJI bataryalarıyla uyumluluk göstermez. [TI bq40z50-R2 referansı](https://www.ti.com/lit/ug/sluubk0b/sluubk0b.pdf).
