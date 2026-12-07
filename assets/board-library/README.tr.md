# Kart şeması kütüphanesi

<div dir="ltr">

[English](https://github.com/aytacengin/OSDSS/blob/main/assets/board-library/README.md) · **Türkçe** · [简体中文](https://github.com/aytacengin/OSDSS/blob/main/assets/board-library/README.zh.md) · [हिन्दी](https://github.com/aytacengin/OSDSS/blob/main/assets/board-library/README.hi.md) · [العربية](https://github.com/aytacengin/OSDSS/blob/main/assets/board-library/README.ar.md)

</div>

Üç Phantom 3 Professional KiCad çizimi merkez ESC kartını, uçuş kontrolcüsünü ve gimbal üst kartını kapsar. Bir hattı incelemek için bileşene veya lehim pedine tıklayın. [Kaynak](https://github.com/o-gs/dji-hardware-schematics/tree/902279deb1b3cce274eb6b09b6e64cebd5117484)

Sağlanan koleksiyon **51 değişmemiş dosya içerir: 32 PCB ve 19 PDF, toplam 85.100.331 bayt**. Dosyaların 51’i de gerçek ayrıştırıcıyla okundu. Özgün klasör yolları ve dosya başına SHA-256 değerleri [manifest.json](manifest.json) içinde korunur.

PCB modülünü açın, model seçin; ardından PCB veya PDF sekmesinden dosya seçin. Bağlı profille tek bir koleksiyon eşleşmiyorsa başlangıçta model seçimi boş, PCB sekmesindeki dosya listesi de boştur. Bağlı profil tam bir koleksiyonla ilişkiliyse o koleksiyon önceden seçilebilir. Sonraki cihaz algılama güncellemeleri kullanıcının seçimini değiştirmez.

Model listesi, manifestteki tüm `model_label` değerlerinden okunabilir cihaz adlarını kullanır; özgün klasör yolları değişmez. Liste model ve belge türüne birlikte göre süzülür. Seçilen türde dosya yoksa boş liste açıklaması gösterilir; model veya sekme değişince önceki belge temizlenir, otomatik dosya açılmaz.

Gerekirse kütüphaneden seçim yapmadan yerel PCB/PDF açabilirsiniz: uygun sekme seçilir ve kaynak Yerel dosya olarak gösterilir. PDF sayfalarında önceki/sonraki kontrolleri korunur. Kütüphane kontrolleri 12 dildedir; alttaki PCB bileşeni kontrolleri İngilizce/Türkçe kalır.

Uygulamanın PCB modülünde dosya başarıyla açılınca belgeye daha fazla alan bırakmak için dosya listesi gizlenir. Dosyalar düğmesi listeyi gösterir/gizler; model veya PCB/PDF sekmesi değişince liste tekrar görünür. Geniş görünüm, ana üst çubuğu, servis menüsünü ve genel başlığı gizler. Kartın model/tür kontrolleri, Dosyalar ve Normal görünüm düğmeleri ile coder alt bağlantısı görünür kalır; Normal görünüm olağan yerleşime döndürür. PCB tuvali açık gri zemin ve kontrastlı bileşen, pin ve bağlantı vurguları kullanır.

Model seçimi yalnız belge filtresidir; fiziksel servis profilini değiştirmez. Görüntüleme adları okunabilir drone model adlarıdır; kaynak klasör adları ve model tanımlamasının dayanağı manifestte korunur. Çizimi yorumlamadan önce kart revizyonunu kontrol edin.

Proje sahibi, özgün `DJI 4P IMU` PCB/PDF çiftini **DJI Phantom 4 Pro — IMU (P02073.05)** olarak tanımladı. Manifestte `source_model_label`, `model_basis: maintainer_identified`, `board_code: P02073.05` ve belge filtreleme için `phantom-4-professional` ilişkisi kaydedilir. Özgün yollar, dosya adları ve SHA-256 değerleri değişmedi.

PCB/PDF dosyaları depoya ve kaynak ZIP’ine dahildir. Tek dosyalara erişmek için aşağıdaki koleksiyon klasörlerini açın. Harici görüntüleyici EXE’si eklenmez; FlexBV gerekmez.

| Koleksiyon | PCB | PDF |
| --- | --- | --- |
| [DJI Phantom 4 Pro — IMU (P02073.05)](https://github.com/aytacengin/OSDSS/tree/main/assets/board-library/DJI%204P%20IMU) | 1 | 1 |
| [DJI Air 2](https://github.com/aytacengin/OSDSS/tree/main/assets/board-library/DJI%20Mavic%20Air2) | 8 | 2 |
| [DJI Air 2S](https://github.com/aytacengin/OSDSS/tree/main/assets/board-library/DJI%20Mavic%20Air2S) | 2 | 1 |
| [DJI Air 3](https://github.com/aytacengin/OSDSS/tree/main/assets/board-library/DJI%20Mavic%20Air3) | 0 | 1 |
| [DJI Mavic Pro](https://github.com/aytacengin/OSDSS/tree/main/assets/board-library/DJI%20Mavic%20Pro) | 2 | 1 |
| [DJI Mavic 2](https://github.com/aytacengin/OSDSS/tree/main/assets/board-library/DJI%20Mavic2) | 2 | 1 |
| [DJI Mavic 3](https://github.com/aytacengin/OSDSS/tree/main/assets/board-library/DJI%20Mavic3) | 5 | 4 |
| [DJI Mavic 3 Pro](https://github.com/aytacengin/OSDSS/tree/main/assets/board-library/DJI%20Mavic3%20Pro) | 1 | 1 |
| [DJI Mavic Mini](https://github.com/aytacengin/OSDSS/tree/main/assets/board-library/DJI%20Mini1) | 1 | 3 |
| [DJI Mini 2](https://github.com/aytacengin/OSDSS/tree/main/assets/board-library/DJI%20Mini2) | 1 | 1 |
| [DJI Mini 3](https://github.com/aytacengin/OSDSS/tree/main/assets/board-library/DJI%20Mini3) | 1 | 1 |
| [DJI Mini 3 Pro](https://github.com/aytacengin/OSDSS/tree/main/assets/board-library/DJI%20Mini3%20Pro) | 1 | 1 |
| [DJI Mini 4 Pro](https://github.com/aytacengin/OSDSS/tree/main/assets/board-library/DJI%20Mini4%20Pro) | 4 | 1 |

[PCB/PDF](../../docs/board-documents.tr.md) · [BoardWidget](../../docs/pcb-widget.tr.md)
