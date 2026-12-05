# Referans arayüz ve deneysel servisler

<div dir="ltr">

[English](https://github.com/aytacengin/OSDSS/blob/main/examples/reference-ui/README.md) · **Türkçe** · [简体中文](https://github.com/aytacengin/OSDSS/blob/main/examples/reference-ui/README.zh.md) · [हिन्दी](https://github.com/aytacengin/OSDSS/blob/main/examples/reference-ui/README.hi.md) · [العربية](https://github.com/aytacengin/OSDSS/blob/main/examples/reference-ui/README.ar.md)

</div>

Python/PySide6 arayüzünde **12 arayüz dili, dört drone profili ve 11 modül grubu** vardır. Yerel profil bilgilerini okur ve artık mevcut normal servis motorunu açar. Modüllerdeki bütün işlemler henüz uygulanmış değildir.

![Gri ve turkuaz referans arayüz](preview-tr.png)

Servis paneli drone modelini, Air 2/Air 2S kamera seri numarasını okuyabilir; WM231/WM232/WM162/WA140 için parametre okuma/sayma/listeleme/yedekleme ve desteklenen sayısal parametre yazma işlemlerini, WM162 için gimbal merkezlemeyi çalıştırabilir. İşlemler deneyseldir; OSDSS içinde hiçbir model/firmware bileşimi cihaz üzerinde doğrulanmamıştır.

Deneysel klasik Joint/Linear kalibrasyonu WM231, WM232, WM162 ve WA140 için hareket onayıyla çağrılabilir. Sonuç, doğrulanmış kalibrasyon değil tamamlanmış gözlem bildirir; kalibrasyonun başarıyla bittiğini doğrulayan terminal kanıt yoktur.

WM231/WM232/WM162/WA140 için normal firmware aktarım motoru Python kaynak kodunda mevcuttur; aktarım/kurulum/sürüm sonuçları ayrıdır. 22 çevrimdışı testi cihaz doğrulaması değildir. Bu güncellemede gömülü firmware arayüzüne bağlanmamıştır.

Başlangıçta donanıma bağlanılmaz. Servis kontrollerini açıp seri veya LibUSB bağlantısını seçin, cihazları arayın ve bağlantı noktasını açıkça seçin. Parametre yazmak mevcut değer ve yazma onayı; gimbal merkezleme hareket onayı gerektirir. Her işlem mevcut CLI motorunu kullanır ve bağlantısını kapatır. Servis/protokol hata mesajları İngilizcedir.

Şema modülü yerel, tıklanabilir PCB bileşenini açar. Kontroller İngilizce/Türkçedir; diğer arayüz dillerinde İngilizce PCB kontrolleri kullanılır. Model/dil/modül seçimi, inceleme ve oturum günlüğü de çalışır.

Depoyu klonlayın veya indirin ve kök klasöründe çalıştırın; örnek Python wheel paketine dahil değildir:

```bash
python -m pip install ".[board-ui,transport]"
python examples/reference-ui/main.py --language tr
```

Varsayılan dil `tr` olur. Cihaz servis işlemlerini kapatıp örnek oturumu kullanmak için `--demo` ekleyin. Pencere ve `--language` şu dilleri destekler: `en`, `tr`, `zh`, `hi`, `ar`, `de`, `fr`, `it`, `ru`, `sw`, `th`, `zh_tw`.

Önizlemeyi aynı Qt bileşenleri ve koduyla kaydedin. Yazı tipi, işletim sistemi ve DPI küçük farklar oluşturabilir:

```bash
python examples/reference-ui/main.py --screenshot reference-ui-tr.png --language tr
```

[coder: aytacengin](https://github.com/aytacengin/OSDSS)

Kalibrasyon firmware kataloğu ve kayıt/indirme motoru mevcuttur; başlangıç kataloğu boştur. Bu güncellemede gömülü firmware yükleme akışının hazır olduğu iddia edilmez. [Kalibrasyon firmware kataloğu](../../assets/gimbal-calibration-firmware/README.tr.md).

Servis EXE’si henüz yayımlanmadı. 11 modülün tümünü kapsayan servis uygulaması için ek motorlar ve entegrasyon gereklidir.

[GPLv3](../../LICENSE) · [Qt/PySide6](https://doc.qt.io/qtforpython-6/licenses.html)
