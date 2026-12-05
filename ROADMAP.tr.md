# Yol haritası

<div dir="ltr">

[English](https://github.com/aytacengin/OSDSS/blob/main/ROADMAP.md) · **Türkçe** · [简体中文](https://github.com/aytacengin/OSDSS/blob/main/ROADMAP.zh.md) · [हिन्दी](https://github.com/aytacengin/OSDSS/blob/main/ROADMAP.hi.md) · [العربية](https://github.com/aytacengin/OSDSS/blob/main/ROADMAP.ar.md)

</div>

Bu sıra teslim tarihi vaadi değildir; destek kanıt incelemesine ve katkıcıların uygunluğuna bağlıdır.

**Tamamlanan temel:** açık depo/GPLv3; 11 servis modülü tanımı; kumandalar hariç 59 drone kod profili; çevrimdışı CLI, profil kontrolü ve testler; beş dilde belgeler, formlar ve önce çalışan dil kontrolü; ASCII kimlik; özel dosyaları dağıtmadan yerel PDF/PCB indeksleme; 12 dilde katalog etiketleri. [İlk test çalışması](https://github.com/aytacengin/OSDSS/actions/runs/47543513334) geçti. Ortak taşıma sözleşmeleri ve sentetik kimlik/yeniden bağlantı modeli hazır.

**İlk entegrasyon:** DJI Service Tool'dan tek salt-okunur bileşeni; köken, bağımlılık ve izinleriyle incele. Gerçek LibUSB/COM sürücülerini uygula; bir model ve tam firmware seç; kimlik, zaman aşımı ve yeniden bağlantıyı belgele. Tekrarlanabilir çevrimdışı test ve ayrı cihaz raporu yayımla.

**Bekleyen modüller:** standart gimbal uygulaması ve bitiş kanıtı; gelişmiş Android akışı/mod/ilerleme/iptal; modele özel fabrika giriş/çıkışı ve son kontrol; hata teşhisi ve onarım sonrası temizleme; önce parametre okuma sonra ayrı yazmalar; bağımsız Vision/ToF; önce firmware sürümü sonra özgün paket güncellemesi. NFZ/irtifa ve FCC için desteklenen ayarlar/yetkili arayüzler incelenecek. Kart/model/revizyon/format/izin eşleşmeleri, batarya/denetleyici profilleri ve salt-okunur adaptörler ile diğer uygulama mesajlarının çevirisi bekliyor.

**İlk kütüphane sürümü:** temiz kurulum, açık API ve model/firmware kapsamı, değişiklik notları, sınırlar ve kanıtlar; isteğe bağlı PCB bileşenli kaynak/kütüphane yayını. Genel arayüz ve EXE daha sonra tasarlanıp sınanacak. `0.1.0.dev0` geliştirme işaretidir, kararlı servis sürümü değildir.

PCB'de tıklama, tam net vurgusu, mantıksal çizgiler, kaynak katmanları, arama/kaydırma/yakınlaştırma hazır. Yüz/aynalama yorumu ve daha fazla format doğrulanmayı bekliyor.
