# Ana referans ve aktarım

<div dir="ltr">

[English](https://github.com/aytacengin/OSDSS/blob/main/docs/reference-migration.md) · **Türkçe** · [简体中文](https://github.com/aytacengin/OSDSS/blob/main/docs/reference-migration.zh.md) · [हिन्दी](https://github.com/aytacengin/OSDSS/blob/main/docs/reference-migration.hi.md) · [العربية](https://github.com/aytacengin/OSDSS/blob/main/docs/reference-migration.ar.md)

</div>

Ana kaynak DJI Service Tool; bağlantı/protokol, model kaydı, gimbal ve parametre düzenleyicisi içerir. OSDSS uygulamayı içe aktarıp çalıştırmaz; ad/kod metadatası ve mimari bilgi kullanır. Ana kaynaktan 57 ve Android'den 2 ek drone kodu alınmıştır. Seçili beyanlar Python AST sabitlerinden okunur; kumandalar hariçtir. Hash, kod farkları ve kart adı ipuçları [katalogdadır](../src/drone_service/reference_catalog.json); eşleşmeyenler `unmapped` kalır. Bu, bütün tarihî yedek/binary klasörlerinin denetimi değildir.

Android klasörü ve APK ayrı sürümlerdir. Tanıma, ortak kontrol akışı ve işlem sınırları incelendi; masaüstü dışlamaları ve kaynak cihaz sonuçları ayrıdır. [Ayrıntı](advanced-gimbal.tr.md). Android arayüzü, APK ve cihaz komutları aktarılmadı.

Her bileşen için kaynak/yazar, paylaşım izni/lisans, vendor binary dahil bağımlılıklar, ayrılacak arayüz/aktivasyon/hesap/ödeme bağımlılıkları, model/firmware varsayımları, çevrimdışı test ve ayrı cihaz kanıtı kaydet. Kaynak/davranış/uyumluluk incelenmeden komut uygulaması aktarılmaz; lisans atıfları korunur.

Özel PDF/PCB koleksiyonu yerinde indekslenir, depoda dağıtılmaz. Görüntüleyicinin lisansı belge paylaşım hakkı değildir. Fotoğraf, yerleşim ve elektrik şeması ayrıdır; ad/uzantı içerik veya revizyon kanıtı sayılmaz.

DJI Battery Killer örnek klasöründe EXE/DLL bulundu; kaynak/belge envanterinde kaynak kod yoktu. Davranış, desteklenen bataryalar ve yeniden dağıtım hakları belirlenmedi; kod/binary aktarılmadı. [dji-firmware-tools](https://github.com/o-gs/dji-firmware-tools) ilgili açık kaynak örnektir, ana kaynak veya bağımlılık değildir.
