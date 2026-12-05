# Projeyi GitHub'da yönetme rehberi

<div dir="ltr">

[English](https://github.com/aytacengin/OSDSS/blob/main/docs/github-rehberi.md) · **Türkçe** · [简体中文](https://github.com/aytacengin/OSDSS/blob/main/docs/github-rehberi.zh.md) · [हिन्दी](https://github.com/aytacengin/OSDSS/blob/main/docs/github-rehberi.hi.md) · [العربية](https://github.com/aytacengin/OSDSS/blob/main/docs/github-rehberi.ar.md)

</div>

GitHub, ortak çalışma yerimizdir. Kütüphanenin kaynak kodu, değişiklikleri, testleri ve kullanıcı konuşmaları burada tutulur.

| Bölüm | Ne işe yarar? |
| --- | --- |
| Code | Dosyalar ve karşılama sayfası |
| Issues | Hata, öneri, soru ve test raporları |
| Pull requests | Başkalarının önerdiği kod değişiklikleri |
| Actions | Otomatik testlerin sonuçları |
| Releases | Belirli bir kod sürümü ve o sürümün açıklaması |
| Commits | Yapılmış değişikliklerin geçmişi |

## Birisi yazdığında nasıl cevaplarız?

Issue'yu açıp alttaki yorum kutusundan cevap verirsin. Aynı konuya ilişkin konuşma aynı kayıtta devam eder. Kişisel mesaj göndermen gerekmez.

1. Bildirimi oku; hata mı, öneri mi, soru mu ayır.
2. Eksik bilgi varsa model, firmware, kullanılan kod sürümü ve görülen sonucu iste.
3. İncelemediğin bir sorunu doğrulanmış gibi yazma.
4. İlgili etiketleri ekle; çalışma başladıysa ne yaptığını anlat.
5. Çözülen bir hata için düzeltme commitini veya PR'ı paylaş. Sonucun doğrulanmasına göre issue'yu kapat.

[Hazır cevap örnekleri](reply-templates.tr.md) kullanılabilir. Birisi yazdığında Codex'ten mesajı açıklamasını ve cevap taslağı hazırlamasını isteyebilirsin. Hesabından cevap göndermesi için ayrıca açıkça “bu cevabı şu issue'ya gönder” diyebilirsin. Bu kurulum otomatik cevap gönderen veya sürekli izleyen bir bot oluşturmaz.

## Başkası kodu nasıl geliştirir?

Katkıcı **Fork** ile kendi kopyasını oluşturur, bilgisayarında değişiklik yapar ve **Pull request** açar. Bu, “yaptığım değişikliği projeye ekleyelim” teklifidir. Kod kendiliğinden ana projeye girmez.

PR içindeki açıklamayı, dosya değişikliklerini ve test sonuçlarını inceleriz. Düzeltme gerekirse yorum yazarız. Uygun olduğunda **Merge** ile ekleriz. Bir geliştiricinin katkı verebilmesi için ona hesap şifresi veya yönetici yetkisi vermen gerekmez.

## Testi nereden görürüz?

**Actions → Offline tests** bölümünü aç. Yeşil sonuç çevrimdışı testlerin geçtiğini, kırmızı sonuç kontrol edilmesi gereken bir hata olduğunu gösterir. Çalışma sürüyorsa henüz sonuç yoktur.

Bu testler gerçek drone'a bağlanmaz. Gerçek cihaz testinin raporu ayrıca değerlendirilir. “GitHub testleri geçti” ile “Mini 3 Pro'da kalibrasyon doğrulandı” farklı iddialardır.

## Sürüm numarası nedir?

Örneğin `0.1.0` ilk geliştirme sürümü, `0.1.1` bir düzeltme, `0.2.0` daha kapsamlı bir geliştirme olabilir. `1.0.0` için API ve kapsamı yeterince kararlı hale getirmeyi hedefleriz. Numara tek başına bütün cihazların desteklendiği anlamına gelmez.

Şu an kodda `0.1.0.dev0` yazması bir geliştirme işaretidir; yayımlanmış kararlı sürüm yoktur. Her commit için release hazırlamamız gerekmez.

## İlk haftalarda neye odaklanalım?

Bir model ve bir küçük işlev seçelim. Çalışmayı açık issue'larda takip edelim. Yeni katkıcılara kapsamı net işler verelim. Çalışan kod, kurulumu anlaşılır örnekler ve düzenli cevaplar topluluğun güvenini oluşturur.
