# OpenSource Drone Service Software (OSDSS)

<div dir="ltr">

[English](https://github.com/aytacengin/OSDSS/blob/main/README.md) · **Türkçe** · [简体中文](https://github.com/aytacengin/OSDSS/blob/main/README.zh.md) · [हिन्दी](https://github.com/aytacengin/OSDSS/blob/main/README.hi.md) · [العربية](https://github.com/aytacengin/OSDSS/blob/main/README.ar.md)

</div>

<div dir="ltr">

```text
  ___  ____  ____  ____  ____
 / _ \/ ___||  _ \/ ___|/ ___|
| | | \___ \| | | \___ \___ \
| |_| |___) | |_| |___) |___) |
 \___/|____/|____/|____/|____/

 DJI DRONE SERVICE / OPEN SOURCE
```

</div>

**Mevcut odağımız DJI drone’larıdır. Kumandalar ve diğer markalar şu an kapsamda değildir.**

**Bilgi paylaşılsın. Drone'lar onarılabilsin. Araçlar herkes için ücretsiz olsun.**


| Drone kod profilleri | Bağımsız modüller | Katalog etiketi dilleri |
| --- | --- | --- |
| **59** referans kaydı | **11** servis modülü | **12** dil |

[Tüm drone kayıtları](docs/model-matrix.tr.md) · [Bağlantı ve fabrika modu](docs/transport-and-modes.tr.md) · [Gelişmiş gimbal](docs/advanced-gimbal.tr.md) · [Şema okuyucusu](docs/board-documents.tr.md)

[Katkı rehberi](CONTRIBUTING.tr.md) · [Yol haritası](ROADMAP.tr.md) · [GitHub'ı öğren](docs/github-rehberi.tr.md)

Drone bakım ve onarım bilgisini ortak bir yerde geliştirmek için kurulan açık kaynak **Python kütüphanesi ve komut satırı araçları** projesidir. Geliştiriciler, servis teknisyenleri ve araştırmacılar bilgi ve kod paylaşarak katkı verebilir.

Ana teknik referansımız daha önce geliştirdiğimiz **DJI Service Tool** projesidir. Oradaki birikimi cihaz profilleri, ayrı işlev modülleri ve tekrarlanabilir testlerle düzenliyoruz.

**Tıklanabilir PCB bileşeni:** `BoardWidget`, ileride tasarlanacak Python uygulama arayüzüne gömülebilir. Bileşen/pin seçimi, aynı hatta bağlı noktaların vurgulanması, mantıksal bağlantı çizgileri ve katman açma/kapatma içerir. Kurulum: `.[board-ui]`. Genel uygulama arayüzü ve EXE paketleme henüz yapılmadı. [Entegrasyon rehberi](docs/pcb-widget.tr.md).

## Bugün ne çalışıyor?

Proje başlangıç aşamasındadır. Kütüphane kurulabilir; **59 drone kod profilini ve 11 modülü listeleme, profil doğrulama ve çevrimdışı testler** çalışır.

**Bu depoda henüz gerçek drone üzerinde servis işlemi yapan bir uygulama bulunmuyor.** Modül dosyaları şu anda işlev tanımlarını içerir. Cihaz işlemleri `planned` veya açıkça `unsupported` olarak kayıtlıdır; bu, cihazın desteklendiği veya işlemin çalıştığı anlamına gelmez.

## Modüller

| Modül | İçindeki işlemler |
| --- | --- |
| Gimbal kalibrasyonu | Cihaza özel kalibrasyon |
| Gelişmiş gimbal kalibrasyonu | Çok aşamalı kalibrasyon, ilerleme ve iptal isteği; Android referansı ayrı izlendi |
| Cihaz modları | Mod sorgulama, fabrika moduna giriş ve normal moda dönüş; destek her modelde ayrı |
| Gimbal hata işlemleri | Hata okuma, onarım sonrası uygun hataların temizlenmesi |
| Parametreler | Okuma ve yazma için ayrı yetenek tanımları |
| NFZ ve irtifa | Belgelenmiş ayarların incelenmesi ve desteklenen yapılandırmaların araştırılması |
| FCC | Radyo bölgesi ayarlarının incelenmesi ve desteklenen yapılandırmaların araştırılması |
| Vision ve ToF | Vision kalibrasyonu ve ToF kalibrasyonu için ayrı işlemler |
| Firmware | Sürüm okuma ve desteklenen orijinal firmware güncelleme akışları |
| Anakart şemaları ve PCB | Yerel XZZ PCB içeriği, bileşen/pin/net arama, PDF metni, PCB SVG ve PDF PNG çıktısı; model/kart eşleştirmesi doğrulanmadı |
| Batarya yönetimi | Kimlik, hücre voltajı, sıcaklık, döngü, kapasite ve sağlık bilgisi okuma; raporlama hedefleniyor |

**Şema okuyucusu:** dosya arama, desteklenen XZZ PCB dosyalarından bileşen/pin/net okuma, PDF sayfa metni, PCB için SVG ve PDF için PNG görüntü çıktısı. Belgeler bilgisayarında kalır. Elektriksel şema, kart yerleşimi ve kart fotoğrafı ayrı türlerdir; model ve kart revizyonu ayrıca doğrulanmalıdır. Ayrıntılar: [şema modülü](docs/board-documents.tr.md).

**12 dil:** Türkçe, İngilizce, Rusça, Hintçe, Arapça, Almanca, Basitleştirilmiş Çince, Fransızca, İtalyanca, Svahili, Geleneksel Çince ve Tayca. Şu an modül adları ve durum etiketleri çevrilidir; tüm teknik belgeler ve hata mesajları 12 dile çevrilmiş değildir. [Çeviri kapsamı](docs/languages.tr.md).

Bu tanıtım sayfası İngilizce, Türkçe, Basitleştirilmiş Çince, Hintçe ve Arapça okunabilir. Tüm proje belgeleri ve issue formları da bu beş dilde sunulur. Her güncellemede önce dil kontrolü yapılır.

NFZ/irtifa ve FCC çalışmaları desteklenen, yetkili arayüzler ve geçerli kullanım sınırları kapsamında ele alınır. Şu anki depoda sınırlama atlatma, firmware yaması veya cihaza serbest komut gönderme kodu yoktur.

## Cihazlar ayrı profillerde

Katalogda ana kaynak ve Android referansından **59 drone kod profili** bulunur. Alternatif/eski kodlar da ayrı kayıttır; bu sayı doğrulanmış 59 ürün desteği anlamına gelmez. [Tüm kayıtlar ve çözülmemiş kod farkları](docs/model-matrix.tr.md). Her profil ayrı JSON dosyasıdır.

Bir cihazın bir işlemi için dört durum kullanılabilir:

- `planned`: İncelenecek/geliştirilecek; destek iddiası yok.
- `experimental`: Uygulama üzerinde çalışılıyor; kapsam ve sınırlamalar açıklanmalı.
- `verified`: Belirtilen firmware sürümü için gözden geçirilmiş test kanıtı var.
- `unsupported`: Bu profil için işlem desteklenmiyor; nedeni belirtilmeli.

Bir modelin işlemini başka modele otomatik uygulamayacağız. Parametre okuma çalışsa bile yazma ayrı doğrulanacak. Vision ve ToF sonuçları da ayrı tutulacak.

## Nasıl denersin?

Python 3.11+ ve Git kurulu bir bilgisayar yeterlidir. İlk katalog denemesi için drone gerekmez.

```bash
git clone https://github.com/aytacengin/OSDSS.git
cd OSDSS
python -m venv .venv
```

Windows PowerShell'de aşağıdaki komutlar ortamı etkinleştirmeden çalışır:

```powershell
.venv\Scripts\python.exe -m pip install -e ".[boards]"
.venv\Scripts\python.exe -m drone_service profiles
.venv\Scripts\python.exe -m drone_service profile mini-3-pro
.venv\Scripts\python.exe -m unittest discover -s tests -v
```

Linux/macOS'ta ortamı `source .venv/bin/activate` ile etkinleştir; ardından aynı `python` kurulum ve test komutlarını kullan.

## Nasıl katkı verilir?

Yazılım geliştirme, teknik dokümantasyon, hata bildirimi, test hazırlama ve çeviri katkılarını bekliyoruz. Önce [katkı rehberini](CONTRIBUTING.tr.md) okuyup ilgili issue üzerinden konuşabiliriz. Küçük ve açıkça tanımlanmış işler ilk katkı için uygundur.

GitHub her değişiklikte cihaz gerektirmeyen testleri çalıştırır. Gerçek cihaz testi, o cihazı olan katkıcının bilgisayarında yapılır; model, firmware, işlem, kod sürümü ve sonuç raporlanır. Ayrıntılar: [test rehberi](docs/testing.tr.md).

Yazılımı ücretsiz sunuyoruz. [GPLv3 lisansı](LICENSE) ticari kullanıma da izin verir; dağıtılan değişiklikler lisansın kaynak paylaşımı koşullarına uymalıdır. Katkılar gönüllüdür. Proje DJI'dan bağımsızdır.

[Modele göre 10016 kamera onarımı referansları](docs/error-10016.tr.md).
