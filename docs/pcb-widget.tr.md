# Gömülebilir Python PCB bileşeni

<div dir="ltr">

[English](https://github.com/aytacengin/OSDSS/blob/main/docs/pcb-widget.md) · **Türkçe** · [简体中文](https://github.com/aytacengin/OSDSS/blob/main/docs/pcb-widget.zh.md) · [हिन्दी](https://github.com/aytacengin/OSDSS/blob/main/docs/pcb-widget.hi.md) · [العربية](https://github.com/aytacengin/OSDSS/blob/main/docs/pcb-widget.ar.md)

</div>

PCB modülünde model seçici, ayrı PCB ve PDF sekmeleri ve sağlanan 48 dosya (29 PCB, 19 PDF) için gömülü görüntüleyici bulunur. Model seçimi yalnız belgeleri süzer; bağlı drone’un servis profilini değiştirmez. Yerel dosya açma ve PDF sayfalama kullanılabilir. Klasör adları kaynak koleksiyonuna ilişkin ipucudur; kart revizyonu uyumluluğu doğrulanmış değildir. [Kütüphane ve dosyalar](../assets/board-library/README.tr.md)

Uygulamanın PCB modülünde dosya başarıyla açılınca belgeye daha fazla alan bırakmak için dosya listesi gizlenir. Dosyalar düğmesi listeyi gösterir/gizler; model veya PCB/PDF sekmesi değişince liste tekrar görünür. Geniş görünüm, ana üst çubuğu, servis menüsünü ve genel başlığı gizler. Kartın model/tür kontrolleri, Dosyalar ve Normal görünüm düğmeleri ile coder alt bağlantısı görünür kalır; Normal görünüm olağan yerleşime döndürür. PCB tuvali açık gri zemin ve kontrastlı bileşen, pin ve bağlantı vurguları kullanır.

Bileşen etiketleri varsayılan Otomatik kipinde genel görünümde gizlenir; yakınlaştırıldığında çakışmayan etiketler görünür. Her zaman/Kapalı ile tüm etiketler gösterilebilir veya gizlenebilir; üzerine gelinen veya seçilen bileşen adı okunabilir kalır. Metin, yakınlaştırmayla büyümek yerine ekran boyutunu korur. Kart açıldığında alana sığar; pencere boyutu değişince kullanıcının yakınlaştırması korunur.

İsteğe bağlı yerel PySide6 `QWidget`, referans arayüzün PCB modülüne doğrudan gömülüdür; başka Python uygulamalarında da kullanılabilir. Tarayıcı, HTML sunucusu ve FlexBV kullanmaz. `.[board-ui]` XZZ ve PySide6 Essentials kurar; PDF için `.[boards,board-ui]`. Temel katalog ve `BoardModel` Qt ithal etmez. Kontroller İngilizce/Türkçedir; 12 katalog dili farklı kapsamdadır.

Minimal Debian/Ubuntu'da `libegl1` ve `libopengl0` gerekir. `QT_QPA_PLATFORM=offscreen` başsız test içindir; gerçek etkileşimde normal ekran ortamı gerekir. Ana uygulama `QApplication`, pencere ve yerleşimi yönetir. İthal etme pencere veya olay döngüsü açmaz. `load_file` açık ve eşzamanlıdır; büyük dosya GUI'yi kısa süre durdurabilir. Önce ayrıştırdığı için yanlış dosya önceki kartı korur. Hataları ana uygulama ele almalı, boyut hazırken `fit_board()` çağırmalı; QWidget işlemleri GUI iş parçacığındadır. EXE paketlemesi sınanmadı.

Bileşen etiketine tıklama bileşeni ve ayrı netlerini seçer; gövde farklı netleri kısa devre yapıyor sayılmaz. Pine veya ayrıntı listesindeki pine tıklama tam neti seçer; bağlı pin ve etiketler vurgulanır, kesik çizgiler ortak net üyeliğini gösterir. Arama referans, kayıtlı etiket ve net adlarını bulur; aynı adlar ayrı kimliktir. En fazla 100 sonuç ve toplam sayı gösterilir.

Sayısal kaynak katmanlar ayrı açılıp kapanır; numaralar doğrulanmış ön/arka yüz değildir. Pin katmanı bilinmediğinden pinler görünür kalır. Boş alanı sürükleyerek kaydır, tekerlekle yakınlaştır; sığdır/temizle vardır, seçim yakınlaştırmayı sıfırlamaz. Mantıksal bağlantılar kapatılabilir.

API: `select_component(component_id)`, `select_pin("pin:0")`, `select_net(net_id)`, `set_layer_visible(layer_id, bool)`. Kimlikler yalnız mevcut dosyaya aittir. Net 0 veya çözülemeyen net için bağlantı üretilmez. `BoardModel` Qt olmadan kullanılır; linkler kaynak/hedef pin ve net kimliğini içerir, bakır iz geometrisi değildir. Koordinatlar korunur, etikette gerçek pinlerin ortalaması kullanılır; pinsiz bileşene konum uydurulmaz. Yüz, aynalama, via ve açıklamalar [okuyucu sınırlarına](board-documents.tr.md) tabidir.

Sentetik testler gerçek offscreen tıklamayı, katmanları, arama/ayrıntı seçimini, tekrar yüklemeyi, hatalı girişi, aynı adları ve ayrı/atanmamış netleri denetler. Yerel 805 pin/8 katman IMU ve 11.898 pin/14 katman Mavic 3 kartı yüklendi; belgeler değişmedi. Elektriksel doğruluk, revizyon uyumu, tamamlanmış uygulama veya EXE doğrulanmış sayılmaz.

## Komut ve API örnekleri

```bash
python -m pip install ".[board-ui]"
```

```python
from drone_service.board_widget import BoardWidget

# The host already owns QApplication, its main window and layout.
viewer = BoardWidget(parent=your_panel, language="tr")
your_layout.addWidget(viewer)
viewer.load_file("local-boards/board.pcb")
viewer.selection_changed.connect(handle_board_selection)
```

```python
from drone_service.board_model import BoardModel

model = BoardModel.from_file("local-boards/board.pcb")
print(model.layers)
result = model.search("GND")
net = next(item for item in result["items"] if item["kind"] == "net")
selection = model.select_net(net["id"])
print(selection["component_ids"], selection["links"])
```

PCB görünümü artık Bileşen yerleşimi moduyla açılır: kaynak bileşen gövdesi çizgi/yayları, kayıtlı boyut/dönüşüyle desteklenen yuvarlak/dikdörtgen pad’ler ve varsa kapalı 28. katman kart konturu çizilir. Yollar modu sayısal kaynak katman yollarını gösterir. Desteklenmeyen pad şekilleri küçük ekran işaretçisi olarak kalır. Özgün koordinatlar ve kesikli mantıksal net bağlantıları korunur; fotoğraf, parça değeri/BOM veya ön/arka yüz kimliği çıkarılmaz. Görüntüleyici kontrolleri İngilizce/Türkçe kalır.

Sola/sağa döndür, PCB görünümünü 90° çevirip alana sığdırır; Kartı sığdır seçilen açıyı korur. Kaynak koordinatlar ve net ilişkileri değişmez. Bileşen yerleşimi/Yollar geçişi dönüşü korur; yeni PCB başarıyla açılınca açı 0° olur.
