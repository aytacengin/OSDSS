# Diller ve her güncellemenin ilk kontrolü

<div dir="ltr">

[English](https://github.com/aytacengin/OSDSS/blob/main/docs/languages.md) · **Türkçe** · [简体中文](https://github.com/aytacengin/OSDSS/blob/main/docs/languages.zh.md) · [हिन्दी](https://github.com/aytacengin/OSDSS/blob/main/docs/languages.hi.md) · [العربية](https://github.com/aytacengin/OSDSS/blob/main/docs/languages.ar.md)

</div>

Karşılama, teknik rehberler, model listesi, katkı/destek/güvenlik, yol haritası, değişiklikler, PR şablonları ve proje kuralları dahil her belge ve issue formu İngilizce, Türkçe, Basitleştirilmiş Çince, Hintçe ve Arapça sunulur. Üstteki seçim aynı sayfa veya formun çevirisini açar.

1. Düzenleme öncesinde `python tools/check_languages.py` çalıştır; mevcut eksik/eski çeviriyi yayımdan önce düzelt.
2. Etkilenen İngilizce kaynağı ve dört çeviriyi aynı değişiklikte güncelle; davranış, sayılar, örnekler, ön koşullar ve sınırlar eşdeğer olsun. Formları da birlikte güncelle.
3. Yeni aileyi beş yoluyla `docs/translation-status.json` içine ekle; dil satırı üstte, ilgili belge bağlantıları aynı dilde olsun.
4. Metinleri inceleyince her aile için `python tools/record_translation_review.py PAGE_ID` çalıştır; form için `form:FORM_ID`. Bu yalnız hash kaydıdır, çeviri veya anlam doğrulaması yapmaz; eksik çeviriyi gizlemek için kullanılmaz.
5. Dil kontrolünü ve ilgili testleri tekrarla. GitHub Actions paket testlerinden önce bunu çalıştırır; her yayımda geçmelidir.

Kontrol eksik dosya, gezinme, bozuk belge bağlantısı ve incelemeden sonra değişen metni yakalar; çeviri kalitesi/anlamı insan incelemesi ister. Topluluk dil düzeltmelerine açıktır.

Referans arayüz ve katalog etiketleri 12 dildedir: `en`, `tr`, `zh`, `hi`, `ar`, `de`, `fr`, `it`, `ru`, `sw`, `th`, `zh_tw`. GitHub belgeleri/formları beş dildedir; mevcut PCB kontrolleri İngilizce/Türkçedir. CLI yardımı İngilizcedir; teknik günlükler kaynak dilini korur. Varsayılan masaüstü arayüzü kullanılabilir tüm COM ve USB/LibUSB bağlantılarını listeler. Listeleme veya yenileme yalnız keşif yapar; model ya da firmware sorgusu göndermez. Tam bağlantıyı seçip **Bağlan** dediğinizde yalnız o cihazın model ve firmware bilgisi sorgulanır, kimliği 59 profillik katalogla eşleştirilir. Seçili bağlantı koparsa veya bulunamazsa başka cihaza geçilmez. Bir bağlantının listelenmesi cihaz desteğini kanıtlamaz; seçilmesi fiziksel kimliğini veya uzak kaynağını doğrulamaz, yazma ya da hareket izni vermez. `--demo` dört çevrimdışı örnekle çalışır; görüntü/self-check kipleri donanımı sorgulamaz. [Arayüz rehberi](../examples/reference-ui/README.tr.md).

Modül/işlem kimlikleri, model kodları, durum değerleri, komutlar ve dosya adları değişmez; betikler çevrilmiş etiketi değil sabit anahtarı kullanır. Özgün lisans korunur; Arapça metin sağdan sola, komutlar soldan sağa olabilir. On iki katalog aynı anahtarlara sahip olmalı, dil değişimi cihaz iletişimini etkilememeli.

## Komut ve API örnekleri

```bash
python tools/check_languages.py
python -m drone_service --language tr modules
python -m drone_service --language fr profile mini-3-pro
```
