# Testler

<div dir="ltr">

[English](https://github.com/aytacengin/OSDSS/blob/main/docs/testing.md) · **Türkçe** · [简体中文](https://github.com/aytacengin/OSDSS/blob/main/docs/testing.zh.md) · [हिन्दी](https://github.com/aytacengin/OSDSS/blob/main/docs/testing.hi.md) · [العربية](https://github.com/aytacengin/OSDSS/blob/main/docs/testing.ar.md)

</div>

Her işin başında ve yayımlamadan önce `python tools/check_languages.py` çalıştır. Beş dil kapsamı, gezinme ve inceleme kayıtları denetlenir; anlamın eşitliği ayrıca incelenir. GitHub Actions önce dil kontrolünü, sonra paket testlerini çalıştırır.

Tam testler için `python -m pip install ".[boards,board-ui]"` kur. Push ve PR'larda Windows/Linux, Python 3.11/3.13 üzerinde kurulu paket sınanır; eksik paket verisi de yakalanabilir. Profil, tam model seçimi, bağımsız yetenek, değişmez katalog, CLI, çeviri, yerel belge, PDF/SVG, tam net ilişkileri ve ekran dışı Qt tıklamaları test edilir. Masaüstün kontrol edilmez; kalibrasyon, flash, parametre yazma veya batarya iletişimi sınanmaz.

Henüz cihaz adaptörü olmadığı için cihaz test prosedürü yok. Gelecekte PR modele özgü plan içermeli; katkıcı kendi ekipmanında çalıştırır, GitHub sunucusuna drone bağlı değildir. Raporda commit/OS/bağımlılık, model/revizyon/firmware, gerekiyorsa batarya/denetleyici, modül/işlem, ön koşul/beklenen sonuç, gerçek sonuç/zaman aşımı/belirsizlik, kanıt türü ve sınırları yazılmalıdır.

USB kaydı öncesi güncel topolojiyi keşfet; eski adres/hub kullanma. Mod değişimi adres/PID/endpoint/COM'u değiştirebilir. Kimlik destekleyici cihaz bilgisi ve fiziksel topolojiyle doğrulanır; COM adı veya genel seri tek başına yetmez. Yeniden bağlantıdan sonra kaydın hedef trafiği içerdiğini kontrol et; çalışan kayıt süreci veya PCAP başlığı başarı kanıtı değildir.

Kaydediciyi sınamak için firmware/patch işlemlerini tekrarlama; mevcut kayıt, çevrimdışı test ve uygun salt-okunur tanı kullan. Komut kabulü tamamlanma değildir. Ham kayıtlar özel veri ve paylaşım hakkı incelenmeden yayımlanmaz. Sentetik örnekler açıkça etiketlenir ve cihaz uyumluluğu kanıtlamaz.

## Komut ve API örnekleri

```bash
python -m unittest discover -s tests -v
python -m drone_service check-profiles
```
