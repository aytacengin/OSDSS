# Katkı rehberi

<div dir="ltr">

[English](https://github.com/aytacengin/OSDSS/blob/main/CONTRIBUTING.md) · **Türkçe** · [简体中文](https://github.com/aytacengin/OSDSS/blob/main/CONTRIBUTING.zh.md) · [हिन्दी](https://github.com/aytacengin/OSDSS/blob/main/CONTRIBUTING.hi.md) · [العربية](https://github.com/aytacengin/OSDSS/blob/main/CONTRIBUTING.ar.md)

</div>

OSDSS yalnızca DJI drone'larına odaklanır; kumandalar ve diğer markalar kapsam dışıdır. İngilizce veya Türkçe issue/PR açabilirsin.

Her değişiklikten **önce** `python tools/check_languages.py` çalıştır. Etkilenen her sayfanın beş dilini, dil bağlantılarını ve inceleme kayıtlarını birlikte güncelle; yayımlamadan önce kontrolü tekrarla. [Dil kuralını](docs/languages.tr.md) oku.

1. [README](README.tr.md) ve mevcut issue'ları incele. `good first issue` veya `help wanted` seçebilir, öneri açabilirsin.
2. Kapsamı issue'da konuş. Bakımcı onaylayana kadar görev ayrılmış sayılmaz.
3. Fork oluştur, klonla, ayrı dal aç; kurulumu yap ve `python -m unittest discover -s tests -v` çalıştır.
4. Sorunu, değişikliği, doğrulamayı ve ilgili issue'yu açıklayan PR aç. PR ana projeyi otomatik değiştirmez; bakımcı inceleyip düzeltme isteyebilir.

Modüller `src/drone_service/modules/`, model başına JSON profilleri `src/drone_service/profiles/` içindedir. İsteğe bağlı yerel PCB bileşeni var; genel uygulama arayüzü ve EXE paketlemesi henüz yok.

Her modül/işlem açıkça tanımlanmalı. Okuma ve yazma, Vision ve ToF, standart ve gelişmiş gimbal ayrı yeteneklerdir. `verified` için tam firmware sürümü ve kanıt gerekir. Benzer ad, USB PID veya başka yazılımdaki menü desteği kanıtlamaz. Kaynak beyanlarını uygulama durumundan ayır; çelişkili kodları koru, belirsiz mod ön koşulunu `unknown` bırak. Modüller ortak bağlantı/oturum altyapısını kullanmalı. Değişikliğin giderdiği davranış için uygun regresyon testi ekle. [Profiller](docs/device-profiles.tr.md), [testler](docs/testing.tr.md).

Ana referans DJI Service Tool'dur. Her seferinde anlaşılır tek bileşen aktar; kökenini, bağımlılıklarını ve paylaşım iznini belgele. Tüm uygulamayı kopyalama. Üçüncü taraf lisans ve atıflarını koru. Sentetik veya incelenip anonimleştirilmiş örnekler kullan; kimlik bilgilerini, seri numaralarını ve ilgisiz kayıtları çıkar. [Aktarım rehberi](docs/reference-migration.tr.md).

Büyük mimari değişiklikleri önceden konuş; PR'ı odaklı tut ve bilinmeyenleri belirt. İncelemede doğruluk, kanıt, lisans ve belgeler değerlendirilir; yanıt süresi taahhüdü yoktur. Kendi katkını sunmak, GPLv3 kapsamında paylaşmayı kabul etmendir; mülkiyeti devretmez. Paylaşma hakkın olmayan kodu gönderme.
