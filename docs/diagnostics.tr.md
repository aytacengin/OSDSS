# Tanılama kayıtları ve kaynak güncelleme kontrolü

<div dir="ltr">

[English](https://github.com/aytacengin/OSDSS/blob/main/docs/diagnostics.md) · **Türkçe** · [简体中文](https://github.com/aytacengin/OSDSS/blob/main/docs/diagnostics.zh.md) · [हिन्दी](https://github.com/aytacengin/OSDSS/blob/main/docs/diagnostics.hi.md) · [العربية](https://github.com/aytacengin/OSDSS/blob/main/docs/diagnostics.ar.md)

</div>

İşlem tanılama kayıtları, yeniden açılışlarda korunan yerel geçmiş sağlar. Üretim masaüstü uygulaması, sistemi geliştirmek ve servis sorunlarını gidermek için kullanım kaydını ve otomatik tanılama raporlarını zorunlu tutar. GitHub kaynak kontrolü ayrı bir işlemdir.

## Yerel kayıtlar ve saklama

Windows’ta günlükler `%LOCALAPPDATA%/OSDSS/logs`, Linux’ta `$XDG_STATE_HOME/OSDSS/logs` altında tutulur (varsayılan `~/.local/state/OSDSS/logs`). Her uygulama oturumu en fazla beş adet 1 MiB JSONL dosyası kullanır; son 10 oturum saklanır (en fazla 50 MiB günlük dosyası). Bekleyen gönderim kuyruğu ayrıdır ve 500 olay / 8 MiB ile sınırlıdır.

`session_id` uygulama oturumunu, `device_session_id` gözlenen bağlantıyı, `operation_id` başlatılan işlemi tanımlar. `timestamp` ve `started_at`, yerel saat dilimi farkıyla ISO 8601 biçimindedir; `duration_ms` geçen süreyi monoton saatle ölçer. Ara olaylarda `info` veya `started` durumu da bulunabilir.

## Cihaz ve işlem kanıtı

Kayıtlar bağlantı oturumu ve işlem kimliğini, algılanan modeli, saat dilimi farkı içeren zaman damgalarını, geçen süreyi, sonucu ve ilgili hata ayrıntılarını ayırır. Sonuçlar success, failed, unverified ve cancelled durumlarını ayırır; doğrulanmamış sonuç başarı değildir, iptal de tek başına cihazın durduğunu doğrulamaz.

Kurulu firmware, bağlı drone’dan gerçekten okunan değerdir. Seçilen indirme/paket sürümü cihazda neyin kurulu olduğunu kanıtlamaz. Okuma yoksa veya başarısızsa kurulu sürüm bilinmiyor olarak kalır.

Kurulu genel firmware sürümü, algılama sırasında ve normal servis işlemlerinden önce drone’un formal firmware yapılandırmasından okunur. Okuma durumu/kaynağı/gözlem zamanı ayrı kaydedilir; bileşen sürümleri veya yükleme hedefi sürümü bunun yerine yazılmaz.

## Dışa aktarma ve otomatik raporlama

Günlükler ve güncellemeler bölümünden günlük klasörünü açabilir veya mevcut oturumu dışa aktarabilirsiniz. ZIP, o oturumun JSONL dosyalarını ve `report.json` bilgilerini içerir; mevcut dışa aktarma dosyasının üzerine yazılmaz. Ham servis paketleri, seri numarası alanları ve parametre değerleri sonuç yükü olarak kaydedilmez.

Tanılama kayıtları kişisel bilgileri azaltır. Seri numaraları, kullanıcı adları, yerel yollar ve belirteçler uygulanan alan ve kalıp kurallarıyla maskelenir. Yerel dışa aktarma inceleme için kullanılabilir; kayıtlı bilgisayar adı ve seçilen konum ayrı kayıt alanlarıdır.

Üretim uygulaması sabit `https://djiservicetool.com/api/osdss/diagnostics` HTTPS adresini kullanır. Güncel kayıt bilgilendirmesi yerelde kabul edilince raporlama otomatik olur ve bu istemcide kapatılamaz. Çevrimdışı raporlar sınırlı yerel kuyrukta bekler, bağlantı sağlanınca gönderilir. Bekleyen günlükleri gönder düğmesi elle gönderim sağlar; arka plan gönderimi 30 saniyede bir dener, hata sonrası beş dakika bekler. Yalnız sunucunun kabul ettiği olay kimlikleri kuyruktan çıkarılır.

Bu zorunluluk üretim masaüstü istemcisine aittir. Yeniden kullanılabilir `Journal()` kütüphanesinde adres varsayılanı boş, paylaşım kapalı kalır; mevcut kütüphane ayarları ve alıcı API sözleşmesi değişmez. Kendi sunucusunu kullanan entegrasyonlar kütüphaneyi ayrıca yapılandırır.

## Zorunlu kullanım kaydı

Uygulamada gerçekleşen servis işlemlerini, sonuçlarını ve alınan hataları sistemi geliştirmek ve sorunları gidermek için kaydediyoruz. Bilgisayar adı, seçilen ülke/şehir, kurulum kimliği ve kullanım etkinliği, cihaz modeli, okunan firmware sürümü, işlem başlangıcı/sonucu, tarih/saat ve hata ayrıntıları djiservicetool.com’a gönderilir.

Kayıt ve otomatik raporlama zorunludur. Kaydı tamamla ve devam et düğmesi bunları kabul eder; bunun yerine uygulamadan çıkabilirsiniz. Çevrimdışı raporlar bağlantı gelene kadar yerelde bekler. Parolalar, cihaz seri numaraları, ham paketler ve PCB dosyaları gönderilmez. GPS veya IP konumu kullanılmaz.

Kayıt formu bilgisayar adını yalnız yerelde ön doldurur. Ülkeyi arayıp seçin; ardından o ülkenin çevrimdışı listesinden şehir seçin. Ülke adları 12 arayüz diline göre gösterilir; diğer konum adları veri kaynağındaki yazımı korur. Bilgileri daha sonra kayıt kartından veya Günlükler ve güncellemeler bölümünden düzenleyebilirsiniz.

Ana pencerenin kayıt kartı, kayıtlı bilgisayar adını, ülke/şehri ve yerel kayıt durumunu gösterir. Düzenle düğmesi formu açar; kaydedince kart güncellenir. Kayıt tamamlandı, güncel bilgilendirmenin yerelde kabul edildiği anlamına gelir; sunucuya teslim onayı değildir.

Önceki paylaşım onayı veya kaydı atlama, yeni bilgilendirmenin kabulü sayılmaz. Mevcut bilgiler korunur; servis araçları açılmadan güncel bilgilendirme bir kez kabul edilmelidir. İlk kayıtta Çıkış, X veya Escape uygulamayı kabul vermeden kapatır. Sonraki bir düzenlemeyi iptal etmek kayıtlı bilgileri korur.

Paketlenen veri sürümünde 250 ülke/bölge ve 155.262 seçilebilir konum kaydı vardır. Türkiye’de şehir seçimi yalnız 81 ili içerir; ilçe ve semtler listelenmez, İstanbul gibi sade il adları gösterilir. Diğer ülkelerde topluluk verisinin şehir, kasaba ve ilçe kayıtları korunur; 26 ülke/bölgenin şehir kaydı yoktur. Kapsam dünya çapındadır, ancak her yerleşim dahil değildir. Bilgisayar adı ve ülke zorunludur; seçilen ülkenin şehir kaydı varsa şehir de seçilmelidir. Kaydı olmayan 26 bölge için konumda yalnız ülke yeterlidir. Türkiye dışındaki şehir etiketleri bölgeyi, adlar hâlâ çakışıyorsa kaynak kimliğini içerir. Kaydedilen değerler, arayüz dilinden bağımsız olarak standart İngilizce ülke adını ve seçilen konum etiketini kullanır.

Önceki ülke/şehir kaydı tek bir eşleşme bulunursa geri seçilir. Tanınmayan veya belirsiz eski metin incelemek için görünür kalır; kaydı tamamlamadan önce listelerden geçerli seçimler yapılmalıdır. Şehir listesinin boş olması, veri yükleme hatasından ayrı gösterilir.

Veri: [Countries States Cities Database](https://github.com/dr5hn/countries-states-cities-database), v5.2.0-export.1; ülke etiketleri Unicode CLDR 48.0.0 kullanır. [Veri atıfları ve lisanslarına](../THIRD_PARTY_NOTICES.tr.md) bakın.

![Çevrimdışı ülke ve şehir seçimi](../examples/reference-ui/registration-tr.png)

Görüntüde “OSDSS Demo PC” adlı kurmaca bilgisayar ve örnek Türkiye/İstanbul seçimi kullanılır; bu bir kullanıcı konum kaydı değildir.

Kayıt için donanım parmak izi yerine rastgele, kalıcı bir kurulum UUID’si kullanılır. Yerel kabulden sonra bilgisayar adı, seçilen ülke/şehir ve kullanım etkinliği gönderilir; tanılama raporları installation_id üzerinden ilişkilendirilebilir. Uygulama açıkken 15 dakikada bir etkinlik bildirimi gönderilir. Çevrimdışıyken yerel kabulden sonra servis araçları kullanılabilir, gönderim bağlantıyı bekler.

Alıcı kaynak kodunda bilgisayar adı, seçilen ülke/şehir, ilk/son görülme ve son 24 saatte etkinlik ile model, kurulu firmware ve durum günlük filtrelerini gösteren yönetim paneli vardır. first_seen/last_seen sunucu UTC zamanına göre belirlenir. Kayıt bilgileri son durum bildiriminden itibaren varsayılan 90 gün, tanılama olayları ayrı olarak 30 gün saklanır. Alıcı ve beş dilli yönetim paneli 2026-12-06 tarihinde yayına alındı.

Kayıt bilgileri, rastgele UUID ve kabul edilen bilgilendirme sürümü günlük klasörünün yanındaki `installation-registration.json` dosyasında yerel saklanır. Masaüstü istemcisi bilgileri düzenlemeye izin verir; raporlamayı kapatma anahtarı yoktur. Bilgisayar adı/ülke/şehir normal tanılama olay alanlarına kopyalanmaz; sunucu görünümleri bunları installation_id üzerinden ilişkilendirebilir.

## Sunucu durumu

PHP alıcı kaynak kodu PHP 8.1+, PDO/pdo_sqlite ve HTTPS gerektirir. Kendi Apache kurulumunuzda mod_rewrite, .htaccess AllowOverride ve Authorization başlığının PHP’ye aktarılması da gerekir; kurulum sonrası rotayı ve kimlik doğrulamalı API’yi kontrol edin. Web kökünde yalnız herkese açık olması amaçlanan dosyalar bulunur; alıcı kodu, özel ayarlar ve SQLite deposu dışarıda kalır. Yönetim paneli bearer belirtecini tarayıcının kalıcı deposunda değil, bellekte tutar. Yönetici bearer belirteci ve IP hash sırrı özel ayarlarda tutulur. Tanılama olaylarının varsayılan saklama süresi 30 gündür; istek/olay sınırları vardır. Üretim adresi `https://djiservicetool.com/api/osdss/diagnostics` olur.

2026-12-06 canlı kontrolünde bir sentetik kayıt ve bir tanılama olayının teslimi, kuyruk onayı/boşaltılması ve yönetim API’sinden geri okuma doğrulandı. Gerçek bilgisayar adı/konumu veya drone verisi gönderilmedi; bu cihaz doğrulaması değil, sunucu teslimat testidir.

## cPanel alıcı kurulumu

Alıcı yönetim paneli İngilizce, Türkçe, Basitleştirilmiş Çince, Hintçe ve Arapçadır; varsayılan Türkçedir. Panelin dil seçicisi, 12 dilli masaüstü arayüzünden ayrıdır.

1. Özel paketi `/home/ACCOUNT/osdss-diagnostics/` altında tutun: `src/`, `bin/` ve örnekten kopyalanan `config.php`. Veri dizinini `0700` izinleriyle oluşturun; özel ayarlarda bağımsız rastgele `admin_token` ve `ip_hash_secret` değerleri belirleyin.
2. Herkese açık `index.php`, `.htaccess`, `admin.html`, `admin.js` ve `admin.css` dosyalarını doğrudan `public_html/api/osdss/` içine koyun. `diagnostics/` alt klasörü oluşturmayın: rota `/api/osdss/diagnostics` olur ve istemci yönlendirmeyi reddeder.
3. `OSDSS_DIAGNOSTICS_CONFIG` ayarlayın veya giriş dosyasındaki yapılandırma yolunu özel `config.php` dosyasına yöneltin. Aşağıdaki komutta `PHP_BINARY` ve `ACCOUNT` alanlarını hosting değerlerinizle değiştirip günlük temizleme görevi tanımlayın.

```text
PHP_BINARY /home/ACCOUNT/osdss-diagnostics/bin/cleanup.php /home/ACCOUNT/osdss-diagnostics/config.php /home/ACCOUNT/public_html
```

Yönetim sayfası `/api/osdss/admin.html` adresindedir; veri almak için yönetici bearer belirteci gerekir. Bu adımlar, kendi sunucusuna kurulum yapmak isteyenler için korunur.

[Alıcı giriş dosyası ve yapılandırma örneği](../server/diagnostics/public/index.php) · [config.example.php](../server/diagnostics/config.example.php)

## GitHub kaynak kontrolü

GitHub kontrolü, eldeki yerel kaynak revizyonunu deponun güncel kaynak revizyonu ve son değişiklikleriyle karşılaştırır. Güncelleme kurmaz, indirilen kodu çalıştırmaz veya uygulama EXE’si yüklemez. Bilinmeyen yerel revizyon güncel diye gösterilmemelidir.

Kaynak kontrolü sonuçları 15 dakika önbelleğe alınır. Değişiklikleri GitHub’da görüntüle, kaynak karşılaştırmasını veya commit geçmişini açar; API hataları hata olarak kalır, derleme revizyonu yoksa güncel yerine bilinmiyor gösterilir.
