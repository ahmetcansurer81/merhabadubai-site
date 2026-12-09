# Merhaba Dubai — anahtar kelime planı

Kaynak: Google otomatik tamamlama (hl=tr, gl=tr), 9 Aralık 2026. Hacim verisi yok; sıralama, aramaların otomatik tamamlamada ne kadar öne çıktığına ve hedef kitleye (taşınacaklar + Dubai'de yaşayan Türkler) uygunluğuna göre yapıldı.

Kural: her yeni rehber tek bir ana sorguya odaklanır, başlık ve H1 o sorguyu içerir, sonuna 3–5 soruluk "Sık sorulanlar" (guides.json `faq` alanı → FAQPage) eklenir. "Haber" dili yok.

## Öncelik 1 — yeni rehberler (sırayla yazılacak)

| # | Ana sorgu | Yan sorgular | Sayfa |
|---|-----------|--------------|-------|
| 1 | dubai'ye vize gerekiyor mu | dubai vize ücreti, dubai vizesi nasıl alınır, yeşil pasaporta vize, dubai'ye gitmek için ne gerekli | /rehber/dubai-vizesi-turk-vatandaslari/ |
| 2 | dubai'de yaşam maliyeti | dubai'de yaşamak için ne kadar para lazım, dubai ev kirası ne kadar, dubai market fiyatları, dubai'de yaşamak pahalı mı | /rehber/dubaide-yasam-maliyeti/ |
| 3 | dubai'ye taşınmak için ne gerekli | dubai'ye nasıl yerleşilir, dubai oturum izni nasıl alınır, dubai oturum izni şartları | /rehber/dubaiye-tasinmak-oturum-izni/ |
| 4 | dubai'de iş bulmak | dubai'de iş ilanları, dubai'de çalışmak için gerekli evraklar, dil şart mı | /rehber/dubaide-is-bulmak/ |
| 5 | dubai maaşlar ne kadar (→ /maaslar/ topluluk verisi, 9 Ara) | dubai maaş ortalaması, dubai mühendis/doktor/aşçı maaşları | /rehber/dubai-maaslari/ |
| 6 | dubai'de şirket kurma maliyeti | dubai şirket kurma şartları, avantajları, free zone vs mainland | /rehber/dubaide-sirket-kurmak/ |
| 7 | dubai'de türk ... var mı | türk bankası, türk okulu, türk marketi, türk hastanesi, türk avukat, türk telekom çekiyor mu | /rehber/dubaide-turk-kurumlari/ |
| 8 | dubai'den ne alınır | dubaiden ne getirilir, dubai vergi iadesi nasıl alınır, dubaiden altın almak | /rehber/dubaiden-ne-alinir-vergi-iadesi/ |
| 9 | dubai'ye ne zaman gidilir | dubai ne zaman soğuk olur, dubai hava durumu aylara göre | /rehber/dubaiye-ne-zaman-gidilir/ |
| 10 | dubai gezilecek yerler | listesi, ücretsiz yerler, fiyatları | /rehber/dubai-gezilecek-yerler/ |

## Öncelik 2 — mevcut sayfaları güçlendir

- /piyasa/ → "dubai altın fiyatları", "dubai'de gram altın ne kadar", "1 dirhem kaç tl" (başlık ve SSS eklendi, 9 Ara).
- Ana sayfa şeridi → "dubai'de saat kaç" (canlı Dubai saati eklendi), "dubai'de hava durumu".
- /rehber/turk-ehliyetini-dubai-ehliyetine-cevirme/ → "dubai'de türk ehliyeti geçer mi", "dubai ehliyeti türkiye'de geçerli mi" SSS'si.
- /rehber/bae-golden-visa-kimler-alabilir/ → "golden visa şartları", "nasıl alınır", "avantajları" SSS'si.
- /rehber/dubaide-okul-secimi-khda/ → "dubai okul tatilleri 2026/2027", "dubai'de türk okulu var mı".
- /rehber/dubai-metro-ve-nol-kart-rehberi/ → "dubai metro saatleri", "metro ücreti", "blue line".
- /rehber/dubai-istanbul-ucus-ve-seyahat-rehberi/ → "dubai havaalanından şehir merkezine ulaşım".
- /mekanlar/ → "dubai'de türk restoranları".

## Takip
Sıralamalar content/seo/ranks.md dosyasına haftalık yazılır (Search Console bağlandıktan sonra gerçek veriyle).

## Topluluk verisi sayfaları (9 Ara 2026)
- /maaslar/ → "dubai maaşlar", "dubai maaşlar 2026", "dubai maaş ortalaması", meslek maaşları
- /kira-fiyatlari/ → "dubai ev kirası ne kadar", "dubai ortalama ev kirası", semt kiraları
- Veri /api/veri'den gelir (anonim, grup başına en az 3 kayıt). Pazartesi SEO günü: `curl -s https://merhabadubai.com/api/veri > content/veri_ozet.json` ile statik tabloyu güncelle (Google için), sonra build.
