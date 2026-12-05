# Şema ve PCB okuyucusu

OSDSS, bilgisayarındaki desteklenen PCB ve PDF dosyalarını kendi Python modülleriyle okuyabilir. FlexBV'nin kurulu olması gerekmez. Arşiv dosyaları bilgisayarında kalır; GitHub'a otomatik yüklenmez.

## Kurulum

Proje klasöründe:

```bash
python -m pip install ".[boards]"
```

Bu ek kurulum PCB çözümleme, PDF okuma ve PNG çıktısı bağımlılıklarını sağlar. Windows PowerShell'de sanal ortamı etkinleştirmediysen `python` yerine `.venv\Scripts\python.exe` kullanabilirsin.

## Dosyayı bul ve oku

```bash
python -m drone_service board-index "arsiv-klasoru" --query PP003675
python -m drone_service board-read "arsiv-klasoru/kart.pcb"
python -m drone_service board-read "arsiv-klasoru/kart.pcb" --query GND
python -m drone_service board-read "arsiv-klasoru/kart.pcb" --geometry
```

İlk komut dosya adında arar. `board-read` ise dosyanın içinden bileşenleri, pinleri, koordinatları ve net bağlantı kayıtlarını çıkarır. `--query` bileşen/pin/net adlarında arama yapar. Çıktı JSON'dur; başka bir uygulama da bu kütüphaneyi kullanabilir.

Desteklenen PCB biçimi şu an **XZZPCB V1.0** ailesidir. Verdiğin arşivdeki 29 PCB dosyası bu biçimdedir ve tamamı okuma kontrolünden geçti. Her `.pcb` dosyasının aynı biçimde olduğu varsayılmaz.

## PCB kart görünümünü çıkar

```bash
python -m drone_service board-render "arsiv-klasoru/kart.pcb" "kart-onizleme.svg" --query GND
```

SVG çıktısı dosyadaki çizgi, yay ve pin koordinatlarını gösterir. Bileşen etiketleri gerçek pin konumlarına göre yerleştirilir; `--query` bileşen veya net eşleşmelerini vurgular. SVG, büyütülebilen bir çizim dosyasıdır; kütüphaneye masaüstü arayüzü eklemez.

Katmanlar aynı koordinat düzeninde üst üste gösterilir. Yüz ve aynalama henüz çözülmediği için bu görünüm tam bir FlexBV karşılığı değildir. Pin işaretlerinin boyutları yalnız gösterim içindir; eksik bağlantılar ve bileşen dış çizgileri üretilmez. Mevcut çıktı dosyasının üzerine yazılmaz.

## PDF'yi oku ve görüntüsünü çıkar

```bash
python -m drone_service board-read "arsiv-klasoru/kart.pdf" --page 1
python -m drone_service board-render "arsiv-klasoru/kart.pdf" "kart-onizleme.png" --page 1 --scale 2
```

Sayfalar 1'den başlar. Çıktı dosyası varsa üzerine yazılmaz; başka ad seçilir. Çok büyük sayfalarda `--scale 1` gibi daha küçük değer kullanılabilir.

Arşivindeki 19 PDF'nin tamamı okunup PNG'ye dönüştürüldü. Bunların 18'inde çıkarılabilir metin bulunmadı; sayfa görüntüsü yine okunabilir. OCR henüz yoktur, bu yüzden resim içindeki yazılar metin aramasına otomatik katılmaz.

## Bilinmesi gereken sınırlar

- Şema, kart fotoğrafı ve PCB yerleşimi farklı belge türleridir.
- Dosyanın açılması, doğru drone veya kart revizyonu olduğunu kanıtlamaz.
- PCB bileşen/pin yüzü ve aynalama bilgisi şu an bilinmiyor; okuyucu bunları uydurmaz.
- Koordinatlar dosyanın kendi düzeninde tutulur; tüm grafik ekleri ve notlar henüz çözülmez.
- Modülün cihaz profillerindeki eşleştirme durumu ayrı tutulur. Genel dosya okuma çalışsa da model/kart eşleşmesi doğrulanmış sayılmaz.

Temel okuyucu kütüphane ve komut satırı olarak çalışır. İsteğe bağlı [Python PCB bileşeni](pcb-widget.md) tıklama, bağlantı vurgulama ve katman seçimi ekler; ileride uygulama arayüzüne gömülebilir. Genel uygulama arayüzü ve EXE paketleme henüz yapılmadı.
