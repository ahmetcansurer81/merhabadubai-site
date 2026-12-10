#!/usr/bin/env python3
"""Builds the static site from content/.

content/days/YYYY-MM-DD.json  -> one file per day (newest = home page)
content/guides.json           -> evergreen guide pages

Outputs: index.html, gun/<date>/, bilgi/<slug>/, rehber/, rehber/<slug>/, sitemap.xml
Run: python3 build.py   (stdlib only)
"""
import html, json, os, re, shutil
from pathlib import Path

ROOT = Path(__file__).parent
SITE = "https://merhabadubai.com"
FB = "https://www.facebook.com/profile.php?id=1399817753225465"
AYLAR = ["Ocak", "Şubat", "Mart", "Nisan", "Mayıs", "Haziran", "Temmuz", "Ağustos", "Eylül", "Ekim", "Kasım", "Aralık"]

e = lambda s: html.escape(str(s or ""), quote=True)


# Hosts enabled in Cloudflare Images > Transformations (Sources)
CF_OK = ("https://d8j0ntlcm91z4.cloudfront.net/user_2wC5SBsajZjVfypT6j64QkMJsx4/",)


def img(url, w, h=None):
    """Cloudflare image transformation URL (resized, webp/avif)."""
    if not url:
        return ""
    if not url.startswith("http"):
        return url
    if not url.startswith(CF_OK):
        return url  # host not enabled for Cloudflare transformations: serve as is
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
            f'alt="{e(alt)}" {load} decoding="async" '
            f'onerror="this.onerror=null;this.removeAttribute(\'srcset\');this.src=\'{e(url)}\'">')


def faq_html(faq):
    if not faq:
        return ""
    return ('<section class="sss"><h2>Sık sorulanlar</h2>' + "".join(
        f'<details><summary>{e(q)}</summary><p>{e(a)}</p></details>' for q, a in faq) + "</section>")


def faq_ld(faq):
    return {"@context": "https://schema.org", "@type": "FAQPage", "mainEntity": [
        {"@type": "Question", "name": q, "acceptedAnswer": {"@type": "Answer", "text": a}} for q, a in faq]}


def tarih_label(iso):
    y, m, d = iso.split("-")
    return f"{int(d)} {AYLAR[int(m) - 1]} {y}"


def kaynak(ad, url):
    return f'Kaynak: <a href="{e(url)}" target="_blank" rel="noopener">{e(ad)}</a>' if ad else ""


def layout(*, title, desc, path, body, og_img=None, jsonld=None, nav="", extra_head="", ust="", hero=False):
    canonical = SITE + path
    og = SITE + img(og_img, 1200, 630) if og_img and og_img.startswith("http") else SITE + "/og.png"
    ld = "".join(f'<script type="application/ld+json">{json.dumps(j, ensure_ascii=False)}</script>' for j in (jsonld or []))
    cur = lambda k: ' aria-current="page"' if nav == k else ""
    return f"""<!DOCTYPE html>
<html lang="tr" class="cam{" hero-var" if hero else ""}">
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
<link rel="stylesheet" href="/glass.css?v={VERSION}">
<link rel="preconnect" href="https://api.open-meteo.com" crossorigin>
<link rel="preconnect" href="https://open.er-api.com" crossorigin>
<link rel="dns-prefetch" href="https://api.gold-api.com">
<link rel="dns-prefetch" href="https://marine-api.open-meteo.com">
{extra_head}{ld}
</head>
<body>
<a class="skip" href="#icerik">İçeriğe geç</a>
<div class="ust-cam">
<header class="top">
  <div class="wrap">
    <a class="logo" href="/" aria-label="Merhaba Dubai ana sayfa"><img src="/logo-white.png" alt="Merhaba Dubai" width="66" height="50"></a>
    <nav class="nav" aria-label="Ana menü"><a href="/"{cur("bugun")}>Bugün</a><a href="/rehber/"{cur("rehber")}>Rehberler</a><a href="/etkinlikler/"{cur("etkinlik")}>Etkinlikler</a><a href="/mekanlar/"{cur("mekan")}>Mekânlar</a><a href="/piyasa/"{cur("piyasa")}>Altın ve döviz</a><a href="/araclar/"{cur("araclar")}>Hesapla</a><a href="/soru/"{cur("soru")}>Soru sor</a></nav>
  </div>
</header>
{ust}</div>
{body}
<section class="takip">
  <div class="wrap">
    <div>
      <strong>Her sabah Facebook'ta</strong>
      <p>Her sabah Dubai'de işine yarayacak rehberleri story ve post olarak paylaşıyoruz.</p>
    </div>
    <a class="btn" href="{FB}" target="_blank" rel="noopener">Facebook'ta takip et</a>
  </div>
</section>
<footer>
  <div class="wrap">
    <img src="/logo-white.png" alt="Merhaba Dubai" width="58" height="44">
    <p class="not">Merhaba Dubai, Dubai'de yaşayan Türkler için Türkçe pratik yaşam rehberidir; haber yayını yapmaz. Rehberlerdeki bilgiler resmi kurumlardan derlenir ve kaynağı yazılıdır. Önemli bir karar vermeden önce ilgili kurumun güncel bilgisini kontrol et.</p>
    <p class="kucuk"><a href="/maaslar/">Dubai maaşları</a> · <a href="/kira-fiyatlari/">Dubai kira fiyatları</a> · <a href="/araclar/">Hesapla</a> · <a href="/rehber/">Rehberler</a></p>
    <a href="mailto:info@merhabadubai.com">info@merhabadubai.com</a>
    <p class="kucuk">Hava durumu: Open-Meteo · Döviz kuru: <a href="https://www.exchangerate-api.com" rel="noopener">Rates by Exchange Rate API</a></p>
    <p class="kucuk">Merhaba Dubai, ACS Creative FZE LLC'nin bir markasıdır. Ajman NuVentures Centre Free Zone, lisans no. 2628915640888.</p>
  </div>
</footer>
<script src="/panel.js?v={VERSION}" defer></script>
</body>
</html>
"""


ORG = {"@type": "Organization", "name": "Merhaba Dubai", "url": SITE + "/", "logo": SITE + "/logo.png", "email": "info@merhabadubai.com", "sameAs": [FB], "parentOrganization": {"@type": "Organization", "name": "ACS Creative FZE LLC", "address": {"@type": "PostalAddress", "addressLocality": "Ajman", "addressCountry": "AE"}}}


def serit(day):
    return f"""<div class="serit" aria-label="Dubai'de şu an">
  <div class="wrap">
    <a class="h" id="s-kur" href="/piyasa/"><span class="t">1 AED</span><b>–</b></a>
    <a class="h" id="s-altin" href="/piyasa/"><span class="t">Altın 22K</span><b>–</b></a>
    <a class="h" id="s-benzin" href="/piyasa/"><span class="t">Benzin 98</span><b>{str(next((p[1] for p in FUEL.get("prices", []) if p[0] == "Super 98"), "")).replace(".", ",")} AED</b></a>
    <div class="h" id="s-deniz" hidden><span class="t">Deniz</span><b>–</b></div>
    <div class="h" id="s-gunes" hidden><span class="t">Gün batımı</span><b>–</b></div>
    <div class="h" id="s-hava"><span class="t">Hava</span><b>–</b></div>
    <div class="h" id="s-saat"><span class="t">Dubai saati · TR+1</span><b>–</b></div>
    <div class="h tarih"><span class="t">Bugün</span><b>{e(day["dateLabel"])}</b></div>
  </div>
</div>
<div class="uyari" id="uyari"{"" if day.get("alert") else " hidden"}><div class="wrap"><b>{e((day.get("alert") or {}).get("title", "Hava uyarısı"))}</b> <span id="uyari-metin">{e((day.get("alert") or {}).get("text", ""))}</span></div></div>"""


