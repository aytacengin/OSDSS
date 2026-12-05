# Modele göre kamera servis dosyaları

<div dir="ltr">

[English](https://github.com/aytacengin/OSDSS/blob/main/docs/air-camera-files.md) · **Türkçe** · [简体中文](https://github.com/aytacengin/OSDSS/blob/main/docs/air-camera-files.zh.md) · [हिन्दी](https://github.com/aytacengin/OSDSS/blob/main/docs/air-camera-files.hi.md) · [العربية](https://github.com/aytacengin/OSDSS/blob/main/docs/air-camera-files.ar.md)

</div>

Bu sayfa dört drone klasöründeki gerçek referans dosyalarını ve Air 2/Air 2S için salt okunur Python bileşenlerini sunar. Air kalibrasyon dosya sistemi imajları, Air E1E boot/recovery referansı ve Mini JSON kalibrasyon şablonları ayrı dosya türleridir. Dosyalar tamamlanmış, çalıştırılabilir bir 10016 onarımı sunmaz.

## İndirmeler ve model farkı

| Drone | Kod | Referans imajı | Açılmış boyut | İndir |
| --- | --- | --- | --- | --- |
| DJI Air 2 | `WM231` | `factory.img` | 17.563.648 bayt | [Air 2 ZIP](https://github.com/aytacengin/OSDSS/raw/refs/heads/main/assets/camera-service/dji-air-2/air2-wm231-factory.zip) |
| DJI Air 2S | `WM232` | `cali.img` | 67.108.864 bayt | [Air 2S ZIP](https://github.com/aytacengin/OSDSS/raw/refs/heads/main/assets/camera-service/dji-air-2s/air2s-wm232-cali.zip) |

Her ZIP, ilgili orijinal imajı ve `manifest.json` dosyasını içerir. İmajın baytları, proje sahibinin referans koleksiyonundaki dosyayla aynıdır. [Dosya manifesti](../assets/camera-service/manifest.json), model/dosya bilgilerini ve özetlerini kaydeder; her cihaz klasöründe ayrıca kendi `manifest.json` dosyası bulunur.

Air 2 imajı kamera kalibrasyon verisi ve kart kimliği içerir. Air 2S imajında ayrıca vision, ToF ve RF kalibrasyon verileri bulunur. Bunlar farklı dosya sistemi görüntüleridir; birbirlerinin yerine kullanılamazlar. İkisinde de şablonun orijinal kamera kimliği korunur; herhangi bir kamera veya firmware için evrensel kalibrasyon dosyası değildirler.

## Cihaz klasörleri ve E1E referans dosyası

`assets/camera-service` altında cihaz adını taşıyan dört klasör vardır: `dji-air-2/`, `dji-air-2s/`, `dji-mini-3-pro/` ve `dji-mini-4-pro/`. Her klasörde gerçek referans dosyaları bulunur. ZIP adları ve içlerindeki `factory.img` / `cali.img` değişmedi; Air indirme yollarına cihaz klasörü eklendi.

Her Air klasöründe ayrıca referans projenin geçici kamera-servis boot/recovery kaynaklarından aynı **163.840 baytlık** `e1e-bootarea.img.pro.enc` E1E dosyası bulunur. Bu, açılışla ilgili ayrı bir referans dosyasıdır; iki modelin kalibrasyon dosya sistemi imajından biri değildir.

| Drone | Klasör | İndir |
| --- | --- | --- |
| DJI Air 2 / `WM231` | `dji-air-2/` | [E1E](https://github.com/aytacengin/OSDSS/raw/refs/heads/main/assets/camera-service/dji-air-2/e1e-bootarea.img.pro.enc) |
| DJI Air 2S / `WM232` | `dji-air-2s/` | [E1E](https://github.com/aytacengin/OSDSS/raw/refs/heads/main/assets/camera-service/dji-air-2s/e1e-bootarea.img.pro.enc) |

İki kopyanın SHA-256 değeri `96ff0da46fe56e7ebdafe349b00a09cb8373c042923a61e7f862c85b01409fdb`. Kaynak baytlarıyla eşleşme dosya kimliğini gösterir; üreticinin orijinal stok dosyası olduğunu, firmware uyumluluğunu veya gerçek cihazda başarılı testi kanıtlamaz. Dosyanın bulunması bootloader adaptörü, bölüm yazma işlemi veya otomatik 10016 onarımı sağlamaz. Aşağıdaki salt okunur imaj işlevleri `factory.img` / `cali.img` içindir; E1E dosyasını ayrıştırmaz veya başlatmaz.

## Mini JSON kalibrasyon şablonları

`mini3p.cali` ve `mini4p.cali`, statik JSON kamera kalibrasyon tabloları içerir. Model eşleştirmeleri referans kaynağın `MINI_CALI_PROFILES` / `cali_hazirlama` sabitleriyle karşılaştırıldı. Bunlar farklı modellere ait şablonlardır; Air E1E dosyası veya boot imajı değildir. Ayrı `.sig` firmware indirmeleri aşağıda açıklanır. Şablonların yayımlanması cihaza yazma veya otomatik onarım akışı uygulamaz; model/firmware donanım uyumluluğunu kanıtlamaz. Mini 3 Pro şablonu değiştirilmeden, Mini 4 Pro şablonu da özgün `SERIAL_NUMBER` alanı korunarak sunulur; hiçbiri herhangi bir kameraya doğrudan yazılabilecek evrensel dosya değildir.

| Drone | Kod | Dosya | Bayt | İndir |
| --- | --- | --- | --- | --- |
| DJI Mini 3 Pro | `WM162` | `mini3p.cali` | 1,282,413 | [Mini 3 Pro](https://github.com/aytacengin/OSDSS/raw/refs/heads/main/assets/camera-service/dji-mini-3-pro/mini3p.cali) |
| DJI Mini 4 Pro | `WA140` | `mini4p.cali` | 1,038,948 | [Mini 4 Pro](https://github.com/aytacengin/OSDSS/raw/refs/heads/main/assets/camera-service/dji-mini-4-pro/mini4p.cali) |

SHA-256:

- `mini3p.cali`: `9ffd22a92cf241965719c5efa3264983bda71f81eb7320a664d2135cf9c0d1ed`.
- `mini4p.cali`: `478ad835f3bfe11add9bcb744627e46db0e213f4c10b4cdb723d04ac4be00c99`.

## Bağımsız Mini firmware dosyaları

Aşağıdaki değiştirilmemiş `.sig` dosyaları, belirtilen tam modellere ait ayrı firmware indirmeleridir. Mini JSON `.cali` şablonlarından ve Air E1E referansından farklıdır. Her model klasöründe metadata ve bağlantılar vardır; firmware dosyalarının kendileri GitHub Release dosyalarıdır.

| Dosya | Drone / kod | Bayt | İndir |
| --- | --- | --- | --- |
| `wm162_0802_v10.01.39.28_20230414.pro.fw.sig` | DJI Mini 3 Pro / `WM162` | 221,913,280 | [Firmware dosyasını indir](https://github.com/aytacengin/OSDSS/releases/download/camera-service-firmware-v1/wm162_0802_v10.01.39.28_20230414.pro.fw.sig) |
| `wa140_0802_v10.08.04.08_20231220.pro.fw.sig` | DJI Mini 4 Pro / `WA140` | 165,668,256 | [Firmware dosyasını indir](https://github.com/aytacengin/OSDSS/releases/download/camera-service-firmware-v1/wa140_0802_v10.08.04.08_20231220.pro.fw.sig) |

Her `.sig` dosyası 100 MiB sınırını aştığı için Git deposunun dışında, `camera-service-firmware-v1` yayınının dosyası olarak sunulur. **`git clone` ve GitHub “Code → Download ZIP” indirmesi bu dosyayı içermez.** Yukarıdaki firmware indirme bağlantısını kullanın. Her model klasöründe kendi `.cali` şablonu, metadata ve doğrudan indirme bağlantıları bulunur.

SHA-256:

- `wm162_0802_v10.01.39.28_20230414.pro.fw.sig`: `f6b772bb7d3e673b4e70808f8f3e4d96c6c3c8355880571c611b5e2f50605381`.
- `wa140_0802_v10.08.04.08_20231220.pro.fw.sig`: `9d11a28cb5ec1e5bfff7f21b5d3ef99ed6e633ed46fbc18079d4544bdcc42085`.

Firmware, referans v3_4 EXE dosyasının CArchive içindeki `fw` üyelerinden EXE çalıştırılmadan ve baytları değiştirilmeden çıkarıldı. İlgili referans `cali_fw` kopyasıyla da aynıdır. Kaynak EXE SHA-256: `ad65f863d5fde018c99f233a89d01f2f5df737a199beaa54943a61a4487c3f5f`.

Bu özetler verilen dosyaların kimliğini belirler; üretici imzasının özgünlüğünü veya cihaz/firmware uyumluluğunu doğrulamaz. Bu yayın bağımsız dosyalar sunar; çalıştırılabilir erişim ya da tamamlanmış 10016 onarım akışı sunmaz.

[DJI Mini 3 Pro (WM162)](../assets/camera-service/dji-mini-3-pro/README.tr.md) · [DJI Mini 4 Pro (WA140)](../assets/camera-service/dji-mini-4-pro/README.tr.md)

## Salt okunur kaynak kodu

[Python kaynak kodunda](../src/drone_service/camera_service/__init__.py), referans projeden alınan ayrı `air2` ve `air2s` modülleri bulunur. Her biri şunları sunar:

- Modeline ait `MODEL_CODE` ve `IMAGE_NAME`.
- Yerel imajdaki kamera kimliğini incelemek için `packaged_camera_serial(path)`.
- Mevcut bağlantı üzerinden kamera kimliğini sorgulamak için `read_camera_serial(transport, timeout=6.0)`.

Kütüphaneyi kurup imaj arşivlerini yerel olarak açtıktan sonra bu örnek yalnız dosyaları okur:

```python
from pathlib import Path
from drone_service.camera_service import air2, air2s

print(air2.MODEL_CODE, air2.IMAGE_NAME)
print(air2.packaged_camera_serial(Path("factory.img")))
print(air2s.MODEL_CODE, air2s.IMAGE_NAME)
print(air2s.packaged_camera_serial(Path("cali.img")))
```

Dönen kimlik, imaj metadatasıdır; uyumluluk kanıtı değildir. Bu işlevler imajı değiştirmez.

Cihaz sorgusu, `read(size)`, `write(bytes)` ve isteğe bağlı `reset_input_buffer()` sağlayan önceden açılmış bir bağlantı ister. Gerçek cihazı seçmek ve doğrulamak çağıran uygulamanın sorumluluğundadır; bu bileşen sürücü açmaz veya cihaz seçmez. Zaman aşımı her deneme içindir; en fazla üç deneme yapılır. Kimlik ön eki, kimlik doğrulama mekanizması değildir.

## Kapsam ve doğrulama

Çevrimdışı testler, imaj/arşiv bütünlüğünü ve simüle bağlantılarla seri numarası yanıtlarının ayrıştırılmasını kapsar. Fiziksel cihazda başarılı onarım yapıldığını kanıtlamaz. Yukarıda açıklandığı gibi E1E açılış referans dosyası dahildir. Bootloader sürücüsü, bölüm yazma veya imaj kişiselleştirme akışı uygulanmadı. Profillerdeki `gimbal_errors.clear_after_repair` durumu `planned` olarak kalır.

[10016 model kayıtlarına](error-10016.tr.md) ve [test rehberine](testing.tr.md) bakın.
