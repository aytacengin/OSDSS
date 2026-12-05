# OpenSource Drone Service Software (OSDSS)

**Bilgi paylaşılsın. Drone'lar onarılabilsin. Araçlar herkes için ücretsiz olsun.**

[English](README.md) · **Türkçe** · [简体中文](README.zh.md) · [हिन्दी](README.hi.md) · [العربية](README.ar.md)

[Katkı rehberi](CONTRIBUTING.md) · [Yol haritası](ROADMAP.md) · [GitHub'ı öğren](docs/github-rehberi.tr.md)

Drone bakım ve onarım bilgisini ortak bir yerde geliştirmek için kurulan açık kaynak **Python kütüphanesi ve komut satırı araçları** projesidir. Geliştiriciler, servis teknisyenleri ve araştırmacılar bilgi ve kod paylaşarak katkı verebilir.

Ana teknik referansımız daha önce geliştirdiğimiz **DJI Service Tool** projesidir. Oradaki birikimi cihaz profilleri, ayrı işlev modülleri ve tekrarlanabilir testlerle düzenliyoruz.

## Bugün ne çalışıyor?

Proje başlangıç aşamasındadır. Kütüphane kurulabilir; **8 cihaz profilini ve 9 modülü listeleme, profil doğrulama ve çevrimdışı testler** çalışır.

**Bu depoda henüz gerçek drone üzerinde servis işlemi yapan bir uygulama bulunmuyor.** Modül dosyaları şu anda işlev tanımlarını içerir. Her cihaz işlemi `planned` olarak kayıtlıdır; bu, cihazın desteklendiği veya işlemin çalıştığı anlamına gelmez.

## Modüller

| Modül | İçindeki işlemler |
| --- | --- |
| Gimbal kalibrasyonu | Cihaza özel kalibrasyon |
| Gimbal hata işlemleri | Hata okuma, onarım sonrası uygun hataların temizlenmesi |
| Parametreler | Okuma ve yazma için ayrı yetenek tanımları |
| NFZ ve irtifa | Belgelenmiş ayarların incelenmesi ve desteklenen yapılandırmaların araştırılması |
| FCC | Radyo bölgesi ayarlarının incelenmesi ve desteklenen yapılandırmaların araştırılması |
| Vision ve ToF | Vision kalibrasyonu ve ToF kalibrasyonu için ayrı işlemler |
| Firmware | Sürüm okuma ve desteklenen orijinal firmware güncelleme akışları |
| Anakart şemaları ve PCB | Yerel PDF/PCB dosyalarını kataloglama ve arama; model/kart revizyonu eşleştirmesi geliştirme aşamasında |
| Batarya yönetimi | Kimlik, hücre voltajı, sıcaklık, döngü, kapasite ve sağlık bilgisi okuma; raporlama hedefleniyor |

**Şema arşivi için çalışan ilk işlev:** yerel PDF/PCB dosyalarını listeleme ve dosya adlarında arama. Bu sürüm PCB içeriğini çözümlemez veya PDF görüntülemez. Belgeler bilgisayarında kalır. Ayrıntılar: [şema modülü](docs/board-documents.md).

**12 dil:** Türkçe, İngilizce, Rusça, Hintçe, Arapça, Almanca, Basitleştirilmiş Çince, Fransızca, İtalyanca, Svahili, Geleneksel Çince ve Tayca. Şu an modül adları ve durum etiketleri çevrilidir; tüm teknik belgeler ve hata mesajları 12 dile çevrilmiş değildir. [Çeviri kapsamı](docs/languages.md).

Bu tanıtım sayfası İngilizce, Türkçe, Basitleştirilmiş Çince, Hintçe ve Arapça okunabilir. Diğer belgeler şu an İngilizce veya Türkçedir.

NFZ/irtifa ve FCC çalışmaları desteklenen, yetkili arayüzler ve geçerli kullanım sınırları kapsamında ele alınır. Şu anki depoda sınırlama atlatma, firmware yaması veya cihaza serbest komut gönderme kodu yoktur.

## Cihazlar ayrı profillerde

Başlangıç profilleri: **Mavic Air 2, Air 2S, Air 3, Air 3S, Mini 3, Mini 3 Pro, Mini 4 Pro ve Mavic 3.** Her model ayrı bir JSON dosyasındadır. Model kodları ana referanstaki kayıtlardan alınmıştır; cihaz üzerinde yeniden doğrulama gerektirir.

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
.venv\Scripts\python.exe -m pip install -e .
.venv\Scripts\python.exe -m drone_service profiles
.venv\Scripts\python.exe -m drone_service profile mini-3-pro
.venv\Scripts\python.exe -m unittest discover -s tests -v
```

Linux/macOS kurulum adımları [İngilizce README'de](README.md#try-the-foundation) bulunur.

## Nasıl katkı verilir?

Yazılım geliştirme, teknik dokümantasyon, hata bildirimi, test hazırlama ve çeviri katkılarını bekliyoruz. Önce [katkı rehberini](CONTRIBUTING.md) okuyup ilgili issue üzerinden konuşabiliriz. Küçük ve açıkça tanımlanmış işler ilk katkı için uygundur.

GitHub her değişiklikte cihaz gerektirmeyen testleri çalıştırır. Gerçek cihaz testi, o cihazı olan katkıcının bilgisayarında yapılır; model, firmware, işlem, kod sürümü ve sonuç raporlanır. Ayrıntılar: [test rehberi](docs/testing.md).

Yazılımı ücretsiz sunuyoruz. [GPLv3 lisansı](LICENSE) ticari kullanıma da izin verir; dağıtılan değişiklikler lisansın kaynak paylaşımı koşullarına uymalıdır. Katkılar gönüllüdür. Proje DJI'dan bağımsızdır.
