# DJI drone modelleri ve kalibrasyon durumu

<div dir="ltr">

[English](https://github.com/aytacengin/OSDSS/blob/main/docs/model-matrix.md) · **Türkçe** · [简体中文](https://github.com/aytacengin/OSDSS/blob/main/docs/model-matrix.zh.md) · [हिन्दी](https://github.com/aytacengin/OSDSS/blob/main/docs/model-matrix.hi.md) · [العربية](https://github.com/aytacengin/OSDSS/blob/main/docs/model-matrix.ar.md)

</div>

OSDSS, `01.00.1000` sürümü yüklü DJI Spark’ın (WM100A) seri numarasını ve firmware sürümünü COM üzerinden okudu. Gimbal, Eksen adımını 13 saniyede, Doğrusal adımını 27 saniyede tamamladığını bildirdi. Standart Gimbal Kalibrasyonu kartına bir kez bastığınızda iki adım sırayla çalışır. İlerleme yüzde olarak görünür. Cihaz işlemin tamamlandığını bildirdiğinde Bitti düğmesiyle pencereyi kapatabilirsiniz.

Bağlı drone için açılan gimbal menüsünün ilk kartı Standart Gimbal Kalibrasyonu veya Gelişmiş Gimbal Kalibrasyonu işlemini başlatır. Altındaki hata kartları modele göre değişir. 40021, Spark, Mavic Pro ve Mavic Air hariç katalogdaki tüm drone modellerinde görünür. 40011 (Spark hariç), standart kalibrasyon kullanan modellerde görünür. 10016 / 10017 kamera kartı şu 15 modelde görünür — Mavic Air 2, Air 2S, Mini 3 Pro, Mini 4 Pro, Mini 5 Pro, Mavic 4 Pro, Air 3, Air 3S, Flip, Neo, Neo 2, Avata 2, Avata 360, Lito 1, Lito X1.

[English](model-matrix.tr.md)

**60 drone kod kaydı bulunuyor. Kapsam yalnızca DJI drone'larıdır; kumandalar dahil değildir.** Adlar ve kodlar verdiğiniz kaynaklardan alınmıştır. Eski/alternatif kodlar ve Mini 4K için kaynaklar arasındaki kod farkı ayrı tutulur.

**Android kalibrasyonu ile masaüstü DevTool yöntemi artık ayrı sütunlarda.** Önceki tek gelişmiş kalibrasyon sütunu yalnızca masaüstü kaydını gösteriyordu; Android yöntemini açıklamıyordu.

Tablodaki ifadeler:

- **Tanınıyor; ortak işlem:** Android kodu modeli tanıyor ve ortak kalibrasyon akışını kullanıyor. Modele özel uyumluluk kontrol listesi bulunmuyor; yanıt veren tanınmamış bir modelle de devam edebiliyor. Bu, kodda işlem bulunduğunu gösterir; başarılı cihaz denemesi anlamına gelmez.
- **Listede yok:** bu kod Android'in model tanıma listesinde yok. “Desteklenmiyor” anlamına gelmez.
- **Açık: DevMode / Joint Coarse:** masaüstü kaynakta ilgili yöntem açık. Toplu varsayılan kural, her modelde başarılı deneme yapıldığı anlamına gelmez.
- **Kapalı: DevTool:** masaüstü uygulama bu yöntemi engelliyor. Android yöntemi hakkında karar vermiyor.
- **Kayıt yok / Eşleştirme yok:** incelenen kaynakta bu koda ait eşleştirme bulunamadı.

Gelişmiş kalibrasyon kılavuzda listelenen 18 modelde kullanılabilir. `127.0.0.1:40007` adresindeki yerel kumanda bağlantısını açın ve konum yönergelerini izleyin. Spark klasik kalibrasyonu kullanır. [Gelişmiş kalibrasyon rehberi](advanced-gimbal.tr.md).

## Kaynakta kayıtlı cihaz denemeleri

| Model | Kaynakta yazan sonuç | Anlamı |
| --- | --- | --- |
| Mavic 3 Enterprise (`WM265E`) | 03.09.2026 tarihinde başarılı Joint Coarse onarımı bildiriliyor | Kaynakta canlı cihaz başarısı kaydı var. Burada tam firmware sürümü ve incelenmiş test kaydı yok; OSDSS desteği henüz doğrulanmadı. |
| Lito X1 (`WA151`) | 04.09.2026 tarihinde başarısız kalibrasyon; yaw merkezlenmemiş | Kaynakta yöntem açık olsa da kayıtlı deneme başarısız. Bütün firmware'lerin veya Android yönteminin desteklenmediği anlamına gelmez. |

## Model listesi

Fabrika modu ve firmware sütunları da ana referansın durumudur. “USB yolu kapalı”, yalnızca o kaynaktaki USB üzerinden firmware yükleme yöntemini belirtir.

| Drone / profil | Kod | Android gelişmiş kalibrasyon | Masaüstü gelişmiş kalibrasyon | Fabrika modu | Firmware yükleme |
| --- | --- | --- | --- | --- | --- |
| [DJI Agras MG-1](../src/drone_service/profiles/agras-mg-1.json) | `MG1` | Listede yok | Açık: DevMode | Kaynakta açık | Eşleştirme yok |
| [DJI Agras MG-1S](../src/drone_service/profiles/agras-mg-1s.json) | `MG1S` | Listede yok | Açık: DevMode | Kaynakta açık | Eşleştirme yok |
| [DJI Air 2](../src/drone_service/profiles/mavic-air-2.json) | `WM231` | Tanınıyor; ortak işlem | Kapalı: DevTool | Kaynakta kapalı | Yöntem tanımlı |
| [DJI Air 2S](../src/drone_service/profiles/air-2s.json) | `WM232` | Tanınıyor; ortak işlem | Kapalı: DevTool | Kaynakta kapalı | Yöntem tanımlı |
| [DJI Air 3](../src/drone_service/profiles/air-3.json) | `WA233` | Tanınıyor; ortak işlem | Açık: DevMode | Kaynakta açık | Yöntem tanımlı |
| [DJI Air 3S](../src/drone_service/profiles/air-3s.json) | `WA234` | Tanınıyor; ortak işlem | Açık: DevMode | Kaynakta açık | Yöntem tanımlı |
| [DJI Avata](../src/drone_service/profiles/avata.json) | `WM169` | Listede yok | Açık: DevMode | Kaynakta açık | Yöntem tanımlı |
| [DJI Avata 2](../src/drone_service/profiles/avata-2.json) | `WA520` | Listede yok | Açık: DevMode | Kaynakta açık | Yöntem tanımlı |
| [DJI Avata 360](../src/drone_service/profiles/avata-360.json) | `WA530` | Tanınıyor; ortak işlem | Açık: DevMode | Kaynakta açık | Eşleştirme yok |
| [DJI FPV](../src/drone_service/profiles/fpv.json) | `WM170` | Listede yok | Açık: DevMode | Kaynakta açık | Yöntem tanımlı |
| [DJI Flip](../src/drone_service/profiles/flip.json) | `WA141` | Tanınıyor; ortak işlem | Açık: DevMode | Kaynakta açık | Yöntem tanımlı |
| [DJI Inspire 1](../src/drone_service/profiles/inspire-1.json) | `WM600` | Listede yok | Açık: DevMode | Kaynakta açık | Eşleştirme yok |
| [DJI Inspire 1 Pro](../src/drone_service/profiles/inspire-1-pro.json) | `WM610` | Listede yok | Açık: DevMode | Kaynakta açık | Eşleştirme yok |
| [DJI Inspire 2](../src/drone_service/profiles/inspire-2.json) | `WM620` | Listede yok | Açık: DevMode | Kaynakta açık | Yöntem tanımlı |
| [DJI Inspire 3](../src/drone_service/profiles/inspire-3.json) | `WM630` | Listede yok | Açık: DevMode | Kaynakta açık | Yöntem tanımlı |
| [DJI Lito 1](../src/drone_service/profiles/lito-1.json) | `WA152` | Tanınıyor; ortak işlem | Kayıt yok | Proje notlarında destekleniyor | Eşleştirme yok |
| [DJI Lito X1](../src/drone_service/profiles/lito-x1.json) | `WA151` | Tanınıyor; ortak işlem | Açık: DevMode | Kaynakta açık | Eşleştirme yok |
| [DJI Matrice 100](../src/drone_service/profiles/matrice-100.json) | `MAT100` | Listede yok | Açık: DevMode | Kaynakta açık | Eşleştirme yok |
| [DJI Matrice 200](../src/drone_service/profiles/matrice-200.json) | `MAT200` | Listede yok | Açık: DevMode | Kaynakta açık | Eşleştirme yok |
| [DJI Matrice 4T](../src/drone_service/profiles/matrice-4t.json) | `WA345T` | — | — | Proje notlarında destekleniyor | — |
| [DJI Matrice 600](../src/drone_service/profiles/matrice-600.json) | `MAT600` | Listede yok | Açık: DevMode | Kaynakta açık | Eşleştirme yok |
| [DJI Mavic 2](../src/drone_service/profiles/mavic-2.json) | `WM240` | Listede yok | Kapalı: DevTool | Kaynakta kapalı | Yöntem tanımlı |
| [DJI Mavic 2 Enterprise](../src/drone_service/profiles/mavic-2-enterprise.json) | `WM245` | Listede yok | Kapalı: DevTool | Kaynakta kapalı | Yöntem tanımlı |
| [DJI Mavic 2 Enterprise (RTK)](../src/drone_service/profiles/mavic-2-enterprise-rtk.json) | `WM247` | Listede yok | Kapalı: DevTool | Kaynakta kapalı | Yöntem tanımlı |
| [DJI Mavic 2 Enterprise Dual](../src/drone_service/profiles/mavic-2-enterprise-dual.json) | `WM246` | Listede yok | Kapalı: DevTool | Kaynakta kapalı | Yöntem tanımlı |
| [DJI Mavic 3](../src/drone_service/profiles/mavic-3.json) | `WM260` | Tanınıyor; ortak işlem | Açık: Joint Coarse | Kaynakta açık | Yöntem tanımlı |
| [DJI Mavic 3 Classic](../src/drone_service/profiles/mavic-3-classic.json) | `WM2605` | Tanınıyor; ortak işlem | Açık: Joint Coarse | Kaynakta açık | Yöntem tanımlı |
| [DJI Mavic 3 Enterprise](../src/drone_service/profiles/mavic-3-enterprise.json) | `WM265E` | Listede yok | Açık: Joint Coarse | Kaynakta açık | Yöntem tanımlı |
| [DJI Mavic 3 Multispectral](../src/drone_service/profiles/mavic-3-multispectral.json) | `WM265M` | Listede yok | Açık: Joint Coarse | Kaynakta açık | Yöntem tanımlı |
| [DJI Mavic 3 Pro](../src/drone_service/profiles/mavic-3-pro.json) | `WM261` | Tanınıyor; ortak işlem | Açık: Joint Coarse | Kaynakta açık | Yöntem tanımlı |
| [DJI Mavic 3 Thermal](../src/drone_service/profiles/mavic-3-thermal.json) | `WM265T` | Listede yok | Açık: Joint Coarse | Kaynakta açık | Yöntem tanımlı |
| [DJI Mavic 4 Pro](../src/drone_service/profiles/mavic-4-pro.json) | `WA341` | Tanınıyor; ortak işlem | Açık: DevMode | Kaynakta açık | Yöntem tanımlı |
| [DJI Mavic Air](../src/drone_service/profiles/mavic-air.json) | `WM230` | Listede yok | Kapalı: DevTool | Kaynakta kapalı | Yöntem tanımlı |
| [DJI Mavic Mini](../src/drone_service/profiles/mavic-mini.json) | `WM160` | Tanınıyor; ortak işlem | Açık: DevMode | Kaynakta kapalı | Yöntem tanımlı |
| [DJI Mavic Pro](../src/drone_service/profiles/mavic-pro.json) | `WM220` | Listede yok | Kapalı: DevTool | Kaynakta kapalı | Yöntem tanımlı |
| [DJI Mini 2](../src/drone_service/profiles/mini-2.json) | `WM161` | Tanınıyor; ortak işlem | Açık: DevMode | Kaynakta kapalı | Yöntem tanımlı |
| [DJI Mini 2 SE](../src/drone_service/profiles/mini-2-se.json) | `WM1615` | Tanınıyor; ortak işlem | Açık: DevMode | Kaynakta kapalı | Yöntem tanımlı |
| [DJI Mini 3](../src/drone_service/profiles/mini-3.json) | `WM163` | Tanınıyor; ortak işlem | Açık: DevMode | Kaynakta açık | Yöntem tanımlı |
| [DJI Mini 3 Pro](../src/drone_service/profiles/mini-3-pro.json) | `WM162` | Tanınıyor; ortak işlem | Kapalı: DevTool | Kaynakta açık | Yöntem tanımlı |
| [DJI Mini 4 Pro](../src/drone_service/profiles/mini-4-pro.json) | `WA140` | Tanınıyor; ortak işlem | Açık: DevMode | Kaynakta açık | Yöntem tanımlı |
| [DJI Mini 4K](../src/drone_service/profiles/mini-4k.json) | `WA1617` | Listede yok | Açık: DevMode | Kaynakta kapalı | Yöntem tanımlı |
| [DJI Mini 4K](../src/drone_service/profiles/mini-4k-wm1617.json) | `WM1617` | Tanınıyor; ortak işlem | Kayıt yok | Proje notlarında kapsam dışı | Eşleştirme yok |
| [DJI Mini 5 Pro](../src/drone_service/profiles/mini-5-pro.json) | `WA150` | Tanınıyor; ortak işlem | Açık: DevMode | Kaynakta açık | Yöntem tanımlı |
| [DJI Mini SE](../src/drone_service/profiles/mini-se.json) | `WM1605` | Tanınıyor; ortak işlem | Açık: DevMode | Kaynakta kapalı | Yöntem tanımlı |
| [DJI Neo](../src/drone_service/profiles/neo.json) | `WA521` | Tanınıyor; ortak işlem | Açık: DevMode | Kaynakta açık | Yöntem tanımlı |
| [DJI Neo 2](../src/drone_service/profiles/neo-2.json) | `WA020` | Tanınıyor; ortak işlem | Açık: DevMode | Kaynakta açık | Yöntem tanımlı |
| [DJI Phantom 3 4K](../src/drone_service/profiles/phantom-3-4k.json) | `WM325` | Listede yok | Açık: DevMode | Kaynakta açık | USB yolu kapalı |
| [DJI Phantom 3 Advanced](../src/drone_service/profiles/phantom-3-advanced-p3s.json) | `P3S` | Listede yok | Açık: DevMode | Kaynakta açık | USB yolu kapalı |
| [DJI Phantom 3 Advanced](../src/drone_service/profiles/phantom-3-advanced.json) | `WM322` | Listede yok | Açık: DevMode | Kaynakta açık | USB yolu kapalı |
| [DJI Phantom 3 Professional](../src/drone_service/profiles/phantom-3-professional-p3x.json) | `P3X` | Listede yok | Açık: DevMode | Kaynakta açık | USB yolu kapalı |
| [DJI Phantom 3 Professional](../src/drone_service/profiles/phantom-3-professional.json) | `WM323` | Listede yok | Açık: DevMode | Kaynakta açık | USB yolu kapalı |
| [DJI Phantom 3 Standard](../src/drone_service/profiles/phantom-3-standard-p3c.json) | `P3C` | Listede yok | Açık: DevMode | Kaynakta açık | USB yolu kapalı |
| [DJI Phantom 3 Standard](../src/drone_service/profiles/phantom-3-standard.json) | `WM321` | Listede yok | Açık: DevMode | Kaynakta açık | USB yolu kapalı |
| [DJI Phantom 4 Advanced](../src/drone_service/profiles/phantom-4-advanced.json) | `WM332` | Listede yok | Açık: DevMode | Kaynakta açık | USB yolu kapalı |
| [DJI Phantom 4 Multispectral](../src/drone_service/profiles/phantom-4-multispectral.json) | `WM336` | Listede yok | Açık: DevMode | Kaynakta açık | USB yolu kapalı |
| [DJI Phantom 4 Pro 2.0](../src/drone_service/profiles/phantom-4-pro-2-0.json) | `WM335` | Listede yok | Açık: DevMode | Kaynakta açık | USB yolu kapalı |
| [DJI Phantom 4 Professional](../src/drone_service/profiles/phantom-4-professional.json) | `WM331` | Listede yok | Açık: DevMode | Kaynakta açık | USB yolu kapalı |
| [DJI Phantom 4 RTK](../src/drone_service/profiles/phantom-4-rtk.json) | `WM334` | Listede yok | Açık: DevMode | Kaynakta açık | USB yolu kapalı |
| [DJI Phantom 4 Standard](../src/drone_service/profiles/phantom-4-standard.json) | `WM330` | Listede yok | Açık: DevMode | Kaynakta açık | USB yolu kapalı |
| [DJI Spark](../src/drone_service/profiles/spark.json) | `WM100` / `WM100A` | Listede yok | Kapalı: DevTool | Kaynakta kapalı | Yöntem tanımlı |

## Kaynak farkları ve kanıt

- Air 2 (`WM231`), Air 2S (`WM232`) ve Mini 3 Pro (`WM162`): masaüstü DevTool kapalı; Android'de model tanıma ve ortak kalibrasyon akışı var. Tek bir “desteklenmiyor” etiketi iki yöntemi birlikte açıklayamaz.
- Mini 4K: ana kaynak `WA1617`, Android `WM1617` kullanıyor. Kimlik doğrulanana kadar bu iki kaydın yetenekleri birleştirilmez.
- Lito 1 (`WA152`): Android tanıma listesinde var; ana masaüstü kaydı yok.
- Mavic 3 Cine kodu bir aile seçim kümesinde geçiyor; bağımsız ana model kaydı olmadığından ek profil üretilmedi.

İncelenen dosyalar, satır konumları ve SHA-256 değerleri [referans kataloğundaki](../src/drone_service/reference_catalog.json) `advanced_calibration_review` bölümünde kayıtlıdır. [Gelişmiş kalibrasyon incelemesi](advanced-gimbal.tr.md) yöntemlerin ayrıntılarını açıklar.
