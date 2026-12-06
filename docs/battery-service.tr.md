# Batarya okuma ve pin bağlantı görselleri

<div dir="ltr">

[English](https://github.com/aytacengin/OSDSS/blob/main/docs/battery-service.md) · **Türkçe** · [简体中文](https://github.com/aytacengin/OSDSS/blob/main/docs/battery-service.zh.md) · [हिन्दी](https://github.com/aytacengin/OSDSS/blob/main/docs/battery-service.hi.md) · [العربية](https://github.com/aytacengin/OSDSS/blob/main/docs/battery-service.ar.md)

</div>

Batarya modülü, açıkça seçilen **CP2112 USB–SMBus adaptörü** üzerinden bağlı bataryayı okur. Arayüzü, alan adları ve pinout galerisi uygulamanın 12 dilini kullanır. Bu deneysel bir salt-okunur servistir; OSDSS içinde hiçbir batarya/model/firmware bileşimi cihaz üzerinde doğrulanmamıştır.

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

Türetilmiş sonuçlar bildirilen tam dolum/tasarım kapasitesi oranı, gerilim × işaretli akım ve en az iki pozitif hücre değerinin en büyük–en küçük farkıdır. Bunlar ölçüm hesaplarıdır, batarya sağlığı kararı değildir. Firmware kullanılamaz: standart okumada firmware sürüm alanı yoktur; referansın ayrı ReadFW işleyicisi boştur.

## Sonuçlar ve raporlar

Okuma sonuçları `success`, `partial`, `failed` veya `cancelled` olur; `success` batarya sağlığını değil okumanın tamamlanmasını belirtir. Her alan gerçek değer/birim/ham verisini veya hatasını korur. Taşıma çağrılarının süre sınırı vardır; yerel çağrı temizlenmeyi bekliyorsa dönene kadar aynı adaptör yeniden açılamaz.

Python API’si `battery_service.read_battery(adapter, gauge_profile="sbs", timeout=2.0)`; seçilebilecek adaptörler `battery_transport.discover_adapters()` ile alınır. Yerel `export_battery_report(result, path)` ve `export_battery_csv(result, path)` gözlem zamanını ve veriyi korur; mevcut dosyanın üzerine yazmaz. CSV metni elektronik tablo formüllerine karşı kaçışlanır. Yerel raporlar seri numarası içerebilir; işlem günlüklerine ölçüm raporu yerine okuma sonucu ve hatalar kaydedilir.

[Beş özgün bağlantı görseli](../assets/battery-pinouts/README.tr.md), DJI Mavic 2 Pro / Zoom, Mavic Air, Air 2, Mini 2 ve Mavic Mini içindir. Kaynak arayüzdeki sekme/kontrol ilişkileri, görsel hashleri ve iki kaynak EXE’nin hashleri manifestte kayıtlıdır. Özgün PNG baytları korunur; görsel ilişkisi her batarya revizyonuyla uyumluluk kanıtı değildir. Modeli ve konektör yönünü gerçek bataryayla karşılaştırın.

Modül çip kilidi açma, koruma değişikliği veya sıfırlama uygulamaz. Kaynak binary’ler çalıştırılmadan statik olarak incelendi. Otomatik testler simüle adaptör verileri ve gerçek yerel görseller kullanır; cihaz doğrulaması yerine geçmez.

## CP2112 bağlantı özeti

![CP2112 bağlantı özeti](../assets/battery-pinouts/cp2112-connection.svg)

Özgün OSDSS çizimi USB → CP2112 ve SDA/SCL/GND sinyal bağlantılarını gösterir. Fotoğraf veya fiziksel pin sırası çizimi değil, şematik gösterimdir. Gerçek pinleri adaptör etiketleri ve bataryaya özel şemayla doğrulayın. Mantık/pull-up seviyesi bataryaya uygun olmalıdır; Silicon Labs değerlendirme kartındaki yerleşik pull-up dirençleri her adaptörde varsayılamaz. [CP2112 datasheet](https://www.silabs.com/documents/public/data-sheets/cp2112-datasheet.pdf) · [CP2112-EK](https://www.silabs.com/documents/public/user-guides/CP2112-EK.pdf).

Panelde dört sekme vardır: Ölçümler, Okuma geçmişi, Batarya bağlantıları ve CP2112 bağlantı rehberi. Geçmiş, mevcut oturumda elle başlatılan son 200 okumayı tutar ve temizlenebilir; adaptör veya okuma profili değişince temizlenir. Bağlantısı kesilen batarya değiştirilmiş olabilir; bu kalıcı bir batarya kimliği/geçmiş veritabanı değildir. Geçerli okuma JSON veya CSV düğmeleriyle kaydedilebilir.

Bağlantı rehberinde ayrıca sekiz batarya çeşidi için üretici kaynak bağlantıları, nominal gerilim ve şarj gerilimi sınırları bulunur. Bunlar teknik özelliklerdir, haricî güç kaynağı ayarı değildir. Bütün haricî besleme değerleri doğrulanmamış (`null`) kalır; Mini 2 kaynakları arasındaki fark açıkça kaydedilir. Bataryanın tam etiketini ve revizyonunu eşleştirin; listelenen şarj sınırını doğrudan uçlara uygulamayın. [battery-specs.json](../assets/battery-pinouts/battery-specs.json).
