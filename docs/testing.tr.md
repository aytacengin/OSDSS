# Testler

<div dir="ltr">

[English](https://github.com/aytacengin/OSDSS/blob/main/docs/testing.md) · **Türkçe** · [简体中文](https://github.com/aytacengin/OSDSS/blob/main/docs/testing.zh.md) · [हिन्दी](https://github.com/aytacengin/OSDSS/blob/main/docs/testing.hi.md) · [العربية](https://github.com/aytacengin/OSDSS/blob/main/docs/testing.ar.md)

</div>

Her işin başında ve yayımlamadan önce `python tools/check_languages.py` çalıştır. Beş dil kapsamı, gezinme ve inceleme kayıtları denetlenir; anlamın eşitliği ayrıca incelenir. GitHub Actions önce dil kontrolünü, sonra paket testlerini çalıştırır.

Tam testler için `python -m pip install ".[boards,board-ui,transport]"` kur. Push ve PR'larda Windows/Linux, Python 3.11/3.13 üzerinde kurulu paket sınanır; eksik paket verisi de yakalanabilir. Profil, tam model seçimi, bağımsız yetenek, değişmez katalog, CLI, çeviri, yerel belge, PDF/SVG, PCB net ilişkileri ve ekran dışı Qt tıklamaları test edilir. Normal seri/LibUSB adaptörleri, model kontrolü, kamera okuma, parametre metadatası/yazma yanıtı/geri okuma ve gimbal merkezleme durumları da simüle bağlantılarla sınanır. Drone çalıştırılmaz ve masaüstün kontrol edilmez. Başarılı testler cihaz uyumluluğunu kanıtlamaz; bu normal servisler firmware flash ve batarya iletişimini uygulamaz.

[Normal servis rehberi](normal-services.tr.md), uygulanan deneysel giriş noktalarını açıklar. Parametre CLI erişimi WM231, WM232, WM162 ve WA140 ile; gimbal merkezleme WM162 kaynak test bağlamıyla sınırlıdır. OSDSS içinde hiçbir model/firmware bileşimi cihaz üzerinde doğrulanmış değildir. Tam 10016 onarımı, genel arayüz/EXE, flash ve batarya akışları henüz uygulanmadı; gelişmiş kalibrasyonun ayrı deneysel relay girişi vardır. Cihaz testi için ayrıca modele/firmware'e özgü plan ve uygun ekipman gerekir; katkıcı yerelde çalıştırır, GitHub test sunucusunda değil. Ön koşulları kaydet ve gerçek sonucu doğrula; zaman aşımını veya belirsizliği olduğu gibi bildir. Raporda commit/OS/bağımlılık, model/revizyon/firmware, gerekiyorsa batarya/denetleyici, modül/işlem, ön koşul/beklenen sonuç, gerçek sonuç/zaman aşımı/belirsizlik, kanıt türü ve sınırları yazılmalıdır.

USB kaydı öncesi güncel topolojiyi keşfet; eski adres/hub kullanma. Mod değişimi adres/PID/endpoint/COM'u değiştirebilir. Kimlik destekleyici cihaz bilgisi ve fiziksel topolojiyle doğrulanır; COM adı veya genel seri tek başına yetmez. Yeniden bağlantıdan sonra kaydın hedef trafiği içerdiğini kontrol et; çalışan kayıt süreci veya PCAP başlığı başarı kanıtı değildir.

Kaydediciyi sınamak için firmware/patch işlemlerini tekrarlama; mevcut kayıt, çevrimdışı test ve uygun salt-okunur tanı kullan. Komut kabulü tamamlanma değildir. Ham kayıtlar özel veri ve paylaşım hakkı incelenmeden yayımlanmaz. Sentetik örnekler açıkça etiketlenir ve cihaz uyumluluğu kanıtlamaz.

## Komut ve API örnekleri

```bash
python -m unittest discover -s tests -v
python -m drone_service check-profiles
```

Deneysel gelişmiş kalibrasyon, Android kaynağından aktarılan motoru ve kumandada mevcut `127.0.0.1:40007` relay servisini kullanır. CLI deneme profilleri WM231, WM232, WM162 ve WA140'tır; donanım desteği iddiası değildir. Fiziksel konum yönergeleri olaylarla iletilir. İptal, cihazın durduğunu onaylamadan izlemeyi bırakır; cihaz tarafı `cancel` planlanmış durumdadır. OSDSS içinde hiçbir model/firmware bileşimi donanımda doğrulanmamıştır. [Gelişmiş kalibrasyon rehberi](advanced-gimbal.tr.md).
