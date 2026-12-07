# Kart şemaları ve PCB belgeleri

<div dir="ltr">

[English](https://github.com/aytacengin/OSDSS/blob/main/docs/board-documents.md) · **Türkçe** · [简体中文](https://github.com/aytacengin/OSDSS/blob/main/docs/board-documents.zh.md) · [हिन्दी](https://github.com/aytacengin/OSDSS/blob/main/docs/board-documents.hi.md) · [العربية](https://github.com/aytacengin/OSDSS/blob/main/docs/board-documents.ar.md)

</div>

PCB modülünde model seçici, ayrı PCB ve PDF sekmeleri ve sağlanan 51 dosya (32 PCB, 19 PDF) için gömülü görüntüleyici bulunur. Model seçimi yalnız belgeleri süzer; bağlı drone’un servis profilini değiştirmez. Yerel dosya açma ve PDF sayfalama kullanılabilir. Klasör adları kaynak koleksiyonuna ilişkin ipucudur; kart revizyonu uyumluluğu doğrulanmış değildir. [Kütüphane ve dosyalar](../assets/board-library/README.tr.md)

Uygulamanın PCB modülünde dosya başarıyla açılınca belgeye daha fazla alan bırakmak için dosya listesi gizlenir. Dosyalar düğmesi listeyi gösterir/gizler; model veya PCB/PDF sekmesi değişince liste tekrar görünür. Geniş görünüm, ana üst çubuğu, servis menüsünü ve genel başlığı gizler. Kartın model/tür kontrolleri, Dosyalar ve Normal görünüm düğmeleri ile coder alt bağlantısı görünür kalır; Normal görünüm olağan yerleşime döndürür. PCB tuvali açık gri zemin ve kontrastlı bileşen, pin ve bağlantı vurguları kullanır.

Proje sahibi, özgün `DJI 4P IMU` PCB/PDF çiftini **DJI Phantom 4 Pro — IMU (P02073.05)** olarak tanımladı. Manifestte `source_model_label`, `model_basis: maintainer_identified`, `board_code: P02073.05` ve belge filtreleme için `phantom-4-professional` ilişkisi kaydedilir. Özgün yollar, dosya adları ve SHA-256 değerleri değişmedi.

Yerel XZZPCB V1.0 boardview ve PDF sayfaları okunur; FlexBV, Android, arayüz veya cihaz bağlantısı gerekmez. Dosya adı/model/revizyon ipuçları içerik çözümünden ayrıdır. `.[boards]` şifre çözme, PDFium ve PNG bağımlılıklarını kurar; temel katalog bağımlılıksızdır. [Atıflar](../THIRD_PARTY_NOTICES.tr.md).

`board-index` dosya adlarını arar, yürütülebilirleri dışlar ve göreli yollar verir. Belgeler yüklenmez, değiştirilmez veya görüntüleyicide açılmaz. `board-read` JSON çıktısı bileşenleri, pin adları/koordinatlarını, net kimlik/adlarını, test padlerini, SHA-256'yı, sayımları, kapsamı ve uyarıları verir; `--geometry` desteklenen çizgi/yayları ekler. Sorgu eşleşmeleri ve bağlı kayıtları seçer: sayım/kapsam asıl dosyaya, `selection` filtrelenmiş sonuca aittir.

`.pcb` tek bir evrensel biçim değildir; desteklenmeyen başlık/düzen reddedilir. Koordinatlar kaynak çerçevesinde mil olarak korunur. Yüz, aynalama ve ayrık kart eşleşmesi bilinmiyor. Etiketler doğrulanmış BOM değeri değildir; via, gömülü görüntü ve açıklama sonları tam çözülmez. Eksik alan uydurulmaz.

`board-render` PCB için statik SVG üretir; sorgu ölçeği değiştirmeden eşleşmeleri vurgular. Kaynak katmanlar üst üste gösterilir. Pin/çizgi sembolleri üretim ölçüsü değildir; eksik hat, pad boyutu veya gövde çizilmez. SVG elektrik şeması veya etkileşimli görünüm değildir. Mevcut çıktı üzerine yazılmaz.

PDF sayfaları 1'den başlar. PNG üzerine yazma reddedilir; büyük sayfalarda ölçeği düşür. Metin çıkarma OCR veya elektriksel bağlantı çıkarımı değildir; görüntü PDF'leri metin boşken de görüntülenir. [PDFium API](https://pypdfium2.readthedocs.io/en/stable/python_api.html) kullanılır; yükleme veya dış görüntüleyici yoktur. [Yerel PCB bileşeni](pcb-widget.tr.md) ayrıca tıklama, ortak net ve katman seçimi sağlar.

05.12.2026 kontrolü: 29 PCB'de 51.204 bileşen kaydı, 170.779 pin, 28.137 net çözüldü; sıfır olmayan pin-net kimlikleri kendi dosyasında eşleşti. Tekrarlı kartlar aynı fiziksel parçaları sayabilir. 19 tek sayfalık PDF okundu ve PNG üretildi; 18'inde çıkarılabilir metin yoktu. Kaynak dosyalar değişmedi. Bu sonuç yalnız o arşivin ayrıştırma/görüntülemesidir; evrensel destek veya çizim doğruluğu kanıtı değildir. Açık testler sentetik dosyalardır.

Sağlanan koleksiyon, değişmeyen dosya özetleri ve özgün klasör yollarıyla `assets/board-library` içindedir. Kütüphanede, proje sahibinin tanımladığı Phantom 4 Pro IMU dahil okunabilir drone model adları gösterilir. Harici görüntüleyici EXE’si yoktur. Kullanıcılar kendi yerel koleksiyonlarını da okuyabilir.

## Komut ve API örnekleri

```bash
python -m pip install ".[boards]"
```

```bash
python -m drone_service board-index "path/to/your/board-collection"
python -m drone_service board-index "path/to/your/board-collection" --query PP003675
```

```bash
python -m drone_service board-read "my-boards/board.pcb"
python -m drone_service board-read "my-boards/board.pcb" --query GND
python -m drone_service board-read "my-boards/board.pcb" --geometry
```

```python
from drone_service.board_reader import read_board, search_board

board = read_board("my-boards/board.pcb")
print(board["counts"])
matches = search_board(board, "GND", limit=20)
print(matches["counts"], matches["truncated"])
```

```bash
python -m drone_service board-render "my-boards/board.pcb" "board-preview.svg" --query GND
```

```bash
python -m drone_service board-read "my-boards/board.pdf" --page 1
python -m drone_service board-read "my-boards/board.pdf" --page 1 --query R1
python -m drone_service board-render "my-boards/board.pdf" "preview.png" --page 1 --scale 2
```

PCB görünümü artık Bileşen yerleşimi moduyla açılır: kaynak bileşen gövdesi çizgi/yayları, kayıtlı boyut/dönüşüyle desteklenen yuvarlak/dikdörtgen pad’ler ve varsa kapalı 28. katman kart konturu çizilir. Yollar modu sayısal kaynak katman yollarını gösterir. Desteklenmeyen pad şekilleri küçük ekran işaretçisi olarak kalır. Özgün koordinatlar ve kesikli mantıksal net bağlantıları korunur; fotoğraf, parça değeri/BOM veya ön/arka yüz kimliği çıkarılmaz. Görüntüleyici kontrolleri İngilizce/Türkçe kalır.

Sola/sağa döndür, PCB görünümünü 90° çevirip alana sığdırır; Kartı sığdır seçilen açıyı korur. Kaynak koordinatlar ve net ilişkileri değişmez. Bileşen yerleşimi/Yollar geçişi dönüşü korur; yeni PCB başarıyla açılınca açı 0° olur.
