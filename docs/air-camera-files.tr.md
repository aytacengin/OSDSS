# Air 2 ve Air 2S kamera kaynak kodu ve imaj dosyaları

<div dir="ltr">

[English](https://github.com/aytacengin/OSDSS/blob/main/docs/air-camera-files.md) · **Türkçe** · [简体中文](https://github.com/aytacengin/OSDSS/blob/main/docs/air-camera-files.zh.md) · [हिन्दी](https://github.com/aytacengin/OSDSS/blob/main/docs/air-camera-files.hi.md) · [العربية](https://github.com/aytacengin/OSDSS/blob/main/docs/air-camera-files.ar.md)

</div>

Bu sayfa, modele göre ayrılmış gerçek referans imajlarını ve salt okunur Python bileşenlerini sunar. Tamamlanmış, çalıştırılabilir bir 10016 onarımı sunmaz.

## İndirmeler ve model farkı

| Drone | Kod | Referans imajı | Açılmış boyut | İndir |
| --- | --- | --- | --- | --- |
| DJI Air 2 | `WM231` | `factory.img` | 17.563.648 bayt | [Air 2 ZIP](https://github.com/aytacengin/OSDSS/raw/refs/heads/main/assets/camera-service/air2-wm231-factory.zip) |
| DJI Air 2S | `WM232` | `cali.img` | 67.108.864 bayt | [Air 2S ZIP](https://github.com/aytacengin/OSDSS/raw/refs/heads/main/assets/camera-service/air2s-wm232-cali.zip) |

Her ZIP, ilgili orijinal imajı ve `manifest.json` dosyasını içerir. İmajın baytları, proje sahibinin referans koleksiyonundaki dosyayla aynıdır. [Dosya manifesti](../assets/camera-service/manifest.json), model, dosya adı, boyut ve imaj/arşiv SHA-256 değerlerini kaydeder.

Air 2 imajı kamera kalibrasyon verisi ve kart kimliği içerir. Air 2S imajında ayrıca vision, ToF ve RF kalibrasyon verileri bulunur. Bunlar farklı dosya sistemi görüntüleridir; birbirlerinin yerine kullanılamazlar. İkisinde de şablonun orijinal kamera kimliği korunur; herhangi bir kamera veya firmware için evrensel kalibrasyon dosyası değildirler.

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

Çevrimdışı testler, imaj/arşiv bütünlüğünü ve simüle bağlantılarla seri numarası yanıtlarının ayrıştırılmasını kapsar. Fiziksel cihazda başarılı onarım yapıldığını kanıtlamaz. Bu aktarımda boot yükleyicisi, boot imajı, bölüm yazma veya imaj kişiselleştirme akışı yoktur. Profillerdeki `gimbal_errors.clear_after_repair` durumu `planned` olarak kalır.

[10016 model kayıtlarına](error-10016.tr.md) ve [test rehberine](testing.tr.md) bakın.
