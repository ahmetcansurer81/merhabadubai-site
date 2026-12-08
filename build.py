#!/usr/bin/env python3
"""Builds the static site from content/.

content/days/YYYY-MM-DD.json  -> one file per day (newest = home page)
content/guides.json           -> evergreen guide pages

Outputs: index.html, gun/<date>/, haber/<slug>/, rehber/, rehber/<slug>/, sitemap.xml
Run: python3 build.py   (stdlib only)
"""
import html, json, os, re, shutil
from pathlib import Path

ROOT = Path(__file__).parent
SITE = "https://merhabadubai.com"
IG = "https://instagram.com/merhabadubai"
AYLAR = ["Ocak", "Şubat", "Mart", "Nisan", "Mayıs", "Haziran", "Temmuz", "Ağustos", "Eylül", "Ekim", "Kasım", "Aralık"]

e = lambda s: html.escape(str(s or ""), quote=True)


def img(url, w, h=None):
    """Cloudflare image transformation URL (resized, webp/avif)."""
    if not url:
        return ""
    if not url.startswith("http"):
        return url
    opts = f"width={w},quality=78,format=auto" + (f",height={h},fit=cover" if h else "")
    return f"/cdn-cgi/image/{opts}/{url}"


def srcset(url, widths, ratio=None):
    parts = []
    for w in widths:
        h = round(w / ratio) if ratio else None
        parts.append(f"{img(url, w, h)} {w}w")
    return ", ".join(parts)


