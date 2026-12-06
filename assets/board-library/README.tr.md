# Kart şeması kütüphanesi

<div dir="ltr">

[English](https://github.com/aytacengin/OSDSS/blob/main/assets/board-library/README.md) · **Türkçe** · [简体中文](https://github.com/aytacengin/OSDSS/blob/main/assets/board-library/README.zh.md) · [हिन्दी](https://github.com/aytacengin/OSDSS/blob/main/assets/board-library/README.hi.md) · [العربية](https://github.com/aytacengin/OSDSS/blob/main/assets/board-library/README.ar.md)

</div>

Sağlanan koleksiyon **değiştirilmemiş 48 dosya içerir: 29 PCB ve 19 PDF, toplam 82.277.594 bayt**. Dosyaların tamamı gerçek okuyucuyla okundu. Özgün klasör etiketleri ve dosya başına SHA-256 değerleri [manifest.json](manifest.json) içinde korunur.

PCB modülünü açın, model seçin; ardından PCB veya PDF sekmesinden dosya seçin. Bağlı profille tek bir koleksiyon eşleşmiyorsa başlangıçta model seçimi boş, PCB sekmesindeki dosya listesi de boştur. Bağlı profil tam bir koleksiyonla ilişkiliyse o koleksiyon önceden seçilebilir. Sonraki cihaz algılama güncellemeleri kullanıcının seçimini değiştirmez.

Model listesi, `DJI 4P IMU` gibi profil atanmamış koleksiyonlar dahil manifestteki tüm `model_label` değerlerini içerir. Liste model ve belge türüne birlikte göre süzülür. Seçilen türde dosya yoksa boş liste açıklaması gösterilir; model veya sekme değişince önceki belge temizlenir, otomatik dosya açılmaz.

Gerekirse kütüphaneden seçim yapmadan yerel PCB/PDF açabilirsiniz: uygun sekme seçilir ve kaynak Yerel dosya olarak gösterilir. PDF sayfalarında önceki/sonraki kontrolleri korunur. Kütüphane kontrolleri 12 dildedir; alttaki PCB bileşeni kontrolleri İngilizce/Türkçe kalır.

Model seçimi yalnız belge filtresidir; fiziksel servis profilini değiştirmez. Klasör adları doğrulanmış cihaz modeli veya kart revizyonunu değil, kaynak koleksiyonunu belirtir. Profil ilişkileri açık klasör adı eşlemeleridir; çizimi yorumlamadan önce kart revizyonunu kontrol edin.

PCB/PDF dosyaları depoya ve kaynak ZIP’ine dahildir. Tek dosyalara erişmek için aşağıdaki koleksiyon klasörlerini açın. Harici görüntüleyici EXE’si eklenmez; FlexBV gerekmez.

| Koleksiyon | PCB | PDF |
| --- | --- | --- |
| [DJI 4P IMU](https://github.com/aytacengin/OSDSS/tree/main/assets/board-library/DJI%204P%20IMU) | 1 | 1 |
| [DJI Mavic Air2](https://github.com/aytacengin/OSDSS/tree/main/assets/board-library/DJI%20Mavic%20Air2) | 8 | 2 |
| [DJI Mavic Air2S](https://github.com/aytacengin/OSDSS/tree/main/assets/board-library/DJI%20Mavic%20Air2S) | 2 | 1 |
| [DJI Mavic Air3](https://github.com/aytacengin/OSDSS/tree/main/assets/board-library/DJI%20Mavic%20Air3) | 0 | 1 |
| [DJI Mavic Pro](https://github.com/aytacengin/OSDSS/tree/main/assets/board-library/DJI%20Mavic%20Pro) | 2 | 1 |
| [DJI Mavic2](https://github.com/aytacengin/OSDSS/tree/main/assets/board-library/DJI%20Mavic2) | 2 | 1 |
| [DJI Mavic3](https://github.com/aytacengin/OSDSS/tree/main/assets/board-library/DJI%20Mavic3) | 5 | 4 |
| [DJI Mavic3 Pro](https://github.com/aytacengin/OSDSS/tree/main/assets/board-library/DJI%20Mavic3%20Pro) | 1 | 1 |
| [DJI Mini1](https://github.com/aytacengin/OSDSS/tree/main/assets/board-library/DJI%20Mini1) | 1 | 3 |
| [DJI Mini2](https://github.com/aytacengin/OSDSS/tree/main/assets/board-library/DJI%20Mini2) | 1 | 1 |
| [DJI Mini3](https://github.com/aytacengin/OSDSS/tree/main/assets/board-library/DJI%20Mini3) | 1 | 1 |
| [DJI Mini3 Pro](https://github.com/aytacengin/OSDSS/tree/main/assets/board-library/DJI%20Mini3%20Pro) | 1 | 1 |
| [DJI Mini4 Pro](https://github.com/aytacengin/OSDSS/tree/main/assets/board-library/DJI%20Mini4%20Pro) | 4 | 1 |

[PCB/PDF](../../docs/board-documents.tr.md) · [BoardWidget](../../docs/pcb-widget.tr.md)
