# merhabadubai.com

Static site on Cloudflare Pages, deployed from `main` (every push deploys). Images are served through
Cloudflare Image Transformations (`/cdn-cgi/image/...`) from Higgsfield result URLs.

## Daily update
1. Add `content/days/YYYY-MM-DD.json` (format below).
2. Run `python3 build.py` (stdlib only). It regenerates `index.html`, `gun/`, `bilgi/` (eski `/haber/` adresleri `_redirects` ile `/bilgi/`e 301), `rehber/`, `sitemap.xml`.
3. Commit everything and push.

Day file:
```json
{"date":"2026-12-08","dateLabel":"8 Aralık 2026, Salı","greeting":"...",
 "banner":{"slug":"...","tag":"Etkinlik","title":"...","text":"1-2 sentence summary","body":["paragraph", "..."],
           "image":"https://d8j0ntlcm91z4.cloudfront.net/user_2wC5SBsajZjVfypT6j64QkMJsx4/....png","source":"...","url":"..."},
 "items":[ same shape as banner, 4-6 items ],
 "upcoming":[{"date":"31 Aralık","title":"..."}]}
```
- `slug`: lowercase ASCII, hyphens, unique across all days (build fails on duplicates).
- `image`: a 16:9 Higgsfield image URL; only the `/user_2wC5SBsajZjVfypT6j64QkMJsx4/` path is allowed by the transformation settings.
- `body`: 2-4 short paragraphs in your own words. No copied article text.

### Dil kuralı (8 Aralık 2026)
Site ve sosyal medya bir REHBER/BİLGİ platformu, haber sitesi değil. Sitede, story'lerde, postlarda ve açıklamalarda "haber", "son dakika", "gündem" gibi haber dili kullanma; "bilgi", "güncel bilgi", "rehber", "duyuru" de.

### Sosyal medya planı (Instagram + Facebook, Ahmetcan'ın kararı, 8 Aralık 2026)
- Story, her sabah: Günaydın Dubai (sandbox `md/gd4_story.html`, veriler `data2.py` ile canlı).
  Günaydın POST olarak paylaşılmaz, yalnızca story.
- Story, gün içinde: günün her haberi/yeni bilgisi ayrı bir story (`md/v4_story_haber.html`,
  sağ üstte "BİLGİ n / toplam"). Story'ye siteye giden link etiketi eklenir.
- Post, günde 2: günün en önemli iki haberi, biri sabah biri akşam (`md/v2_post_haber.html`, 1080×1350).
- Tasarım kuralları: gerçek fotoğraf (aşağıdaki kural), mor ton hafif (tint .10), parlayan nokta yok.

### Rehber, haber değil (9 Aralık 2026)
NMA hesabı "haber hesabı" olarak sınıflandırdı. Merhaba Dubai haber yapmaz: "açıkladı/duyurdu/başladı" gibi
haber dili, olay aktarma, yorum yok. Her içerik okurun uygulayabileceği bir rehberdir: bir hizmet nasıl
kullanılır, bir etkinliğe nasıl gidilir, pratik ipucu. Başlıklar "…nasıl yapılır", "…için ipuçları",
"…nerede, ne zaman, nasıl gidilir" biçiminde. Etiketler: Rehber, İpucu, Etkinlik, Mekân, Ulaşım, Tatil, Takvim, Hava, Konsolosluk.
Gün içi anlık paylaşım görevi bu yüzden kapatıldı.