def sidebar(day, guides):
    ev = upcoming_events()[:3]
    evp = ""
    if ev:
        evp = '<div class="panel acik"><h2>Bu hafta</h2><ul>' + "".join(
            f'<li><span><a href="/etkinlikler/">{e(x["title"])}</a></span><span>{e(x["dateLabel"])}</span></li>' for x in ev) + '</ul><p class="not"><a href="/etkinlikler/">Tüm etkinlikler</a></p></div>'
    up = "".join(f"<li><span>{e(u['title'])}</span><span>{e(u['date'])}</span></li>" for u in day.get("upcoming", []))
    return f"""<aside>
    {evp}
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


def rehber_kart(g, sizes="(max-width:620px) 68vw, 270px"):
    return f"""<a class="rkart" href="/rehber/{g['slug']}/">
      <div class="foto">{picture(g.get('image'), g['title'], [320, 480, 720], sizes, ratio=4/3)}</div>
      <div class="kat">{e(g.get('category', 'Rehber'))}</div>
      <h3>{e(g.get('short') or g['title'])}</h3>
    </a>"""


def day_page(day, all_days, guides, is_home):
    b = day["banner"]
    items = day.get("items", [])
    rows = []
    for n, i in enumerate(items):
        one = n == 0
        pic = picture(i.get("image"), i["title"], [480, 800, 1200] if one else [240, 480, 800],
                      "(max-width:620px) 84vw, (max-width:960px) 100vw, 740px" if one else "(max-width:620px) 84vw, 232px",
                      ratio=16/9 if one else 3/2)
        rows.append(f"""<article class="bilgi{' one' if one else ''}">
      <a class="foto" href="/bilgi/{i['slug']}/" tabindex="-1" aria-hidden="true">{pic}</a>
      <div>
        <div class="kat">{e(i['tag'])}</div>
        <h3><a href="/bilgi/{i['slug']}/">{e(i['title'])}</a></h3>
        <p>{e(i['text'])}</p>
        <div class="kaynak">{kaynak(i.get('source'), i.get('url'))}</div>
      </div>
    </article>""")
    others = [d for d in all_days if d["date"] != day["date"]][:14]
    arsiv = ""
    if others or not is_home:
        links = ([] if is_home else ['<a href="/">Bugün</a>']) + [f'<a href="/gun/{d["date"]}/">{e(tarih_label(d["date"]))}</a>' for d in others]
        arsiv = f'<p class="arsiv">Önceki günler: {" ".join(links)}</p>'
    hero_img = picture(b.get("image"), "", [480, 800, 1400, 2000], "(max-width:620px) 70vw, 100vw", ratio=None, eager=True, cls="bg")
    body = f"""<section class="hero">
  {hero_img}
  <div class="wrap"><div class="icerikcam">
    <div class="kat">{e(b.get('tag'))}</div>
    <h1><a href="/bilgi/{b['slug']}/">{e(b['title'])}</a></h1>
    <p>{e(b.get('text'))}</p>
    <div class="alt">{kaynak(b.get('source'), b.get('url'))}</div>
  </div></div>
</section>
<main class="wrap ana" id="icerik">
  <section>
    <p class="selam">{e(day.get('greeting'))}</p>
    <h2 class="bolum">Bugün işine yarayacaklar</h2>
    <div class="akis" id="akis">{''.join(rows)}</div>
    <div class="akis-nokta" id="akis-nokta" aria-hidden="true"></div>
    {arsiv}
  </section>
  {sidebar(day, guides)}
</main>
<section class="wrap rehberler" aria-labelledby="tr">
  <div class="ust"><h2 class="bolum" id="tr">Türklere özel</h2><a href="/rehber/">Tüm rehberler</a></div>
  <div class="izgara">{''.join(rehber_kart(g) for g in by_slugs(guides, TURK))}{mekan_kart()}</div>
</section>
<section class="wrap rehberler" aria-labelledby="rh">
  <div class="ust"><h2 class="bolum" id="rh">Dubai rehberi</h2><a href="/rehber/">Tüm rehberler</a></div>
  <div class="izgara">{''.join(rehber_kart(g) for g in by_slugs(guides, FEATURED))}</div>
