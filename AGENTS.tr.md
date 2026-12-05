# Proje çalışma kuralları

<div dir="ltr">

[English](https://github.com/aytacengin/OSDSS/blob/main/AGENTS.md) · **Türkçe** · [简体中文](https://github.com/aytacengin/OSDSS/blob/main/AGENTS.zh.md) · [हिन्दी](https://github.com/aytacengin/OSDSS/blob/main/AGENTS.hi.md) · [العربية](https://github.com/aytacengin/OSDSS/blob/main/AGENTS.ar.md)

</div>

Kullanıcının en yüksek önceliği dil tutarlılığıdır. Her işe başlamadan `docs/languages.md` oku ve `python tools/check_languages.py` çalıştır. Eksik/eski çevirileri yayımdan önce iş kapsamında düzelt.


Beş metni inceledikten sonra `python tools/record_translation_review.py PAGE_ID` ile hash kayıtlarını güncelle; bu çeviri yapmaz. Eski içeriği saklamak için hash yenileme. Dil kontrolünü ve uygun testleri commit/yayım öncesinde tekrarla; kalan eksikleri dürüstçe bildir.

API kimliklerini, model kodlarını, çalıştırılabilir komutları ve özgün lisans metinlerini koru. Belgeler beş, katalog etiketleri on iki, PCB kontrolleri iki dilde; daha geniş uygulama dili veya cihaz desteği iddia etme. DJI drone kapsamı geçerli; yerel PCB bileşeni var, genel arayüz/EXE/cihaz adaptörleri gelecekte. Başka katkıcıların işini gereksiz değiştirme.
