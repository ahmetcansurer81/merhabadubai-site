// /api/veri — anonim maaş ve kira verisi.
// POST: tek bir kayıt ekler (kişisel bilgi toplanmaz, IP saklanmaz).
// GET:  en az 3 kaydı olan grupların özetini döner (alt sınır, ortanca, üst sınır, kayıt sayısı).
// Ham kayıtlar SORULAR KV'de "maas:" ve "kira:" anahtarlarıyla, özet "veri:ozet" anahtarında durur.

const MESLEKLER = [
  "Mühendislik", "Yazılım ve BT", "Satış", "Pazarlama ve medya", "Finans ve muhasebe",
  "İnsan kaynakları ve idari işler", "Doktor", "Hemşire ve sağlık personeli", "Öğretmen ve eğitim",
  "Otelcilik ve restoran", "Aşçı ve mutfak", "İnşaat ve saha", "Emlak", "Lojistik ve tedarik",
  "Perakende ve mağaza", "Güzellik ve kuaför", "Şoför ve ulaşım", "Hukuk", "Tasarım ve mimarlık", "Diğer",
];
const DENEYIM = ["0-2 yıl", "3-5 yıl", "6-10 yıl", "10 yıl ve üstü"];
const SEMTLER = [
  "Dubai Marina", "JLT", "JBR", "Downtown Dubai", "Business Bay", "Dubai Hills", "Al Barsha",
  "Barsha Heights (Tecom)", "JVC", "JVT", "Dubai Sports City", "Motor City", "Arjan", "Al Furjan",
  "Discovery Gardens", "Damac Hills", "Arabian Ranches", "Town Square", "Mirdif", "Al Nahda", "Deira",
  "Bur Dubai", "Karama", "Silicon Oasis", "International City", "Palm Jumeirah", "Jumeirah",
  "Al Quoz", "Dubai South", "Diğer",
];
const TIPLER = ["Stüdyo", "1+1", "2+1", "3+1", "4+1 ve üstü", "Villa / townhouse", "Paylaşımlı oda"];

const MIN_GOSTER = 3;

const json = (body, status = 200, extra = {}) =>
  new Response(JSON.stringify(body), { status, headers: { "content-type": "application/json; charset=utf-8", ...extra } });

const median = a => {
  const s = [...a].sort((x, y) => x - y), m = Math.floor(s.length / 2);
  return s.length % 2 ? s[m] : Math.round((s[m - 1] + s[m]) / 2);
};

function ozetle(ham) {
  const cikti = { maas: [], kira: [], guncellendi: ham.guncellendi || null, toplam: { maas: 0, kira: 0 } };
  for (const tur of ["maas", "kira"]) {
    const gruplar = ham[tur] || {};
    for (const [anahtar, degerler] of Object.entries(gruplar)) {
      cikti.toplam[tur] += degerler.length;
      if (degerler.length < MIN_GOSTER) continue;
      const [a, b] = anahtar.split("|");
      const s = [...degerler].sort((x, y) => x - y);
      // Uçları kırp: 10+ kayıtta en düşük ve en yüksek %10 alt/üst sınır sayılmaz.
      const k = s.length >= 10 ? Math.floor(s.length * 0.1) : 0;
      cikti[tur].push({ a, b, n: s.length, alt: s[k], orta: median(s), ust: s[s.length - 1 - k] });
    }
    cikti[tur].sort((x, y) => x.a.localeCompare(y.a, "tr") || x.b.localeCompare(y.b, "tr"));
  }
  return cikti;
}

export async function onRequestGet({ env }) {
  if (!env.SORULAR) return json({ maas: [], kira: [], toplam: { maas: 0, kira: 0 } });
  const ham = JSON.parse((await env.SORULAR.get("veri:ozet")) || "{}");
  return json(ozetle(ham), 200, { "cache-control": "public, max-age=300" });
}

export async function onRequestPost({ request, env }) {
  if (!env.SORULAR) return json({ ok: false, error: "Form şu an kapalı." }, 503);
  let d;
  try {
    d = (request.headers.get("content-type") || "").includes("json") ? await request.json() : Object.fromEntries(await request.formData());
  } catch (e) { return json({ ok: false, error: "Form okunamadı, tekrar dene." }, 400); }
  if (String(d.web || "").trim()) return json({ ok: true }); // honeypot

  const tur = d.tur === "kira" ? "kira" : d.tur === "maas" ? "maas" : null;
  if (!tur) return json({ ok: false, error: "Geçersiz form." }, 400);

  let grup, deger, ek = {};
  if (tur === "maas") {
    if (!MESLEKLER.includes(d.meslek) || !DENEYIM.includes(d.deneyim)) return json({ ok: false, error: "Meslek ve deneyim seç." }, 400);
    deger = Math.round(Number(String(d.tutar).replace(/[^\d]/g, "")));
    if (!(deger >= 1000 && deger <= 200000)) return json({ ok: false, error: "Aylık maaşı 1.000 ile 200.000 AED arasında yaz." }, 400);
    grup = `${d.meslek}|${d.deneyim}`;
    ek = { konut: d.konut === "1", ulasim: d.ulasim === "1", bilet: d.bilet === "1" };
  } else {
    if (!SEMTLER.includes(d.semt) || !TIPLER.includes(d.tip)) return json({ ok: false, error: "Semt ve ev tipi seç." }, 400);
    let t = Math.round(Number(String(d.tutar).replace(/[^\d]/g, "")));
    if (d.donem === "aylik") t *= 12;
    deger = t;
    if (!(deger >= 6000 && deger <= 2000000)) return json({ ok: false, error: "Kirayı kontrol et: yıllık 6.000 ile 2.000.000 AED arasında olmalı." }, 400);
    grup = `${d.semt}|${d.tip}`;
    ek = { esyali: d.esyali === "1", cek: String(d.cek || "").slice(0, 3) };
  }

  // Hız sınırı: saatte 5 kayıt (IP'nin özeti tutulur, kaydın kendisine yazılmaz).
  const ip = request.headers.get("cf-connecting-ip") || "0";
  const h = Array.from(new Uint8Array(await crypto.subtle.digest("SHA-256", new TextEncoder().encode("md" + ip))))
    .slice(0, 8).map(x => x.toString(16).padStart(2, "0")).join("");
  const rl = "rlv:" + h, sayi = parseInt((await env.SORULAR.get(rl)) || "0", 10);
  if (sayi >= 5) return json({ ok: false, error: "Çok fazla kayıt gönderdin, biraz sonra tekrar dene." }, 429);
  await env.SORULAR.put(rl, String(sayi + 1), { expirationTtl: 3600 });

  const now = new Date().toISOString();
  await env.SORULAR.put(`${tur}:${now}:${crypto.randomUUID().slice(0, 8)}`, JSON.stringify({ zaman: now, grup, deger, ...ek }),
    { metadata: { tur, grup, deger } });

  const ham = JSON.parse((await env.SORULAR.get("veri:ozet")) || "{}");
  ham[tur] = ham[tur] || {};
  (ham[tur][grup] = ham[tur][grup] || []).push(deger);
  ham.guncellendi = now.slice(0, 10);
  await env.SORULAR.put("veri:ozet", JSON.stringify(ham));
  return json({ ok: true });
}

export function onRequest() { return json({ ok: false, error: "Desteklenmeyen istek." }, 405); }