</section>"""
    path = "/" if is_home else f"/gun/{day['date']}/"
    title = ("Merhaba Dubai · Dubai'de yaşayan Türkler için günlük Türkçe rehber" if is_home
             else f"{tarih_label(day['date'])} rehberi: Dubai'de işine yarayacaklar · Merhaba Dubai")
    desc = ("Dubai'de yaşayan ve Dubai'ye gelen Türkler için pratik yaşam rehberi: resmi işlemler nasıl yapılır, etkinlikler, ulaşım, tatil planı ve ipuçları."
            if is_home else f"{tarih_label(day['date'])} Dubai rehberi: " + "; ".join(i['title'] for i in [b] + items)[:150])
    ld = [{"@context": "https://schema.org", "@type": "WebSite", "name": "Merhaba Dubai", "url": SITE + "/", "inLanguage": "tr", "publisher": ORG},
          {"@context": "https://schema.org", "@type": "ItemList", "itemListElement": [
              {"@type": "ListItem", "position": n + 1, "url": f"{SITE}/bilgi/{i['slug']}/", "name": i["title"]} for n, i in enumerate([b] + items)]}]
    pre = f'<link rel="preload" as="image" fetchpriority="high" href="{img(b.get("image"), 1400)}" imagesrcset="{srcset(b.get("image"), [480, 800, 1400, 2000])}" imagesizes="(max-width:620px) 70vw, 100vw">\n' if b.get("image") else ""
    return layout(title=title, desc=desc, path=path, body=body, og_img=b.get("image"), jsonld=ld, nav="bugun" if is_home else "", extra_head=pre, ust=serit(day), hero=True)


def rehber_link(html, guides):
    """Turn /rehber/<slug>/ mentions in body text into links titled with the guide name."""
    titles = {g["slug"]: g["title"] for g in guides}
    return re.sub(r"/rehber/([a-z0-9-]+)/",
                  lambda m: f'<a href="/rehber/{m.group(1)}/">{e(titles[m.group(1)])}</a>' if m.group(1) in titles else m.group(0),
                  html)


def article_page(a, day, guides):
    siblings = [x for x in [day["banner"]] + day.get("items", []) if x["slug"] != a["slug"]]
    paras = a.get("body") or [a["text"]]
    path = f"/bilgi/{a['slug']}/"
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
      {''.join(f'<p>{rehber_link(e(p), guides)}</p>' for p in paras)}
      <p class="kaynakkutu">{kaynak(a.get('source'), a.get('url'))}. Görsel temsilidir.</p>
    </div>
  </article>
  <section class="devam">
    <h2 class="bolum">O gün başka neler vardı</h2>
    <ul>{''.join(f'<li><a href="/bilgi/{s["slug"]}/">{e(s["title"])}<span>{e(s.get("tag"))}</span></a></li>' for s in siblings)}</ul>
  </section>
  <section class="wrap rehberler" aria-labelledby="rh">
    <div class="ust"><h2 class="bolum" id="rh">Dubai rehberi</h2><a href="/rehber/">Tüm rehberler</a></div>
    <div class="izgara">{''.join(rehber_kart(g) for g in by_slugs(guides, FEATURED))}</div>
  </section>
</main>"""
    ld = [{"@context": "https://schema.org", "@type": "Article", "headline": a["title"], "description": a["text"],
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
    if s.get("links"):
        out.append('<p class="baglantilar">' + " ".join(f'<a href="{e(u)}">{e(t)}</a>' for t, u in s["links"]) + "</p>")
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
        <div class="kat">{e(g.get('category', 'Rehber'))}</div>
        <h1>{e(g['title'])}</h1>
        <p class="ozet">{e(g['intro'])}</p>
        <p class="meta">Son kontrol: <time datetime="{g['updated']}">{e(g['updatedLabel'])}</time></p>
      </header>
    </div>
    <figure class="kapak">{picture(g.get('image'), g['title'], [800, 1200, 1800], "(max-width:1100px) 100vw, 1044px", ratio=16/9, eager=True)}</figure>
    <div class="makale icerik">
      {IMSAKIYE if g.get('widget') == 'imsakiye' else ''}
      {''.join(guide_section(s) for s in g['sections'])}
      {faq_html(g.get('faq'))}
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
    if g.get("faq"):
        ld.append(faq_ld(g["faq"]))
    return layout(title=f"{g['title']} · Merhaba Dubai", desc=g["description"], path=path, body=body,
                  og_img=g.get("image"), jsonld=ld, nav="rehber")


def guides_index(guides):
    cats = []
    for g in guides:
        c = g.get("category", "Rehber")
        if c not in cats:
            cats.append(c)
    blocks = []
    for c in cats:
        cards = "".join(f"""<a class="rkart" href="/rehber/{g['slug']}/">
      <div class="foto">{picture(g.get('image'), g['title'], [480, 720, 1000], "(max-width:620px) 100vw, 540px", ratio=4/3)}</div>
      <div class="kat">Son kontrol: {e(g['updatedLabel'])}</div>
      <h3>{e(g['title'])}</h3>
      <p>{e(g['description'])}</p>
    </a>""" for g in guides if g.get("category", "Rehber") == c)
        blocks.append(f'<section class="grup"><h2 class="bolum">{e(c)}</h2><div class="izgara">{cards}</div></section>')
    body = f"""<section class="sayfabas"><div class="wrap"><h1>Dubai rehberi</h1><p>Dubai'de yaşarken en çok sorulan işlerin Türkçe, adım adım anlatımı. Her rehberi düzenli olarak resmi kaynaklardan kontrol ediyoruz.</p></div></section>
<main class="wrap liste" id="icerik">{''.join(blocks)}</main>"""
    return layout(title="Dubai rehberi: vize, ev, ulaşım, sağlık, konsolosluk · Merhaba Dubai",
                  desc="Dubai'de yaşayan Türkler için Türkçe rehberler: Emirates ID, ehliyet, ev kiralama ve Ejari, Golden Visa, sağlık sigortası, Salik, konsolosluk, Ramazan.",
                  path="/rehber/", body=body, nav="rehber",
                  jsonld=[{"@context": "https://schema.org", "@type": "CollectionPage", "name": "Dubai rehberi", "url": SITE + "/rehber/", "inLanguage": "tr", "publisher": ORG}])


def write(rel, text):
    p = ROOT / rel
    p.parent.mkdir(parents=True, exist_ok=True)
    p.write_text(text, encoding="utf-8")


FEATURED = ["dubai-vizesi-turk-vatandaslari", "dubaide-ev-kiralama-ve-ejari", "emirates-id-basvuru-ve-yenileme", "turk-ehliyetini-dubai-ehliyetine-cevirme"]
TURK = ["dubaiye-yeni-geldim-ilk-30-gun", "dubai-baskonsoloslugu-islemleri", "ramazan-2027-dubai-imsakiye"]
FUEL = {}
EVENTS = {"events": []}
PLACES = {"categories": []}
TODAY = "2026-01-01"
MEKAN_IMG = ""
ETKINLIK_IMG = ""

IMSAKIYE = """<div class="imsakiye" id="imsakiye" data-yil="1448" data-ay="9">
  <h2>Dubai imsakiyesi</h2>
  <p class="not">Yükleniyor. Vakitler AlAdhan hesaplamasıdır; resmi takvimle birkaç dakika fark olabilir.</p>
  <div class="tablo" id="imsakiye-tablo"></div>
</div>"""


def by_slugs(guides, slugs):
    m = {g["slug"]: g for g in guides}
    return [m[s] for s in slugs if s in m]


def upcoming_events():
    return [x for x in EVENTS.get("events", []) if x.get("end", x.get("start", "")) >= TODAY]


def gmaps(q):
    from urllib.parse import quote
    return "https://www.google.com/maps/search/?api=1&query=" + quote(q)


def mekan_kart():
    return f"""<a class="rkart" href="/mekanlar/">
      <div class="foto">{picture(MEKAN_IMG, "Türk mekânları", [320, 480, 720], "(max-width:620px) 68vw, 270px", ratio=4/3)}</div>
      <div class="kat">Türklere özel</div>
      <h3>Dubai'de Türk mekânları</h3>
    </a>"""


def events_page():
    evs = upcoming_events()
    rows = "".join(f"""<article class="etk">
      <div class="etk-tarih">{e(x['dateLabel'])}</div>
      <div>
        <div class="kat">{e(x.get('tag'))}</div>
        <h3>{e(x['title'])}</h3>
        <p class="yer">{e(x.get('place'))}</p>
        <p>{e(x.get('text'))}</p>
        <p class="kaynak"><a href="{e(x.get('url'))}" target="_blank" rel="noopener">Ayrıntılar</a></p>
      </div>
    </article>""" for x in evs) or '<p class="selam">Şu an listede yaklaşan etkinlik yok. Yarın tekrar bak.</p>'
    body = f"""<section class="sayfabas"><div class="wrap"><h1>Dubai'de bu hafta</h1><p>{e(EVENTS.get('intro'))}</p></div></section>
<main class="wrap tekkolon" id="icerik">{rows}
  <p class="arsiv">Son güncelleme: {e(tarih_label(EVENTS.get('updated', TODAY)))}. Etkinliğini eklemek ister misin? <a href="/soru/">Bize yaz</a>.</p>
</main>"""
    ld = [{"@context": "https://schema.org", "@type": "Event", "name": x["title"], "startDate": x["start"], "endDate": x.get("end", x["start"]),
           "eventAttendanceMode": "https://schema.org/OfflineEventAttendanceMode", "eventStatus": "https://schema.org/EventScheduled",
           "location": {"@type": "Place", "name": x.get("place", "Dubai"), "address": {"@type": "PostalAddress", "addressLocality": "Dubai", "addressCountry": "AE"}},
           "description": x.get("text", ""), "url": x.get("url")} for x in evs]
    return layout(title="Dubai'de bu hafta: etkinlik takvimi · Merhaba Dubai",
                  desc="Dubai'de bu hafta ne yapılır? Festivaller, konserler, spor ve aile etkinlikleri Türkçe, her gün güncel.",
                  path="/etkinlikler/", body=body, nav="etkinlik", og_img=ETKINLIK_IMG, jsonld=ld)


def places_page():
    blocks = []
    for c in PLACES.get("categories", []):
        items = "".join(f"""<li class="mekan">
          <div><h3>{e(x['name'])}</h3><p class="yer">{e(x.get('area'))}</p><p>{e(x.get('text'))}</p></div>
          <a class="harita" href="{gmaps(x.get('q') or x['name'] + ' Dubai')}" target="_blank" rel="noopener">Haritada aç</a>
        </li>""" for x in c.get("places", []))
        blocks.append(f'<section class="grup"><h2 class="bolum">{e(c["name"])}</h2><ul class="mekanlar">{items}</ul></section>')
    body = f"""<section class="sayfabas"><div class="wrap"><h1>Dubai'de Türk mekânları</h1><p>{e(PLACES.get('intro'))}</p></div></section>
<main class="wrap tekkolon" id="icerik">{''.join(blocks)}
  <div class="ipucu"><h2>Listede olmayan bir yer mi biliyorsun?</h2><p>Türk restoranı, kasap, market, fırın, berber, oto yıkama, çilingir ya da usta... <a href="/soru/">Bize yaz</a>, kontrol edip ekleyelim.</p></div>
</main>"""
    return layout(title="Dubai'de Türk restoranları ve mekânları · Merhaba Dubai",
                  desc="Dubai'de Türk restoranları, kahvaltı yerleri ve Türk işletmeleri: bölgeleri ve harita linkleriyle Türkçe liste.",
                  path="/mekanlar/", body=body, nav="mekan", og_img=MEKAN_IMG,
                  jsonld=[{"@context": "https://schema.org", "@type": "ItemList", "name": "Dubai'de Türk mekânları",
                           "itemListElement": [{"@type": "ListItem", "position": i + 1, "name": x["name"]}
                                               for i, x in enumerate(p for c in PLACES.get("categories", []) for p in c.get("places", []))]}])


def soru_page():
    body = """<section class="sayfabas"><div class="wrap"><h1>Soru sor</h1><p>Dubai'deki işlerinle ilgili bir sorun mu var, bir rehber mi istiyorsun, bildiğin bir Türk mekânını mı eklemek istiyorsun? Yaz, en çok sorulanları rehbere dönüştürüyoruz.</p></div></section>
<main class="wrap tekkolon" id="icerik">
  <form class="form" id="soru-form" action="/api/soru" method="post" novalidate>
    <label>Konu
      <select name="konu">
        <option>Soru</option><option>Rehber önerisi</option><option>Mekân / usta önerisi</option><option>Hata bildirimi</option><option>Diğer</option>
      </select>
    </label>
    <label>Mesajın
      <textarea name="mesaj" rows="6" required minlength="10" maxlength="2000" placeholder="Örneğin: Dubai'de Türk ehliyetimi çevirmek için konsolosluk belgesini nasıl alırım?"></textarea>
    </label>
    <div class="ikili">
      <label>Adın <span>(isteğe bağlı)</span><input name="ad" maxlength="80" autocomplete="name"></label>
      <label>E-posta ya da Instagram <span>(cevap istiyorsan)</span><input name="iletisim" maxlength="120" autocomplete="email"></label>
    </div>
    <label class="gizli" aria-hidden="true">Web sitesi<input name="web" tabindex="-1" autocomplete="off"></label>
    <button class="btn koyu" type="submit">Gönder</button>
    <p class="durum" id="soru-durum" role="status" aria-live="polite"></p>
    <p class="not">Kişisel bilgilerini sadece sana cevap vermek için kullanırız, kimseyle paylaşmayız. Kimlik ya da kart numarası gibi hassas bilgileri yazma. Acil durumlar için 999'u ara.</p>
  </form>
</main>
<script>
document.getElementById("soru-form").addEventListener("submit", async ev => {
  ev.preventDefault();
  const f = ev.target, d = document.getElementById("soru-durum"), b = f.querySelector("button");
  const data = Object.fromEntries(new FormData(f));
  if ((data.mesaj || "").trim().length < 10) { d.textContent = "Mesajın en az 10 karakter olmalı."; return; }
  b.disabled = true; d.textContent = "Gönderiliyor...";
  try {
    const r = await fetch("/api/soru", { method: "POST", headers: { "content-type": "application/json" }, body: JSON.stringify(data) });
    const j = await r.json();
    if (j.ok) { f.reset(); d.textContent = "Mesajın bize ulaştı, teşekkürler!"; }
    else d.textContent = j.error || "Gönderilemedi, tekrar dene.";
  } catch (e) { d.textContent = "Bağlantı hatası. İnternetini kontrol edip tekrar dene."; }
  b.disabled = false;
});
</script>"""
    return layout(title="Soru sor · Merhaba Dubai", desc="Dubai'de yaşamla ilgili sorunu Merhaba Dubai'ye sor, rehber ya da mekân önerisi gönder.",
                  path="/soru/", body=body, nav="soru")



PIYASA_FAQ = [
    ("Dubai'de gram altın ne kadar?", "Yukarıdaki tablo, uluslararası ons fiyatı ve güncel kurdan hesaplanan 24, 22, 21 ve 18 ayar gram fiyatını dirhem ve TL olarak gösterir. Kuyumcuda bu fiyata işçilik ücreti eklenir; işçilik modele ve dükkâna göre değişir, pazarlık yapılabilir."),
    ("Dubai'de en çok hangi ayar altın satılır?", "Dubai kuyumcularında takılarda en yaygın ayar 22 ayardır. 24 ayar genelde külçe ve gram altın olarak, 21 ve 18 ayar ise takı olarak satılır."),
    ("1 dirhem kaç TL?", "Güncel AED-TL kuru döviz tablosunda yer alır. BAE dirhemi ABD dolarına sabittir (1 USD = 3,6725 AED), bu yüzden dirhem-TL kuru dolar-TL kuruyla birlikte hareket eder."),
    ("Dubai'de benzin fiyatı ne kadar?", "BAE'de akaryakıt fiyatları her ayın son günü bir sonraki ay için açıklanır ve tüm emirliklerde aynıdır. Bu ayın Super 98, Special 95, E-Plus 91 ve dizel fiyatları yukarıdaki tabloda."),
]


def piyasa_page():
    rows = "".join(f"<tr><td>{e(n)}</td><td>{str(a).replace('.', ',')} AED</td><td>{str(b).replace('.', ',')} AED</td></tr>" for n, a, b in FUEL.get("prices", []))
    src = FUEL.get("source", {})
    body = f"""<section class="sayfabas"><div class="wrap"><h1>Dubai altın fiyatları ve dirhem kuru</h1><p>Dubai'de bugün gram altın kaç dirhem ve kaç TL, 1 dirhem kaç lira, bu ay benzin ne kadar: hepsi tek sayfada, gün içinde güncellenir.</p></div></section>
<main class="wrap tekkolon" id="icerik">
  <section class="grup">
    <h2 class="bolum">Altın (gram)</h2>
    <table class="piyasa" id="altin-tablo">
      <thead><tr><th>Ayar</th><th>AED</th><th>TL</th></tr></thead>
      <tbody><tr><td colspan="3">Yükleniyor</td></tr></tbody>
    </table>
    <p class="not" id="altin-not">Fiyatlar uluslararası ons fiyatından hesaplanır ve yaklaşıktır. Kuyumcularda işçilik ve satış farkı eklenir.</p>
  </section>
  <section class="grup">
    <h2 class="bolum">Döviz</h2>
    <table class="piyasa" id="kur-tablo">
      <thead><tr><th>Para birimi</th><th>1 AED</th><th>1 birim kaç AED</th></tr></thead>
      <tbody><tr><td colspan="3">Yükleniyor</td></tr></tbody>
    </table>
    <p class="not">BAE dirhemi ABD dolarına sabitlenmiştir (1 USD = 3,6725 AED). Kurlar günde birkaç kez güncellenir; banka ve döviz bürosu kurları farklı olabilir.</p>
  </section>
  <section class="grup">
    <h2 class="bolum">Akaryakıt: {e(FUEL.get('monthLabel'))}</h2>
    <table class="piyasa">
      <thead><tr><th>Yakıt</th><th>{e(FUEL.get('monthLabel'))} (litre)</th><th>{e(FUEL.get('prevLabel'))}</th></tr></thead>
      <tbody>{rows}</tbody>
    </table>
    <p class="not">BAE'de akaryakıt fiyatları her ayın son günü açıklanır ve tüm emirliklerde geçerlidir. Kaynak: <a href="{e(src.get('url'))}" target="_blank" rel="noopener">{e(src.get('name'))}</a>.</p>
  </section>
  <section class="grup">{faq_html(PIYASA_FAQ)}</section>
</main>
<script>
(() => {{
  const f = (n, d = 2) => n.toLocaleString("tr-TR", {{ minimumFractionDigits: d, maximumFractionDigits: d }});
  const AED = 3.6725, OZ = 31.1034768;
  Promise.all([
    fetch("https://api.gold-api.com/price/XAU").then(r => r.json()),
    fetch("https://open.er-api.com/v6/latest/AED").then(r => r.json())
  ]).then(([g, k]) => {{
    const gram24 = g.price / OZ * AED, tl = k.rates.TRY;
    const ayar = [["24 ayar", 1], ["22 ayar", 22 / 24], ["21 ayar", 21 / 24], ["18 ayar", 18 / 24]];
    document.querySelector("#altin-tablo tbody").innerHTML = ayar.map(([a, o]) =>
      `<tr><td>${{a}}</td><td>${{f(gram24 * o)}} AED</td><td>${{f(gram24 * o * tl, 0)}} TL</td></tr>`).join("");
    const kurlar = [["Türk lirası (TRY)", "TRY", 4], ["ABD doları (USD)", "USD", 4], ["Euro (EUR)", "EUR", 4], ["İngiliz sterlini (GBP)", "GBP", 4], ["Suudi riyali (SAR)", "SAR", 4]];
    document.querySelector("#kur-tablo tbody").innerHTML = kurlar.map(([ad, c, d]) =>
      `<tr><td>${{ad}}</td><td>${{f(k.rates[c], d)}}</td><td>${{f(1 / k.rates[c], 4)}}</td></tr>`).join("");
    document.getElementById("altin-not").textContent += " Son güncelleme: " + new Date(g.updatedAt).toLocaleString("tr-TR", {{ timeZone: "Asia/Dubai" }}) + " (Dubai saati).";
  }}).catch(() => {{
    document.querySelector("#altin-tablo tbody").innerHTML = '<tr><td colspan="3">Fiyatlar şu an yüklenemedi, sayfayı yenile.</td></tr>';
  }});
}})();
</script>"""
    return layout(title="Dubai altın fiyatları bugün: gram altın, dirhem TL kuru · Merhaba Dubai",
                  desc="Dubai'de bugün gram altın kaç dirhem ve kaç TL? 22 ve 24 ayar altın, 1 dirhem kaç lira ve BAE'de bu ayın benzin fiyatları.",
                  path="/piyasa/", body=body, nav="piyasa", og_img=FUEL.get("image"), jsonld=[faq_ld(PIYASA_FAQ)])


def araclar_page():
    body = """<section class="sayfabas"><div class="wrap"><h1>Hesapla</h1><p>Dubai'de taşınma masrafını, aylık yol ve park giderini ve ev bütçeni birkaç rakamla hesapla. Hesaplamalar tahminidir; resmi ücretler değişebilir.</p><p>Gerçek rakamlar için: <a href="/maaslar/">Dubai maaşları</a> · <a href="/kira-fiyatlari/">Dubai kira fiyatları</a></p></div></section>
<main class="wrap tekkolon" id="icerik">
  <section class="grup hesap" id="tasinma">
    <h2 class="bolum">Taşınma maliyeti</h2>
    <div class="ikili">
      <label>Yıllık kira (AED)<input type="number" id="t-kira" min="0" step="1000" placeholder="Örn. 80000"></label>
      <label>Çek sayısı<select id="t-cek"><option>1</option><option>2</option><option selected>4</option><option>6</option><option>12</option></select></label>
      <label>Ev tipi<select id="t-tip"><option value="d">Daire</option><option value="v">Villa</option></select></label>
      <label>Eşya<select id="t-esya"><option value="0.05">Eşyasız</option><option value="0.10">Eşyalı</option></select></label>
    </div>
    <label class="kutu"><input type="checkbox" id="t-emlak" checked> Emlakçı ile kiralıyorum (yüzde 5 komisyon + KDV)</label>
    <div class="sonuc" id="t-sonuc"></div>
  </section>

  <section class="grup hesap" id="yol">
    <h2 class="bolum">Aylık Salik ve otopark</h2>
    <div class="ikili">
      <label>Yoğun saatte Salik geçişi (günde)<input type="number" id="y-pik" min="0" value="2"></label>
      <label>Normal saatte Salik geçişi (günde)<input type="number" id="y-normal" min="0" value="0"></label>
      <label>Ayda kaç gün araç kullanıyorsun? (Pzt-Cmt)<input type="number" id="y-gun" min="0" max="27" value="22"></label>
      <label>Pazar günleri ayda toplam geçiş<input type="number" id="y-pazar" min="0" value="0"></label>
      <label>Günde ücretli park, yoğun saat (saat)<input type="number" id="y-ppik" min="0" step="0.5" value="0"></label>
      <label>Günde ücretli park, normal saat (saat)<input type="number" id="y-pnormal" min="0" step="0.5" value="0"></label>
      <label>Bölge<select id="y-bolge"><option value="6.30">Premium (yoğun saat 6,30 AED)</option><option value="4.20" selected>Standart (yoğun saat 4,20 AED)</option></select></label>
      <label>Normal saat park ücreti (AED/saat)<input type="number" id="y-ntarife" min="0" step="0.05" value="2.10"></label>
    </div>
    <div class="sonuc" id="y-sonuc"></div>
    <p class="not">Ücretler yüzde 5 KDV dahil. Salik: yoğun saat 6,30, normal saat 4,20, Pazar 4,20 AED. Normal saat park ücreti bölgeye göre değişir, tabelaya bakıp düzelt.</p>
  </section>

  <section class="grup hesap" id="butce">
    <h2 class="bolum">Aylık ev bütçesi</h2>
    <div class="ikili">
      <label>Kira (yıllık, AED)<input type="number" class="b" data-yil="1" min="0" placeholder="0"></label>
      <label>DEWA ve faturalar (aylık)<input type="number" class="b" min="0" placeholder="0"></label>
      <label>İnternet ve telefon (aylık)<input type="number" class="b" min="0" placeholder="0"></label>
      <label>Market ve mutfak (aylık)<input type="number" class="b" min="0" placeholder="0"></label>
      <label>Ulaşım ve yakıt (aylık)<input type="number" class="b" min="0" placeholder="0"></label>
      <label>Okul (yıllık)<input type="number" class="b" data-yil="1" min="0" placeholder="0"></label>
      <label>Sağlık sigortası (yıllık)<input type="number" class="b" data-yil="1" min="0" placeholder="0"></label>
      <label>Diğer (aylık)<input type="number" class="b" min="0" placeholder="0"></label>
    </div>
    <label class="kutu"><input type="checkbox" id="b-konut" checked> Belediye konut ücretini ekle (yıllık kiranın yüzde 5'i, DEWA faturasında)</label>
    <div class="sonuc" id="b-sonuc"></div>
  </section>
</main>
<script>
(() => {
  const $ = id => document.getElementById(id), v = id => parseFloat($(id).value) || 0;
  const f = n => n.toLocaleString("tr-TR", { maximumFractionDigits: 0 }) + " AED";
  let TRY = 0;
  fetch("https://open.er-api.com/v6/latest/AED").then(r => r.json()).then(d => { TRY = d.rates.TRY; butce(); tasinma(); }).catch(() => {});
  const tl = n => TRY ? ` <span>(${(n * TRY).toLocaleString("tr-TR", { maximumFractionDigits: 0 })} TL)</span>` : "";
  const satir = (a, b, vurgu) => `<div class="satir${vurgu ? " toplam" : ""}"><span>${a}</span><b>${b}</b></div>`;

  function tasinma() {
    const kira = v("t-kira"); if (!kira) { $("t-sonuc").innerHTML = '<p class="not">Yıllık kirayı yaz, ilk ödemede ne kadar nakit gerektiğini görelim.</p>'; return; }
    const cek = v("t-cek"), dep = kira * parseFloat($("t-esya").value), kom = $("t-emlak").checked ? kira * 0.05 : 0;
    const kdv = kom * 0.05, ejari = 177.75, dewa = $("t-tip").value === "v" ? 4000 : 2000, bag = 110, ilk = kira / cek;
    const top = ilk + dep + kom + kdv + ejari + dewa + bag;
    $("t-sonuc").innerHTML = satir("İlk kira çeki", f(ilk)) + satir("Kira depozitosu (iade edilir)", f(dep)) +
      (kom ? satir("Emlakçı komisyonu + KDV", f(kom + kdv)) : "") + satir("Ejari (online, yaklaşık)", f(ejari)) +
      satir("DEWA depozitosu (iade edilir)", f(dewa)) + satir("DEWA bağlantı ücreti (yaklaşık)", f(bag)) +
      satir("Taşınırken gereken toplam", f(top) + tl(top), true) +
      satir("Ayrıca her ay DEWA faturasına eklenen konut ücreti", f(kira * 0.05 / 12));
  }
  function yol() {
    const g = v("y-gun");
    const salik = (v("y-pik") * 6.3 + v("y-normal") * 4.2) * g + v("y-pazar") * 4.2;
    const park = (v("y-ppik") * parseFloat($("y-bolge").value) + v("y-pnormal") * v("y-ntarife")) * g;
    $("y-sonuc").innerHTML = satir("Salik (aylık)", f(salik)) + satir("Otopark (aylık)", f(park)) + satir("Toplam (aylık)", f(salik + park) + tl(salik + park), true) + satir("Yıllık", f((salik + park) * 12));
  }
  function butce() {
    let ay = 0, kiraY = 0;
    document.querySelectorAll(".b").forEach((i, n) => { const x = parseFloat(i.value) || 0; if (n === 0) kiraY = x; ay += i.dataset.yil ? x / 12 : x; });
    if ($("b-konut").checked) ay += kiraY * 0.05 / 12;
    $("b-sonuc").innerHTML = satir("Aylık toplam", f(ay) + tl(ay), true) + satir("Yıllık toplam", f(ay * 12) + tl(ay * 12));
  }
  ["t-kira","t-cek","t-tip","t-esya","t-emlak"].forEach(i => $(i).addEventListener("input", tasinma));
  document.querySelectorAll("#yol input, #yol select").forEach(i => i.addEventListener("input", yol));
  document.querySelectorAll("#butce input").forEach(i => i.addEventListener("input", butce));
  tasinma(); yol(); butce();
})();
</script>"""
    return layout(title="Dubai hesaplayıcıları: taşınma maliyeti, Salik, otopark, bütçe · Merhaba Dubai",
                  desc="Dubai'de eve taşınırken ne kadar nakit gerekir? Aylık Salik ve park gideri ne kadar? Ev bütçeni AED ve TL olarak hesapla.",
                  path="/araclar/", body=body, nav="araclar", og_img=FUEL.get("toolsImage"))


VERSION = "1"



# ---------- Maaş ve kira rehberi (anonim topluluk verisi, /api/veri) ----------
VERI_MESLEK = ["Mühendislik", "Yazılım ve BT", "Satış", "Pazarlama ve medya", "Finans ve muhasebe",
               "İnsan kaynakları ve idari işler", "Doktor", "Hemşire ve sağlık personeli", "Öğretmen ve eğitim",
               "Otelcilik ve restoran", "Aşçı ve mutfak", "İnşaat ve saha", "Emlak", "Lojistik ve tedarik",
               "Perakende ve mağaza", "Güzellik ve kuaför", "Şoför ve ulaşım", "Hukuk", "Tasarım ve mimarlık", "Diğer"]
VERI_DENEYIM = ["0-2 yıl", "3-5 yıl", "6-10 yıl", "10 yıl ve üstü"]
VERI_SEMT = ["Dubai Marina", "JLT", "JBR", "Downtown Dubai", "Business Bay", "Dubai Hills", "Al Barsha",
             "Barsha Heights (Tecom)", "JVC", "JVT", "Dubai Sports City", "Motor City", "Arjan", "Al Furjan",
             "Discovery Gardens", "Damac Hills", "Arabian Ranches", "Town Square", "Mirdif", "Al Nahda", "Deira",
             "Bur Dubai", "Karama", "Silicon Oasis", "International City", "Palm Jumeirah", "Jumeirah",
             "Al Quoz", "Dubai South", "Diğer"]
VERI_TIP = ["Stüdyo", "1+1", "2+1", "3+1", "4+1 ve üstü", "Villa / townhouse", "Paylaşımlı oda"]
_vo = ROOT / "content/veri_ozet.json"
VERI_OZET = json.loads(_vo.read_text(encoding="utf-8")) if _vo.exists() else {"maas": [], "kira": [], "toplam": {"maas": 0, "kira": 0}}


def _opts(items):
    return "".join(f"<option>{e(i)}</option>" for i in items)


def _fmt(n):
    return f"{int(n):,}".replace(",", ".")


def veri_tablo(tur):
    rows = VERI_OZET.get(tur) or []
    if tur == "maas":
        head = "<tr><th>Meslek</th><th>Deneyim</th><th>Ortanca (AED/ay)</th><th>Aralık</th><th>Kayıt</th></tr>"
    else:
        head = "<tr><th>Semt</th><th>Ev tipi</th><th>Ortanca (AED/yıl)</th><th>Aylık karşılığı</th><th>Kayıt</th></tr>"
    if not rows:
        return (f'<div class="tablo-kay" hidden><table class="veri" id="veri-{tur}"><thead>{head}</thead><tbody></tbody></table></div>'
                '<p class="veri-bos" id="veri-bos">Henüz yeterli veri yok. Bir grupta en az 3 kayıt olunca burada görünecek; ilk paylaşanlardan sen ol.</p>')
    elif tur == "maas":
        body = "".join(f"<tr><td>{e(r['a'])}</td><td>{e(r['b'])}</td><td>{_fmt(r['orta'])}</td><td>{_fmt(r['alt'])} – {_fmt(r['ust'])}</td><td>{r['n']}</td></tr>" for r in rows)
    else:
        body = "".join(f"<tr><td>{e(r['a'])}</td><td>{e(r['b'])}</td><td>{_fmt(r['orta'])}</td><td>{_fmt(round(r['orta'] / 12))}</td><td>{r['n']}</td></tr>" for r in rows)
    return f'<div class="tablo-kay"><table class="veri" id="veri-{tur}"><thead>{head}</thead><tbody>{body}</tbody></table></div>'


VERI_JS = """<script>
(function(){
  const fmt=n=>Math.round(n).toLocaleString('tr-TR');
  const esc=s=>String(s).replace(/[&<>"]/g,c=>({'&':'&amp;','<':'&lt;','>':'&gt;','"':'&quot;'}[c]));
  const tur=document.body.dataset.veri;
  fetch('/api/veri').then(r=>r.json()).then(d=>{
    const rows=d[tur]||[], tb=document.querySelector('#veri-'+tur+' tbody'), say=document.getElementById('veri-say');
    if(say&&d.toplam) say.textContent=fmt(d.toplam[tur]||0);
    if(!tb||!rows.length) return;
    tb.closest('.tablo-kay').hidden=false; const bos=document.getElementById('veri-bos'); if(bos) bos.hidden=true;
    tb.innerHTML=rows.map(r=>tur==='maas'
      ?`<tr><td>${esc(r.a)}</td><td>${esc(r.b)}</td><td>${fmt(r.orta)}</td><td>${fmt(r.alt)} – ${fmt(r.ust)}</td><td>${r.n}</td></tr>`
      :`<tr><td>${esc(r.a)}</td><td>${esc(r.b)}</td><td>${fmt(r.orta)}</td><td>${fmt(r.orta/12)}</td><td>${r.n}</td></tr>`).join('');
  }).catch(()=>{});
  const f=document.getElementById('veri-form');
  f.addEventListener('submit',async ev=>{
    ev.preventDefault();
    const d=document.getElementById('veri-durum'),b=f.querySelector('button');
    const data=Object.fromEntries(new FormData(f));
    f.querySelectorAll('input[type=checkbox]').forEach(c=>data[c.name]=c.checked?'1':'0');
    b.disabled=true;d.textContent='Gönderiliyor...';
    try{
      const r=await fetch('/api/veri',{method:'POST',headers:{'content-type':'application/json'},body:JSON.stringify(data)});
      const j=await r.json();
      if(j.ok){f.reset();d.textContent='Teşekkürler! Bilgin anonim olarak eklendi. Bir grupta en az 3 kayıt olunca tabloda görünür.';}
      else d.textContent=j.error||'Gönderilemedi, tekrar dene.';
    }catch(e){d.textContent='Bağlantı hatası, tekrar dene.';}
    b.disabled=false;
  });
})();
</script>"""

MAAS_FAQ = [
    ("Dubai'de maaşlardan vergi kesiliyor mu?", "Hayır. BAE'de çalışanların maaşından gelir vergisi kesilmez; sözleşmendeki tutar eline geçen tutardır. Vergi yükümlülüğün Türkiye'deki ikamet durumuna göre değişebilir, bunu bir mali müşavire sor."),
    ("Dubai'de maaş teklifinde nelere bakmalıyım?", "Temel maaşı (basic) ve ek ödemeleri ayrı ayrı sor. Konut, ulaşım ve yıllık uçak bileti gibi haklar toplam maaşı büyük ölçüde değiştirir. Kıdem tazminatı temel maaş üzerinden hesaplandığı için temel maaşın oranı önemlidir."),
    ("Dubai'de kıdem tazminatı nasıl hesaplanır?", "Özel sektörde en az bir yıl çalışan, ilk beş yıl için her yıl 21 günlük, sonraki yıllar için her yıl 30 günlük temel maaş tutarında kıdem tazminatı alır. Ayrıntılar için MOHRE'nin resmi sitesine bak."),
    ("Bu sayfadaki maaşlar nereden geliyor?", "Dubai'de çalışan okurlarımızın anonim olarak paylaştığı bilgilerden. Bir grupta en az 3 kayıt olunca ortanca ve aralık gösterilir. Kişisel bilgi toplanmaz."),
]

KIRA_FAQ = [
    ("Dubai'de kira nasıl ödenir?", "Kira genelde yıllık belirlenir ve 1 ile 12 arasında çekle ödenir. Çek sayısı arttıkça ev sahipleri genelde biraz daha yüksek kira ister. Sözleşme Ejari sistemine kaydedilmelidir."),
    ("Ev tutarken kiradan başka ne ödenir?", "Genelde depozito (eşyasız evde yıllık kiranın yaklaşık %5'i, eşyalıda %10'u), emlakçı ile kiralıyorsan yaklaşık %5 komisyon ve KDV, Ejari kaydı ve DEWA bağlantı ücretleri. Ayrıca DEWA faturasına yıllık kiranın %5'i kadar belediye konut ücreti eklenir."),
    ("Ev sahibi kirayı ne kadar artırabilir?", "Dubai'de kira artışı Dubai Land Department'ın resmi kira endeksine bağlıdır. Sözleşme yenilenmeden önce resmi endeksten evinin durumunu kontrol et; artış için ev sahibinin 90 gün önceden yazılı bildirim yapması gerekir."),
    ("Bu sayfadaki kiralar nereden geliyor?", "Dubai'de yaşayan okurlarımızın anonim olarak paylaştığı güncel kiralardan. Bir semt ve ev tipinde en az 3 kayıt olunca ortanca gösterilir. Kişisel bilgi toplanmaz."),
]


def maas_page():
    body = f"""<section class="sayfabas"><div class="wrap"><h1>Dubai maaşları</h1><p>Dubai'de çalışan Türklerin paylaştığı gerçek maaşlar: mesleğe ve deneyime göre ortanca aylık maaş. Sen de maaşını anonim paylaş, Dubai'ye gelecek olanlara yol göster.</p></div></section>
<main class="wrap tekkolon" id="icerik">
  <section class="grup">
    <h2 class="bolum">Mesleğe göre maaşlar</h2>
    {veri_tablo("maas")}
    <p class="not">Toplam <b id="veri-say">{_fmt(VERI_OZET.get("toplam", {}).get("maas", 0))}</b> kayıt. Tutarlar aylık toplam maaştır (AED). Ortanca, kayıtların tam ortasındaki değerdir; tek tük çok yüksek ya da düşük maaşlardan etkilenmez.</p>
  </section>
  <section class="grup">
    <h2 class="bolum">Maaşını anonim paylaş</h2>
    <form class="form" id="veri-form" novalidate>
      <input type="hidden" name="tur" value="maas">
      <div class="ikili">
        <label>Meslek<select name="meslek" required><option value="">Seç</option>{_opts(VERI_MESLEK)}</select></label>
        <label>Deneyim<select name="deneyim" required><option value="">Seç</option>{_opts(VERI_DENEYIM)}</select></label>
      </div>
      <label>Aylık toplam maaş (AED)<input name="tutar" type="number" inputmode="numeric" min="1000" max="200000" step="100" required placeholder="Örn. 15000"></label>
      <fieldset class="kutular"><legend>Maaşa ek olarak verilenler</legend>
        <label><input type="checkbox" name="konut"> Konut ya da konut yardımı</label>
        <label><input type="checkbox" name="ulasim"> Ulaşım ya da araç</label>
        <label><input type="checkbox" name="bilet"> Yıllık uçak bileti</label>
      </fieldset>
      <label class="gizli" aria-hidden="true">Web<input name="web" tabindex="-1" autocomplete="off"></label>
      <button class="btn koyu" type="submit">Anonim gönder</button>
      <p class="durum" id="veri-durum" role="status" aria-live="polite"></p>
      <p class="not">Adın, e-postan ya da işverenin sorulmaz; bilgin kimseyle eşleştirilemez. Bir grupta en az 3 kayıt olmadan hiçbir rakam yayınlanmaz.</p>
    </form>
  </section>
  <section class="grup icerik">
    <h2 class="bolum">Dubai'de maaş hakkında bilmen gerekenler</h2>
    <p>BAE'de çalışanların maaşından gelir vergisi kesilmez. Maaşlar WPS (ücret koruma sistemi) üzerinden banka hesabına yatırılır. Teklifte temel maaş ve ek ödemeler ayrı yazılır; konut, ulaşım ve yıllık bilet gibi haklar toplamı ciddi ölçüde değiştirir.</p>
    <p>Kıdem tazminatı temel maaş üzerinden hesaplanır: özel sektörde ilk beş yıl için her yıl 21 günlük, sonrası için her yıl 30 günlük temel maaş. Bu yüzden toplam maaş içinde temel maaşın payı önemlidir. Resmi kurallar için <a href="https://www.mohre.gov.ae" target="_blank" rel="noopener">MOHRE</a> sitesine bak.</p>
    <p>Dubai'de yaşam masrafını hesaplamak için <a href="/araclar/">hesaplama araçlarımızı</a>, ev kiraları için <a href="/kira-fiyatlari/">kira rehberini</a> kullanabilirsin.</p>
  </section>
  <section class="grup">{faq_html(MAAS_FAQ)}</section>
</main>
{VERI_JS}"""
    return layout(title="Dubai maaşları 2026: mesleklere göre gerçek maaşlar · Merhaba Dubai",
                  desc="Dubai'de maaşlar ne kadar? Türklerin anonim paylaştığı gerçek maaşlar: mesleğe ve deneyime göre ortanca aylık maaş (AED). Sen de paylaş.",
                  path="/maaslar/", body=body, nav="araclar", jsonld=[faq_ld(MAAS_FAQ)]).replace("<body>", '<body data-veri="maas">', 1)


def kira_page():
    body = f"""<section class="sayfabas"><div class="wrap"><h1>Dubai kira fiyatları</h1><p>Dubai'de yaşayan Türklerin paylaştığı güncel kiralar: semte ve ev tipine göre ortanca yıllık kira. Taşınmadan önce hangi semtte ne kadar ödeyeceğini gör, kendi kiranı da anonim ekle.</p></div></section>
<main class="wrap tekkolon" id="icerik">
  <section class="grup">
    <h2 class="bolum">Semtlere göre kiralar</h2>
    {veri_tablo("kira")}
    <p class="not">Toplam <b id="veri-say">{_fmt(VERI_OZET.get("toplam", {}).get("kira", 0))}</b> kayıt. Tutarlar yıllık kiradır (AED); aylık karşılığı bilgi içindir. Ortanca, kayıtların tam ortasındaki değerdir.</p>
  </section>
  <section class="grup">
    <h2 class="bolum">Kiranı anonim paylaş</h2>
    <form class="form" id="veri-form" novalidate>
      <input type="hidden" name="tur" value="kira">
      <div class="ikili">
        <label>Semt<select name="semt" required><option value="">Seç</option>{_opts(VERI_SEMT)}</select></label>
        <label>Ev tipi<select name="tip" required><option value="">Seç</option>{_opts(VERI_TIP)}</select></label>
      </div>
      <div class="ikili">
        <label>Kira (AED)<input name="tutar" type="number" inputmode="numeric" min="500" step="100" required placeholder="Örn. 85000"></label>
        <label>Dönem<select name="donem"><option value="yillik">Yıllık</option><option value="aylik">Aylık</option></select></label>
      </div>
      <div class="ikili">
        <label>Çek sayısı<select name="cek"><option>1</option><option>2</option><option selected>4</option><option>6</option><option>12</option><option>Aylık ödeme</option></select></label>
        <fieldset class="kutular"><legend>Ev</legend><label><input type="checkbox" name="esyali"> Eşyalı</label></fieldset>
      </div>
      <label class="gizli" aria-hidden="true">Web<input name="web" tabindex="-1" autocomplete="off"></label>
      <button class="btn koyu" type="submit">Anonim gönder</button>
      <p class="durum" id="veri-durum" role="status" aria-live="polite"></p>
      <p class="not">Adres, bina adı ya da kişisel bilgi sorulmaz. Bir semt ve ev tipinde en az 3 kayıt olmadan hiçbir rakam yayınlanmaz.</p>
    </form>
  </section>
  <section class="grup icerik">
    <h2 class="bolum">Dubai'de ev kiralarken bilmen gerekenler</h2>
    <p>Kira genelde yıllık belirlenir ve 1 ile 12 arasında çekle ödenir. Sözleşme Ejari sistemine kaydedilir; Ejari olmadan DEWA bağlatamaz ve oturum işlemlerinde sorun yaşayabilirsin. Kiradan başka depozito, emlakçı komisyonu ve DEWA bağlantı ücretlerini de hesaba kat.</p>
    <p>Kira artışları Dubai Land Department'ın resmi kira endeksine bağlıdır. Sözleşmeni yenilemeden önce <a href="https://dubailand.gov.ae" target="_blank" rel="noopener">Dubai Land Department</a> sitesinden kontrol et. Ayrıntılı adımlar için <a href="/rehber/dubaide-ev-kiralama-ve-ejari/">ev kiralama ve Ejari rehberimize</a>, taşınma masrafı için <a href="/araclar/#tasinma">hesaplama aracına</a> bak.</p>
  </section>
  <section class="grup">{faq_html(KIRA_FAQ)}</section>
</main>
{VERI_JS}"""
    return layout(title="Dubai ev kiraları 2026: semtlere göre kira fiyatları · Merhaba Dubai",
                  desc="Dubai'de ev kirası ne kadar? Türklerin anonim paylaştığı güncel kiralar: semte ve ev tipine göre ortanca yıllık kira (AED). Sen de paylaş.",
                  path="/kira-fiyatlari/", body=body, nav="araclar", jsonld=[faq_ld(KIRA_FAQ)]).replace("<body>", '<body data-veri="kira">', 1)


def main():
    global VERSION, EVENTS, PLACES, TODAY, MEKAN_IMG, ETKINLIK_IMG, FUEL
    days = [json.loads(p.read_text(encoding="utf-8")) for p in sorted((ROOT / "content/days").glob("*.json"), reverse=True)]
    guides = json.loads((ROOT / "content/guides.json").read_text(encoding="utf-8"))
    import hashlib
    VERSION = hashlib.md5((ROOT / "style.css").read_bytes() + (ROOT / "glass.css").read_bytes() + (ROOT / "panel.js").read_bytes()).hexdigest()[:8]
    TODAY = days[0]["date"]
    EVENTS = json.loads((ROOT / "content/events.json").read_text(encoding="utf-8"))
    PLACES = json.loads((ROOT / "content/places.json").read_text(encoding="utf-8"))
    MEKAN_IMG = PLACES.get("image", "")
    FUEL = json.loads((ROOT / "content/fuel.json").read_text(encoding="utf-8"))
    ETKINLIK_IMG = EVENTS.get("image", "")
    for d in ("gun", "bilgi", "rehber", "etkinlikler", "mekanlar", "soru", "piyasa", "araclar"):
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
            write(f"bilgi/{a['slug']}/index.html", article_page(a, day, guides))
            urls.append((f"{SITE}/bilgi/{a['slug']}/", day["date"], "monthly", "0.7"))
    write("rehber/index.html", guides_index(guides))
    for g in guides:
        write(f"rehber/{g['slug']}/index.html", guide_page(g, guides))
        urls.append((f"{SITE}/rehber/{g['slug']}/", g["updated"], "monthly", "0.9"))

    write("etkinlikler/index.html", events_page())
    write("mekanlar/index.html", places_page())
    write("soru/index.html", soru_page())
    write("piyasa/index.html", piyasa_page())
    write("araclar/index.html", araclar_page())
    write("maaslar/index.html", maas_page())
    write("kira-fiyatlari/index.html", kira_page())
    urls += [(SITE + "/etkinlikler/", EVENTS.get("updated", TODAY), "daily", "0.8"),
             (SITE + "/mekanlar/", PLACES.get("updated", TODAY), "weekly", "0.7"),
             (SITE + "/soru/", TODAY, "yearly", "0.3"),
             (SITE + "/piyasa/", TODAY, "daily", "0.8"),
             (SITE + "/araclar/", TODAY, "monthly", "0.7"),
             (SITE + "/maaslar/", VERI_OZET.get("guncellendi") or TODAY, "weekly", "0.8"),
             (SITE + "/kira-fiyatlari/", VERI_OZET.get("guncellendi") or TODAY, "weekly", "0.8")]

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