### BAE yasalarına uygunluk (Ahmetcan'ın kararı, 9 Aralık 2026)
Her site içeriği, story ve post yayından önce BAE medya kurallarına (Federal Medya Kanunu 55/2023 ve
Medya Konseyi'nin 20 içerik standardı) göre kontrol edilir; şüpheli olan YAYINLANMAZ:
- Din (İslam ve diğer inançlar), devlet yönetimi, yöneticiler, ulusal semboller, kurumlar, para birimi
  ve ekonomi hakkında saygısız/eleştirel/olumsuz içerik yok. Siyaset, çatışma, güvenlik konuları yok.
- Doğrulanmamış bilgi, söylenti, sahte belge, bir kuruma ya da kişiye yanlış atfedilen söz yok
  (her bilgi resmi ya da güvenilir kaynağa dayanır).
- Genel ahlak ve toplumsal değerlere aykırı içerik yok: alkol, kumar, uyuşturucu, flört, müstehcenlik,
  LGBT içeriği yok. Ramazan'da ekstra özen.
- Kişilerin izinsiz fotoğrafı/kişisel bilgisi yok; çocukların yüzü yok. Askeri/güvenlik alanı görseli yok.
- Ücretli reklam, sponsorlu içerik, affiliate yok (Advertiser Permit alınana kadar).
- Başka işletme ya da kişiyi kötüleyen, karşılaştırmalı kötü yorum yok.

### Haber görselleri: gerçek fotoğraf kuralı (Ahmetcan'ın kararı, 8 Aralık 2026)
Gerçek bir olayı (DSF, festival, açılış, resmi duyuru) anlatan haberlerde AI görsel kullanma.
Resmi basın fotoğrafı kullan:
1. Kaynak sırası: mediaoffice.ae (Dubai Media Office) haberi → wam.ae → ilgili kurumun basın sayfası
   (dubaidet.gov.ae, rta.ae vb.). Gazete fotoğrafları (Khaleej Times, Gulf News, Instagram vb.)
   telifli, KULLANMA.
2. mediaoffice.ae'de fotoğraflar `/-/media/<yıl>/<ay>/<gün>/...jpg` yolunda; haber sayfasındaki
   büyük `<img>` budur. Yüz/kişi odaklı protokol fotoğraflarını değil, olayı gösteren fotoğrafı seç.
3. Higgsfield `media_import_url` ile içe al ya da Higgsfield sandbox'ta curl ile indir; sosyal medya
   tasarımında kullan (şablon: sandbox `md/v2_post_haber.html`, alt satır
   `FOTOĞRAF: DUBAI MEDIA OFFICE` / `FOTOĞRAF: WAM`).
4. Resmi fotoğraf bulunamazsa (Ahmetcan'ın kararı, 9 Aralık 2026): her bilgi yine story olur.
   Yanıltıcı olmayan temsili bir görsel üret: konunun genel ortamı (metro peronu, plaj, takvim,
   ışıklı alışveriş caddesi); olayın/mekânın kendisini "olmuş gibi" gösterme, tanınabilir kişi,
   logo, tabela, okunur yazı, plaka yok. Alt satır `TEMSİLİ GÖRSEL`; feed postu açıklamasına
   "Görsel temsilidir." satırı.
   Hiçbir yerde (site, görsel, story, açıklama, alt metin) "yapay zekâ" / "AI" ifadesi kullanılmaz.
5. Site için `image` alanı yalnızca izinli Higgsfield yolunu kabul eder (yukarıya bak).

Guides live in `content/guides.json` (grouped by `category`; `widget: "imsakiye"` adds the live Ramadan timetable).
Events: `content/events.json` — keep upcoming events only (`start`/`end` ISO dates, `dateLabel`, `title`, `place`, `text`, `tag`, `url`); past ones are hidden automatically.
Places: `content/places.json` — Turkish restaurants and businesses (`name`, `area`, `text`, `q` = Google Maps search text).
Fuel prices: `content/fuel.json` — update on the 1st of each month (UAE Fuel Price Committee announces on the last day of the month): `updated`, `monthLabel`, `prevLabel`, `prices` [[name, this month, last month]], `source`.
Weather alert: optional `"alert": {"title": "Hava uyarısı", "text": "..."}` in a day file shows a yellow band on the home page (use only for official NCM/Dubai Police warnings). Without it, the page shows an automatic alert from the Open-Meteo forecast when rain, strong wind, fog or extreme heat is expected.
Reader questions: the form at /soru/ posts to `functions/api/soru.js`, stored in the KV namespace bound as `SORULAR`.

Content rules: informative and positive Dubai news only, Turkish, one official or reputable source per item.

## Arama motorları
- Google Search Console: alan adı mülkü `merhabadubai.com` (ahmetcansurer@gmail.com), DNS TXT ile doğrulandı; sitemap gönderildi (9 Ara 2026).
- IndexNow (Bing, Yandex vb.): main dalına içerik push edilince GitHub Actions (.github/workflows/indexnow.yml) 2 dk bekleyip `indexnow.py` ile otomatik bildirir.
