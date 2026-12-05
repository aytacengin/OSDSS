# Bağlantı, cihaz oturumu ve fabrika modu

<div dir="ltr">

[English](https://github.com/aytacengin/OSDSS/blob/main/docs/transport-and-modes.md) · **Türkçe** · [简体中文](https://github.com/aytacengin/OSDSS/blob/main/docs/transport-and-modes.zh.md) · [हिन्दी](https://github.com/aytacengin/OSDSS/blob/main/docs/transport-and-modes.hi.md) · [العربية](https://github.com/aytacengin/OSDSS/blob/main/docs/transport-and-modes.ar.md)

</div>

LibUSB ve COM bağlantısını her modüle ayrı yazmıyoruz. Ortak bağlantı altyapısını kullanıyoruz; fabrika modu ise her drone profilinde ayrı tanımlanan bir servis modülü.

| Katman | Görevi | Bugünkü durum |
| --- | --- | --- |
| `transport.py` | LibUSB ve seri/COM sürücülerinin ortak keşif, okuma, yazma ve kapatma sözleşmesi | Arayüz tanımları hazır; gerçek sürücüler henüz taşınmadı |
| Protokol adaptörü | Modele uygun mesajları oluşturmak ve yanıtları çözmek | Planlandı |
| `device_session.py` | Fiziksel cihazı, bağlantı ve mod gözlemlerini takip etmek | Çevrimdışı durum modeli ve sentetik testler çalışıyor |
| `device_modes` | Mod sorgulama, fabrika moduna giriş, normal moda dönüş | Profil tanımları hazır; cihaz komutları uygulanmadı |
| Servis modülleri | Gimbal, parametre, Vision ve batarya işlemleri | Cihaza özel uygulamalar geliştirilecek |

## İşlem sırası

1. Tam drone profili seçilir; benzer model adına otomatik geçiş yapılmaz.
2. Mevcut USB/COM uçları yeniden keşfedilir.
3. Model, doğrulanabilir cihaz kimliği ve fiziksel USB topolojisi birlikte değerlendirilir.
4. İşlemin uygulanmış olup olmadığı, firmware kapsamı ve gerekli cihaz modu kontrol edilir.
5. Gerekiyorsa modele özel mod işlemi çalıştırılır ve eski bağlantı bilgisi geçersiz kılınır.
6. Geri gelen cihaz yeni adres/COM bilgisiyle tanımlanır; aynı fiziksel cihaz ve beklenen mod doğrulanır.
7. Servis modülü ortak oturum üzerinden çalışır. Bağlantı kurulması veya komut kabulü işlem tamamlanması sayılmaz.
8. Sonuç ve son bilinen mod raporlanır. Normal moda dönüş doğrulanmadan başarılı dönüş bildirilmez.

Bu sıra mimari sözleşmedir; şu an cihazda çalışan otomasyon değildir. `DeviceSession` bu ayrımları sentetik gözlemlerle sınar. Gerçek sürücü ve işlem adaptörleri ayrıca uygulanacaktır.

Yeniden başlatmada USB adresi, PID, arayüz, uç noktalar ve COM adı değişebilir. Aynı COM adına farklı cihaz bağlanabilir. Kimlik eksik veya eşleşme belirsizse eski adresle devam edilmez.

`required_mode` her işlemin ön koşuludur. `unknown`, henüz belirlenmedi demektir. Gelişmiş kalibrasyona, ayrı 40021 onarım akışının fabrika modu şartını otomatik taşımıyoruz.
