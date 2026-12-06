# Tanılama kayıtları ve kaynak güncelleme kontrolü

<div dir="ltr">

[English](https://github.com/aytacengin/OSDSS/blob/main/docs/diagnostics.md) · **Türkçe** · [简体中文](https://github.com/aytacengin/OSDSS/blob/main/docs/diagnostics.zh.md) · [हिन्दी](https://github.com/aytacengin/OSDSS/blob/main/docs/diagnostics.hi.md) · [العربية](https://github.com/aytacengin/OSDSS/blob/main/docs/diagnostics.ar.md)

</div>

İşlem tanılama kayıtları, uygulama yeniden açıldığında da korunan yerel bir geçmiş sağlar. Yerel kayıt, isteğe bağlı paylaşım ve GitHub kaynak kontrolü ayrı işlemlerdir.

## Yerel kayıtlar ve saklama

Windows’ta günlükler `%LOCALAPPDATA%/OSDSS/logs`, Linux’ta `$XDG_STATE_HOME/OSDSS/logs` altında tutulur (varsayılan `~/.local/state/OSDSS/logs`). Her uygulama oturumu en fazla beş adet 1 MiB JSONL dosyası kullanır; son 10 oturum saklanır (en fazla 50 MiB günlük dosyası). Bekleyen gönderim kuyruğu ayrıdır ve 500 olay / 8 MiB ile sınırlıdır.

`session_id` uygulama oturumunu, `device_session_id` gözlenen bağlantıyı, `operation_id` başlatılan işlemi tanımlar. `timestamp` ve `started_at`, yerel saat dilimi farkıyla ISO 8601 biçimindedir; `duration_ms` geçen süreyi monoton saatle ölçer. Ara olaylarda `info` veya `started` durumu da bulunabilir.

## Cihaz ve işlem kanıtı

Kayıtlar bağlantı oturumu ve işlem kimliğini, algılanan modeli, saat dilimi farkı içeren zaman damgalarını, geçen süreyi, sonucu ve ilgili hata ayrıntılarını ayırır. Sonuçlar success, failed, unverified ve cancelled durumlarını ayırır; doğrulanmamış sonuç başarı değildir, iptal de tek başına cihazın durduğunu doğrulamaz.

Kurulu firmware, bağlı drone’dan gerçekten okunan değerdir. Seçilen indirme/paket sürümü cihazda neyin kurulu olduğunu kanıtlamaz. Okuma yoksa veya başarısızsa kurulu sürüm bilinmiyor olarak kalır.

Kurulu genel firmware sürümü, algılama sırasında ve normal servis işlemlerinden önce drone’un formal firmware yapılandırmasından okunur. Okuma durumu/kaynağı/gözlem zamanı ayrı kaydedilir; bileşen sürümleri veya yükleme hedefi sürümü bunun yerine yazılmaz.

## Dışa aktarma ve isteğe bağlı paylaşım

Günlükler ve güncellemeler bölümünden günlük klasörünü açabilir veya mevcut oturumu dışa aktarabilirsiniz. ZIP, o oturumun JSONL dosyalarını ve `report.json` bilgilerini içerir; mevcut dışa aktarma dosyasının üzerine yazılmaz. Ham servis paketleri, seri numarası alanları ve parametre değerleri sonuç yükü olarak kaydedilmez.

Tanılama kayıtları kişisel bilgileri azaltır. Seri numaraları, kullanıcı adları, yerel yollar ve belirteçler uygulanan alan ve kalıp kurallarına göre maskelenir; raporu paylaşmadan önce gözden geçirin.

Kayıtlı ayar olmayan ilk kullanımda masaüstü uygulaması `https://djiservicetool.com/api/osdss/diagnostics` adresini hazır getirir; tanılama paylaşımı ve kullanım kaydı onayı kapalı kalır. Açıkça boş bırakılmış adres dahil mevcut kayıtlı ayarlar korunur. Tek başına kullanılan `Journal()` kütüphanesinin adres varsayılanı hâlâ boştur. Paylaşım açılıp geçerli adres kaydedilince yeni azaltılmış olaylar kuyruğa girer; eski yerel geçmiş otomatik eklenmez. Bekleyen günlükleri gönder düğmesi elle gönderim sağlar. Etkin arka plan gönderimi 30 saniyede bir dener, hata sonrası beş dakika bekler. Yalnız sunucunun kabul ettiği olay kimlikleri kuyruktan çıkarılır; paylaşımı kapatmak gönderimi durdurur.

Paylaşım isteğe bağlıdır; açık onay ve yapılandırılmış HTTPS sunucusu gerektirir. Yalnız azaltılmış tanılama raporu gönderilir. Alıcı aşağıdaki üretim adresinde kuruludur; gönderim yine ilgili açık onayı gerektirir.

## İsteğe bağlı kullanım kaydı

İlk açılıştaki isteğe bağlı form bilgisayar adını yalnız yerelde ön doldurur. Ülkeyi arayıp seçin; ardından o ülkenin çevrimdışı listesinden şehir seçin. Ülke adları 12 arayüz diline göre gösterilir; şehir ve bölge adları veri kaynağındaki yazımı korur. GPS, IP konumu veya harici konum sorgusu kullanılmaz. Kayıt olmadan devam et seçeneği tüm servis araçlarını açık tutar; OSDSS hesabı veya girişi gerekmez. Tercihi daha sonra Günlükler ve güncellemeler bölümünden değiştirebilirsiniz.

Ana pencerenin kullanım kaydı kartı, kayıtlı bilgisayar adını, ülke/şehri ve kayıt paylaşımı tercihini gösterir. Düzenle düğmesi kayıt formunu yeniden açar; kaydedince kart güncellenir. Paylaşım göstergesi onayı belirtir, sunucu bağlantısını veya teslim onayını göstermez.

Kayıt formunu X veya Escape ile kapatmak tercih kaydetmez; mevcut bilgileri veya onayı değiştirmez. Henüz karar kaydedilmediyse sonraki açılış yeniden sorar. Yalnız Tercihi kaydet veya Kayıt olmadan devam et kararı kaydeder; önceki açıkça atlama tercihi korunur. Mevcut tercihler sıfırlanmaz.

Paketlenen veri sürümünde 250 ülke/bölge ve 155.262 seçilebilir konum kaydı vardır. Türkiye’de şehir seçimi yalnız 81 ili içerir; ilçe ve semtler listelenmez, İstanbul gibi sade il adları gösterilir. Diğer ülkelerde topluluk verisinin şehir, kasaba ve ilçe kayıtları korunur; 26 ülke/bölgenin şehir kaydı yoktur. Kapsam dünya çapındadır, ancak her yerleşim dahil değildir. Konum isteğe bağlıdır: iki alanı da boş bırakabilir veya şehir seçmeden ülke seçebilirsiniz. Türkiye dışındaki şehir etiketleri bölgeyi, adlar hâlâ çakışıyorsa kaynak kimliğini içerir. Kaydedilen değerler, arayüz dilinden bağımsız olarak standart İngilizce ülke adını ve seçilen konum etiketini kullanır.

Önceki ülke/şehir kaydı tek bir eşleşme bulunursa geri seçilir. Tanınmayan veya belirsiz eski metin incelemek için görünür kalır; kaydetmeden önce listeden seçilmeli veya temizlenmelidir. Kayıt olmadan devam et, önceki kayıtlı konumu korur ve onayı kapatır. Şehir listesinin boş olması, veri yükleme hatasından ayrı gösterilir.

Veri: [Countries States Cities Database](https://github.com/dr5hn/countries-states-cities-database), v5.2.0-export.1; ülke etiketleri Unicode CLDR 48.0.0 kullanır. [Veri atıfları ve lisanslarına](../THIRD_PARTY_NOTICES.tr.md) bakın.

![Çevrimdışı ülke ve şehir seçimi](../examples/reference-ui/registration-tr.png)

Görüntüde “OSDSS Demo PC” adlı kurmaca bilgisayar ve örnek Türkiye/İstanbul seçimi kullanılır; bu bir kullanıcı konum kaydı değildir.

Kullanım kaydının onayı tanılama günlüğü paylaşımından ayrıdır. Donanım parmak izi yerine rastgele, kalıcı bir kurulum UUID’si kullanılır. Bilgisayar adı, seçilen ülke/şehir ve kullanım etkinliği yalnız kayıt onayıyla gönderilir; tanılama raporları bu durumda installation_id üzerinden ilişkilendirilebilir. HTTPS bağlantısı yapılandırılmadıysa kayıt bekler. Onaylı etkinlik, uygulama açıkken 15 dakikada bir durum bildirimi gönderir; onayı kapatmak sonraki kayıt/etkinlik gönderimlerini durdurur.

Alıcı kaynak kodunda bilgisayar adı, seçilen ülke/şehir, ilk/son görülme ve son 24 saatte etkinlik ile model, kurulu firmware ve durum günlük filtrelerini gösteren yönetim paneli vardır. first_seen/last_seen sunucu UTC zamanına göre belirlenir. Kayıt bilgileri son durum bildiriminden itibaren varsayılan 90 gün, tanılama olayları ayrı olarak 30 gün saklanır. Alıcı ve beş dilli yönetim paneli 2026-12-06 tarihinde yayına alındı.

Kayıt tercihi ve rastgele UUID, günlük klasörünün yanında `installation-registration.json` dosyasında yerel tutulur. Reddetmek de tercihi kaydeder; bilgisayar adı/ülke/şehir normal tanılama günlüklerine kopyalanmaz. Onayı geri almak sonraki gönderimleri durdurur, sunucunun önceden kabul ettiği kayıtları silmez.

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
