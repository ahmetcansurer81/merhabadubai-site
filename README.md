# merhabadubai.com

Static site on Cloudflare Pages, deployed from `main` (every push deploys). Images are served through
Cloudflare Image Transformations (`/cdn-cgi/image/...`) from Higgsfield result URLs.

## Daily update
1. Add `content/days/YYYY-MM-DD.json` (format below).
2. Run `python3 build.py` (stdlib only). It regenerates `index.html`, `gun/`, `haber/`, `rehber/`, `sitemap.xml`.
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
- `body`: 2-4 short paragraphs in your own words. No copied article text or photos.

Guides live in `content/guides.json` (grouped by `category`; `widget: "imsakiye"` adds the live Ramadan timetable).
Events: `content/events.json` — keep upcoming events only (`start`/`end` ISO dates, `dateLabel`, `title`, `place`, `text`, `tag`, `url`); past ones are hidden automatically.
Places: `content/places.json` — Turkish restaurants and businesses (`name`, `area`, `text`, `q` = Google Maps search text).
Fuel prices: `content/fuel.json` — update on the 1st of each month (UAE Fuel Price Committee announces on the last day of the month): `updated`, `monthLabel`, `prevLabel`, `prices` [[name, this month, last month]], `source`.
Weather alert: optional `"alert": {"title": "Hava uyarısı", "text": "..."}` in a day file shows a yellow band on the home page (use only for official NCM/Dubai Police warnings). Without it, the page shows an automatic alert from the Open-Meteo forecast when rain, strong wind, fog or extreme heat is expected.
Reader questions: the form at /soru/ posts to `functions/api/soru.js`, stored in the KV namespace bound as `SORULAR`.

Content rules: informative and positive Dubai news only, Turkish, one official or reputable source per item.
