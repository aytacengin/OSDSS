# Gelişmiş gimbal kalibrasyonu

<div dir="ltr">

[English](https://github.com/aytacengin/OSDSS/blob/main/docs/advanced-gimbal.md) · **Türkçe** · [简体中文](https://github.com/aytacengin/OSDSS/blob/main/docs/advanced-gimbal.zh.md) · [हिन्दी](https://github.com/aytacengin/OSDSS/blob/main/docs/advanced-gimbal.hi.md) · [العربية](https://github.com/aytacengin/OSDSS/blob/main/docs/advanced-gimbal.ar.md)

</div>

Android referansının tanıdığı 23 drone profili aynı konum rehberini kullanır. Cihaz dik konum istediğinde animasyon drone’un burnunu yukarı kaldırma hareketini gösterir. Sağdaki çizim tutulacak konumdur. Yaklaşık ilerleme, cihazın bildirdiği aşamalardan hesaplanır. Görsel, konum isteğinin yeniden oynatılmasıyla alınmıştır.

![Gelişmiş kalibrasyon konum rehberi](images/calibration/advanced-gimbal-tr.png)

`advanced_gimbal_service`, Android referansındaki ortak kalibrasyon akışını çağrılabilir bir Python motoruna aktarır. `gimbal_service.center_gimbal` işleminden ayrıdır ve **deneyseldir; OSDSS içinde hiçbir cihaz veya firmware üzerinde doğrulanmamıştır**. 10016 onarımı gerçekleştirmez. [Model kayıtları](model-matrix.tr.md), kaynakta tanınmayı uygulama ve test kanıtından ayırır.

## Bağlantının çalıştığı ortam

Android referansı, kumandada zaten bulunan **`127.0.0.1:40007`** adresindeki yerel relay servisiyle konuşur. Bu adres istemcinin çalıştığı makineyi gösterir; PC'nin COM portuna veya doğrudan USB'sine bağlı drone anlamına gelmez. Komutu sıradan bir PC'de çalıştırmak kumanda servisini orada oluşturmaz. Uygun yerel relay ortamı önceden bulunmalıdır; OSDSS relay kurmaz veya uzaktan port yönlendirmesi oluşturmaz.

Kumanda, drone'a servis vermek için bağlantı aracısıdır. Kumanda servis profili eklenmez. Motor, önceden açılmış adaptör üzerinden ham DUML çerçeveleri kullanır; TCP zarfını relay taşıması yönetir. Bu akış otomatik fabrika moduna girmez, mod değiştirip yeniden bağlanmaz ve ayrı 40021 onarımının mod koşullarını devralmaz.

## Komut satırı

Yalnız yukarıda açıklanan mevcut kumanda relay ortamında çalıştırın. Bu ayrı komut `--kind` veya `--locator` almaz:

```bash
python -m drone_service service advanced-gimbal --profile mini-3-pro --confirm-motion --confirm-controller-relay --timeout 180
```

Android uygulamasının tanıdığı 23 drone kodunda gelişmiş kalibrasyon akışı kullanılabilir. `127.0.0.1:40007` adresindeki yetkili yerel kumanda bağlantısı açıkken Gelişmiş gimbal kalibrasyonu bölümünü açın ve konum yönergelerini izleyin. Spark, Android’in bu listesinde yer almıyor. Model ve firmware bazında fiziksel doğrulama bekliyor.

`--confirm-motion` fiziksel hareketi, `--confirm-controller-relay` gereken yerel relay ortamını onaylar. `--timeout` saniye cinsinden pozitif ve sonlu toplam süredir; varsayılanı 180'dir. Olaylar anlık JSON satırları olarak stderr'e, son sonuç tek JSON nesnesi olarak stdout'a yazılır. Çıkış kodu başarıda 0, başarısız işlemde 3, iptalde 130'dur. Ctrl+C yalnız izlemeyi bırakır.

Relay Python'un standart socket desteğini kullanır; ek pip bağımlılığı gerekmez. RC-N1 için Android USB-host sürücüsü ve izin yönetimi aktarılmadı. Kaynak akışın gerektirdiği gibi başlamadan önce DJI Fly'ı kapatın, bağlı drone'u düz, dengeli ve hareketsiz tutun, motorlarını durdurun ve gimbalın hareket alanını boş bırakın.

## Python API ve fiziksel yönlendirmeler

Seçilen drone'un tam model kodunu kullanın. `confirm_motion=False` veya kaynakta tanınmayan beklenen kod, hiçbir I/O yapılmadan `ValueError` üretir. Motor, kalibrasyonu tetiklemeden önce drone kimliğini okur ve `expected_model` ile tam eşleşmesini ister; bu kontrol kimlik doğrulaması veya firmware uyumluluk testi değildir. Taşıma, süre sınırına uyan `read(size)` / `write(frame)` ve çalışan `drain_input()` veya `reset_input_buffer()` metodu sağlamalı; aynı bağlantıda eşzamanlı okuyucu bulunmamalıdır.

Örnek, mevcut yerel relay bağlantısını bağlam yöneticisiyle açar. Çağrı fiziksel hareket ister; ana uygulama yönergeleri drone'u tutan kişiye göstermelidir.

```python
from drone_service.advanced_gimbal_service import calibrate_advanced_gimbal
from drone_service.controller_relay import open_controller_relay

def report(event):
    print(event.kind, event.message, event.progress_percent)

with open_controller_relay() as transport:
    result = calibrate_advanced_gimbal(
        transport,
        expected_model="WM162",
        confirm_motion=True,
        on_event=report,
        cancelled=lambda: False,
        timeout=180.0,
    )
print(result.to_dict())
```

`on_event`, `kind`, `message`, `stage`, `state` ve `progress_percent` alanlı `AdvancedGimbalEvent` alır; son üç alan gerektiğinde `None` olur. Olaylar `detecting`, `starting`, `running`, `vertical_required`, `keep_still` ve `completed` içerir. `vertical_required` geldiğinde kaynaktaki drone'u dik/yukarı konuma getirme yönergesini, `keep_still` geldiğinde hareketsiz tutma yönergesini gösterin. Bu geri çağrılar Android ekranındaki yönlendirmelerin yerini alır. Olayın ekrana yazılması tek başına drone'u hareket ettirmez veya yönünü doğrulamaz.

`cancelled()` ve Ctrl+C izlemeyi bırakır. **Cihaza Stop komutu gönderilmez; iptal, gimbalın durduğunun onayı değildir.** Sonuçta `device_stop_confirmed=False` kalır; tetikleme gönderilmiş olabilecekse `calibration_may_continue` belirsizliği bildirir. Geri çağrı hatası da kalibrasyon devam ederken izlemeyi sonlandırabilir.

## Sonuçlar ve testler

`AdvancedGimbalResult.to_dict()`; `ok`, `status`, `expected_model`, `model_code`, `trigger_sent`, `ack_received`, `ack_code`, `calibration_completed`, `device_stop_confirmed`, `calibration_may_continue`, `progress_percent`, `stage`, `state`, `message`, `elapsed_seconds` ve ham kimlik/durum kanıt alanları içerir. Sonuçları herkese açık paylaşmadan önce kimlik bilgilerini inceleyip maskeleyin.

Başarı için yeni bir çalışma durumu ve ardından tamamlanma gerekir. Tek başına boşta/tamamlandı paketi, hareket veya dik konum isteği yeterli değildir. Varsayılan toplam süre sınırı 180 saniyedir; bekleme durumları süreyi sonsuza uzatmaz. Diğer sonuçlar `cancelled`, `model_mismatch`, `identity_timeout`, `start_timeout`, `link_lost`, `movement_timeout`, `timeout`, `device_failed`, `transport_error` ve `callback_error` içerir.

Çevrimdışı testler simüle çerçeveleri, yönlendirmeleri, tamamlanmayı, iptali ve hataları denetler. Drone üzerinde başarılı kalibrasyon yapıldığını kanıtlamaz. CLI ve geri çağrı mesajları şu anda İngilizcedir; bu rehber beş dilde tutulur.

## Kaynağın kimliği ve model sınırları

Verilen APK, `android/digitech-gimbal/inceleme/original.apk` ile aynıdır: paket `com.openfcc.advcali121v3`, sürüm `1.21.4`, 25.060 bayt, SHA-256 `620c88c1d2c011198406a30ad9bfeb9a4b171efdd019663b631379904243d942`. Güncel kaynak manifesti `com.digitech.gimbal`, sürüm `1.25.3` olarak kayıtlıdır; ayrı sürümdür, verilen APK'nın aynı kaynakla yeniden üretildiğinin kanıtı değildir. Python motoru incelenen akışı aktarır; Android arayüzü veya APK paketlenmez.

APK DEX, saklanan Java ve güncel smali içinde 23 adlandırılmış tanıma kaydı ve ortak akış vardır. Model dalları ağırlıkla görünen adı değiştirir; özgün kaynak tanınmayan ama yanıt veren cihazla da ilerleyebilir. OSDSS açıkça tanınan beklenen kod ister. Bu 23 kayıt donanım uyumluluk listesi değildir; kaynakta bulunmamak da uyumsuzluğu kanıtlamaz.

Ayrı masaüstü uygulaması Air 2, Air 2S ve Mini 3 Pro dahil on drone kodunu dışlar; altı kayıtlı Mavic 3 kodunda JointCoarse, diğer etkin ana kodlarda DevMode seçer. Masaüstündeki kararlar Android relay akışının desteğini belirlemez. Kaynağın WM265E için 2026-09-03 başarı, WA151 için 2026-09-04 başarısızlık bildirimleri kesin firmware ve incelenmiş ham log içermeyen tarihsel gözlemlerdir; OSDSS doğrulaması değildir.

Mini 4K'nın `WA1617` / Android `WM1617` farkı çözülmüş sayılmaz; otomatik eş ad yoktur. Mini 3 Pro `WM162`, masaüstü dışlamasına rağmen Android tarafından tanınır. Lito 1 `WA152` yalnız Android kaynak kaydıdır. Kaynak konumları, özetler ve yönteme özel bulgular [referans kataloğundaki](../src/drone_service/reference_catalog.json) `advanced_calibration_review` alanında korunur.