def picture(url, alt, widths, sizes, ratio=None, eager=False, cls=""):
    if not url:
        return ""
    w0 = widths[len(widths) // 2]
    h0 = round(w0 / ratio) if ratio else None
    load = 'fetchpriority="high"' if eager else 'loading="lazy"'
    c = f' class="{cls}"' if cls else ""
    return (f'<img{c} src="{img(url, w0, h0)}" srcset="{srcset(url, widths, ratio)}" sizes="{sizes}" '
            f'alt="{e(alt)}" {load} decoding="async">')


def tarih_label(iso):
    y, m, d = iso.split("-")
    return f"{int(d)} {AYLAR[int(m) - 1]} {y}"


def kaynak(ad, url):
    return f'Kaynak: <a href="{e(url)}" target="_blank" rel="noopener">{e(ad)}</a>' if ad else ""


def layout(*, title, desc, path, body, og_img=None, jsonld=None, nav="", extra_head=""):
    canonical = SITE + path
    og = SITE + img(og_img, 1200, 630) if og_img and og_img.startswith("http") else SITE + "/og.png"
    ld = "".join(f'<script type="application/ld+json">{json.dumps(j, ensure_ascii=False)}</script>' for j in (jsonld or []))
    cur = lambda k: ' aria-current="page"' if nav == k else ""
    return f"""<!DOCTYPE html>
<html lang="tr">
<head>
<meta charset="UTF-8">
<meta name="viewport" content="width=device-width, initial-scale=1">
<title>{e(title)}</title>
<meta name="description" content="{e(desc)}">
<link rel="canonical" href="{canonical}">
<meta property="og:type" content="website">
<meta property="og:site_name" content="Merhaba Dubai">
<meta property="og:locale" content="tr_TR">
<meta property="og:title" content="{e(title)}">
<meta property="og:description" content="{e(desc)}">
<meta property="og:url" content="{canonical}">
<meta property="og:image" content="{og}">
<meta name="twitter:card" content="summary_large_image">
<meta name="theme-color" content="#3B1460">
<link rel="icon" href="/favicon.png">
<link rel="apple-touch-icon" href="/apple-touch-icon.png">
<link rel="preload" href="/barlow-condensed-latin-800-normal.woff2" as="font" type="font/woff2" crossorigin>
<link rel="preload" href="/barlow-latin-400-normal.woff2" as="font" type="font/woff2" crossorigin>
<link rel="stylesheet" href="/style.css?v={VERSION}">
{extra_head}{ld}
</head>
<body>
<a class="skip" href="#icerik">İçeriğe geç</a>
<header class="top">
  <div class="wrap">
    <a class="logo" href="/" aria-label="Merhaba Dubai ana sayfa"><img src="/logo-white.png" alt="Merhaba Dubai" width="66" height="50"></a>
    <nav class="nav" aria-label="Ana menü"><a href="/"{cur("bugun")}>Bugün</a><a href="/rehber/"{cur("rehber")}>Rehberler</a></nav>
  </div>
</header>
{body}
<section class="takip">
  <div class="wrap">
    <div>
      <strong>Her sabah Instagram'da</strong>
      <p>Günün bilgisini story ve post olarak paylaşıyoruz.</p>
    </div>
    <a class="btn" href="{IG}" target="_blank" rel="noopener">Instagram'da takip et</a>
  </div>
</section>
<footer>
  <div class="wrap">
    <img src="/logo-white.png" alt="Merhaba Dubai" width="58" height="44">
    <p class="not">Bilgiler resmi kurumlardan ve haber kaynaklarından derlenir, her içerikte kaynağı yazılıdır. Önemli bir karar vermeden önce ilgili kurumun güncel duyurusunu kontrol et.</p>
    <a href="mailto:info@merhabadubai.com">info@merhabadubai.com</a>
    <p class="kucuk">Hava durumu: Open-Meteo · Döviz kuru: <a href="https://www.exchangerate-api.com" rel="noopener">Rates by Exchange Rate API</a> · Namaz vakitleri: AlAdhan, yaklaşık değerlerdir.</p>
  </div>
</footer>
<script src="/panel.js?v={VERSION}" defer></script>
</body>
</html>
"""


ORG = {"@type": "Organization", "name": "Merhaba Dubai", "url": SITE + "/", "logo": SITE + "/logo.png", "sameAs": [IG]}


def serit(day):
    return f"""<div class="serit" aria-label="Dubai'de şu an">
  <div class="wrap">
    <div class="h tarih"><b>{e(day["dateLabel"])}</b></div>
    <div class="h" id="s-hava"><span class="t">Hava</span><b>–</b></div>
    <div class="h" id="s-vakit"><span class="t">Ezan</span><b>–</b></div>
    <div class="h" id="s-kur"><span class="t">1 AED</span><b>–</b></div>
  </div>
</div>"""


def sidebar(day, guides):
    up = "".join(f"<li><span>{e(u['title'])}</span><span>{e(u['date'])}</span></li>" for u in day.get("upcoming", []))
    return f"""<aside>
    <div class="panel" id="p-vakit">
      <h2>Namaz vakitleri</h2>
      <ul id="vakitler"><li><span>Yükleniyor</span><span></span></li></ul>
      <p class="not">Dubai için yaklaşık vakitler.</p>
    </div>
    <div class="panel">
      <h2>Yaklaşan tarihler</h2>
      <ul>{up}</ul>
    </div>
    <div class="panel acik">
      <h2>Acil numaralar</h2>
      <ul>
        <li><span>Polis</span><span><a href="tel:999">999</a></span></li>
        <li><span>Ambulans</span><span><a href="tel:998">998</a></span></li>
        <li><span>İtfaiye</span><span><a href="tel:997">997</a></span></li>
        <li><span>Dubai Polisi, acil olmayan</span><span><a href="tel:901">901</a></span></li>
        <li><span>RTA çağrı merkezi</span><span><a href="tel:8009090">800 9090</a></span></li>
      </ul>
    </div>
  </aside>"""


def rehber_kart(g, sizes="(max-width:620px) 100vw, 270px"):
    return f"""<a class="rkart" href="/rehber/{g['slug']}/">
      <div class="foto">{picture(g.get('image'), g['title'], [320, 480, 720], sizes, ratio=4/3)}</div>
      <div class="kat">Rehber</div>
      <h3>{e(g['title'])}</h3>
    </a>"""


def day_page(day, all_days, guides, is_home):
    b = day["banner"]
    items = day.get("items", [])
    rows = []
    for n, i in enumerate(items):
        one = n == 0
        pic = picture(i.get("image"), i["title"], [480, 800, 1200] if one else [240, 360, 480],
                      "(max-width:960px) 100vw, 740px" if one else "(max-width:620px) 112px, 232px",
                      ratio=16/9 if one else 3/2)
        rows.append(f"""<article class="haber{' one' if one else ''}">
      <a class="foto" href="/haber/{i['slug']}/" tabindex="-1" aria-hidden="true">{pic}</a>
      <div>
        <div class="kat">{e(i['tag'])}</div>
        <h3><a href="/haber/{i['slug']}/">{e(i['title'])}</a></h3>
        <p>{e(i['text'])}</p>
        <div class="kaynak">{kaynak(i.get('source'), i.get('url'))}</div>
      </div>
    </article>""")
    others = [d for d in all_days if d["date"] != day["date"]][:14]
    arsiv = ""
    if others or not is_home:
        links = ([] if is_home else ['<a href="/">Bugün</a>']) + [f'<a href="/gun/{d["date"]}/">{e(tarih_label(d["date"]))}</a>' for d in others]
        arsiv = f'<p class="arsiv">Önceki günler: {" ".join(links)}</p>'
    hero_img = picture(b.get("image"), "", [800, 1400, 2000], "100vw", ratio=None, eager=True, cls="bg")
    body = f"""{serit(day)}
<section class="hero">
  {hero_img}
  <div class="wrap">
    <div class="kat">{e(b.get('tag'))}</div>
    <h1><a href="/haber/{b['slug']}/">{e(b['title'])}</a></h1>
    <p>{e(b.get('text'))}</p>
    <div class="alt">{kaynak(b.get('source'), b.get('url'))}</div>
  </div>
</section>
<main class="wrap ana" id="icerik">
  <section>
    <p class="selam">{e(day.get('greeting'))}</p>
    <h2 class="bolum">Bugün Dubai'de</h2>
    {''.join(rows)}
    {arsiv}
  </section>
  {sidebar(day, guides)}
</main>
<section class="wrap rehberler" aria-labelledby="rh">
  <div class="ust"><h2 class="bolum" id="rh">Dubai rehberi</h2><a href="/rehber/">Tüm rehberler</a></div>
  <div class="izgara">{''.join(rehber_kart(g) for g in guides[:4])}</div>
</section>"""
    path = "/" if is_home else f"/gun/{day['date']}/"
    title = ("Merhaba Dubai · Dubai'de bugün bilmen gerekenler" if is_home
             else f"{tarih_label(day['date'])}: Dubai'de o gün · Merhaba Dubai")
    desc = ("Dubai'de yaşayan ve Dubai'ye gelen Türkler için her sabah güncellenen bilgiler: etkinlikler, ulaşım, tatiller, resmi duyurular ve rehberler."
            if is_home else f"{tarih_label(day['date'])} tarihli Dubai bilgileri: " + "; ".join(i['title'] for i in [b] + items)[:150])
    ld = [{"@context": "https://schema.org", "@type": "WebSite", "name": "Merhaba Dubai", "url": SITE + "/", "inLanguage": "tr", "publisher": ORG},
          {"@context": "https://schema.org", "@type": "ItemList", "itemListElement": [
              {"@type": "ListItem", "position": n + 1, "url": f"{SITE}/haber/{i['slug']}/", "name": i["title"]} for n, i in enumerate([b] + items)]}]
    pre = f'<link rel="preload" as="image" href="{img(b.get("image"), 1400)}" imagesrcset="{srcset(b.get("image"), [800, 1400, 2000])}" imagesizes="100vw">\n' if b.get("image") else ""
    return layout(title=title, desc=desc, path=path, body=body, og_img=b.get("image"), jsonld=ld, nav="bugun" if is_home else "", extra_head=pre)


def article_page(a, day, guides):
    siblings = [x for x in [day["banner"]] + day.get("items", []) if x["slug"] != a["slug"]]
    paras = a.get("body") or [a["text"]]
    path = f"/haber/{a['slug']}/"
    body = f"""<div class="makale"><nav class="yol" aria-label="Konum"><a href="/">Ana sayfa</a> / <a href="/gun/{day['date']}/">{e(tarih_label(day['date']))}</a></nav></div>
<main id="icerik">
  <article>
    <div class="makale">
      <header>
        <div class="kat">{e(a.get('tag'))}</div>
        <h1>{e(a['title'])}</h1>
        <p class="ozet">{e(a['text'])}</p>
        <p class="meta"><time datetime="{day['date']}">{e(tarih_label(day['date']))}</time> · Merhaba Dubai</p>
      </header>
    </div>
    <figure class="kapak">{picture(a.get('image'), a['title'], [800, 1200, 1800], "(max-width:1100px) 100vw, 1044px", ratio=16/9, eager=True)}</figure>
    <div class="makale icerik">
      {''.join(f'<p>{e(p)}</p>' for p in paras)}
      <p class="kaynakkutu">{kaynak(a.get('source'), a.get('url'))}. Görsel temsilidir.</p>
    </div>
  </article>
  <section class="devam">
    <h2 class="bolum">O gün başka neler vardı</h2>
    <ul>{''.join(f'<li><a href="/haber/{s["slug"]}/">{e(s["title"])}<span>{e(s.get("tag"))}</span></a></li>' for s in siblings)}</ul>
  </section>
  <section class="wrap rehberler" aria-labelledby="rh">
    <div class="ust"><h2 class="bolum" id="rh">Dubai rehberi</h2><a href="/rehber/">Tüm rehberler</a></div>
    <div class="izgara">{''.join(rehber_kart(g) for g in guides[:4])}</div>
  </section>
</main>"""
    ld = [{"@context": "https://schema.org", "@type": "NewsArticle", "headline": a["title"], "description": a["text"],
           "datePublished": day["date"] + "T06:00:00+04:00", "dateModified": day["date"] + "T06:00:00+04:00",
           "inLanguage": "tr", "mainEntityOfPage": SITE + path,
           "image": [SITE + img(a.get("image"), 1200, 675)] if a.get("image") else [SITE + "/og.png"],
           "author": ORG, "publisher": ORG, "isBasedOn": a.get("url")},
          {"@context": "https://schema.org", "@type": "BreadcrumbList", "itemListElement": [
              {"@type": "ListItem", "position": 1, "name": "Ana sayfa", "item": SITE + "/"},
              {"@type": "ListItem", "position": 2, "name": tarih_label(day["date"]), "item": f"{SITE}/gun/{day['date']}/"},
              {"@type": "ListItem", "position": 3, "name": a["title"], "item": SITE + path}]}]
    return layout(title=f"{a['title']} · Merhaba Dubai", desc=a["text"][:158], path=path, body=body,
                  og_img=a.get("image"), jsonld=ld)


def guide_section(s):
    out = [f"<h2>{e(s['h'])}</h2>"]
    for p in s.get("p", []):
        out.append(f"<p>{e(p)}</p>")
    if s.get("steps"):
        out.append("<ol>" + "".join(f"<li>{e(x)}</li>" for x in s["steps"]) + "</ol>")
    if s.get("table"):
        t = s["table"]
        out.append("<table><thead><tr>" + "".join(f"<th>{e(h)}</th>" for h in t["head"]) + "</tr></thead><tbody>" +
                   "".join("<tr>" + "".join(f"<td>{e(c)}</td>" for c in r) + "</tr>" for r in t["rows"]) + "</tbody></table>")
    if s.get("list"):
        out.append("<dl>" + "".join(f"<dt>{e(a)}</dt><dd>{e(b)}</dd>" for a, b in s["list"]) + "</dl>")
    # put paragraphs after tables if both exist (paragraph is a note)
    if s.get("table") and s.get("p"):
        out = [out[0]] + out[1 + len(s["p"]):] + out[1:1 + len(s["p"])]
    return "".join(out)


def guide_page(g, guides):
    path = f"/rehber/{g['slug']}/"
    others = [x for x in guides if x["slug"] != g["slug"]]
    body = f"""<div class="makale"><nav class="yol" aria-label="Konum"><a href="/">Ana sayfa</a> / <a href="/rehber/">Rehberler</a></nav></div>
<main id="icerik">
  <article>
    <div class="makale">
      <header>
        <div class="kat">Rehber</div>
        <h1>{e(g['title'])}</h1>
        <p class="ozet">{e(g['intro'])}</p>
        <p class="meta">Son kontrol: <time datetime="{g['updated']}">{e(g['updatedLabel'])}</time></p>
      </header>
    </div>
    <figure class="kapak">{picture(g.get('image'), g['title'], [800, 1200, 1800], "(max-width:1100px) 100vw, 1044px", ratio=16/9, eager=True)}</figure>
    <div class="makale icerik">
      {''.join(guide_section(s) for s in g['sections'])}
      <div class="ipucu"><h2>İşine yarayacak ipuçları</h2><ul>{''.join(f'<li>{e(t)}</li>' for t in g.get('tips', []))}</ul></div>
      <p class="kaynakkutu">Kaynaklar: {', '.join(f'<a href="{e(s["url"])}" target="_blank" rel="noopener">{e(s["name"])}</a>' for s in g.get('sources', []))}. Ücret ve kurallar değişebilir; işlem yapmadan önce ilgili kurumun sitesinden kontrol et.</p>
    </div>
  </article>
  <section class="devam">
    <h2 class="bolum">Diğer rehberler</h2>
    <ul>{''.join(f'<li><a href="/rehber/{o["slug"]}/">{e(o["title"])}<span>Rehber</span></a></li>' for o in others)}</ul>
  </section>
</main>"""
    ld = [{"@context": "https://schema.org", "@type": "Article", "headline": g["title"], "description": g["description"],
           "dateModified": g["updated"], "inLanguage": "tr", "mainEntityOfPage": SITE + path,
           "image": [SITE + img(g.get("image"), 1200, 675)], "author": ORG, "publisher": ORG},
          {"@context": "https://schema.org", "@type": "BreadcrumbList", "itemListElement": [
              {"@type": "ListItem", "position": 1, "name": "Ana sayfa", "item": SITE + "/"},
              {"@type": "ListItem", "position": 2, "name": "Rehberler", "item": SITE + "/rehber/"},
              {"@type": "ListItem", "position": 3, "name": g["title"], "item": SITE + path}]}]
    return layout(title=f"{g['title']} · Merhaba Dubai", desc=g["description"], path=path, body=body,
                  og_img=g.get("image"), jsonld=ld, nav="rehber")


def guides_index(guides):
    cards = "".join(f"""<a class="rkart" href="/rehber/{g['slug']}/">
      <div class="foto">{picture(g.get('image'), g['title'], [480, 720, 1000], "(max-width:620px) 100vw, 540px", ratio=4/3)}</div>
      <div class="kat">Son kontrol: {e(g['updatedLabel'])}</div>
      <h3>{e(g['title'])}</h3>
      <p>{e(g['description'])}</p>
    </a>""" for g in guides)
    body = f"""<section class="sayfabas"><div class="wrap"><h1>Dubai rehberi</h1><p>Dubai'de yaşarken en çok sorulan işlerin Türkçe, adım adım anlatımı. Her rehberi düzenli olarak resmi kaynaklardan kontrol ediyoruz.</p></div></section>
<main class="wrap liste" id="icerik"><div class="izgara">{cards}</div></main>"""
    return layout(title="Dubai rehberi: Emirates ID, ehliyet, metro, plajlar · Merhaba Dubai",
                  desc="Dubai'de yaşayan Türkler için Türkçe rehberler: Emirates ID, Türk ehliyetini çevirme, Dubai Metro ve Nol kart, ücretsiz plajlar.",
                  path="/rehber/", body=body, nav="rehber",
                  jsonld=[{"@context": "https://schema.org", "@type": "CollectionPage", "name": "Dubai rehberi", "url": SITE + "/rehber/", "inLanguage": "tr", "publisher": ORG}])


def write(rel, text):
    p = ROOT / rel
    p.parent.mkdir(parents=True, exist_ok=True)
    p.write_text(text, encoding="utf-8")


VERSION = "1"


def main():
    global VERSION
    days = [json.loads(p.read_text(encoding="utf-8")) for p in sorted((ROOT / "content/days").glob("*.json"), reverse=True)]
    guides = json.loads((ROOT / "content/guides.json").read_text(encoding="utf-8"))
    VERSION = days[0]["date"].replace("-", "")
    for d in ("gun", "haber", "rehber"):
        shutil.rmtree(ROOT / d, ignore_errors=True)

    seen = set()
    urls = [(SITE + "/", days[0]["date"], "daily", "1.0"), (SITE + "/rehber/", max(g["updated"] for g in guides), "weekly", "0.8")]
    write("index.html", day_page(days[0], days, guides, True))
    for day in days:
        write(f"gun/{day['date']}/index.html", day_page(day, days, guides, False))
        urls.append((f"{SITE}/gun/{day['date']}/", day["date"], "never", "0.4"))
        for a in [day["banner"]] + day.get("items", []):
            if a["slug"] in seen:
                raise SystemExit(f"duplicate slug: {a['slug']}")
            seen.add(a["slug"])
            write(f"haber/{a['slug']}/index.html", article_page(a, day, guides))
            urls.append((f"{SITE}/haber/{a['slug']}/", day["date"], "monthly", "0.7"))
    write("rehber/index.html", guides_index(guides))
    for g in guides:
        write(f"rehber/{g['slug']}/index.html", guide_page(g, guides))
        urls.append((f"{SITE}/rehber/{g['slug']}/", g["updated"], "monthly", "0.9"))

    sm = ['<?xml version="1.0" encoding="UTF-8"?>', '<urlset xmlns="http://www.sitemaps.org/schemas/sitemap/0.9">']
    sm += [f"<url><loc>{u}</loc><lastmod>{m}</lastmod><changefreq>{c}</changefreq><priority>{p}</priority></url>" for u, m, c, p in urls]
    sm.append("</urlset>")
    write("sitemap.xml", "\n".join(sm) + "\n")
    write("robots.txt", f"User-agent: *\nAllow: /\n\nSitemap: {SITE}/sitemap.xml\n")
    write("404.html", layout(title="Sayfa bulunamadı · Merhaba Dubai", desc="Aradığın sayfa bulunamadı.", path="/404",
                             body='<section class="sayfabas"><div class="wrap"><h1>Bu sayfa yok</h1><p>Adres değişmiş ya da yanlış yazılmış olabilir. <a href="/" style="color:#fff">Bugünün bilgilerine dön</a>.</p></div></section>'))
    print(f"built: {len(days)} days, {len(seen)} articles, {len(guides)} guides, {len(urls)} urls")


if __name__ == "__main__":
    main()
