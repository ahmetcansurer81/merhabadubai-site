// POST /api/soru — stores a reader question in the SORULAR KV namespace.
// Read them in Cloudflare dashboard: Storage & databases > KV > SORULAR.

const KONULAR = ["Soru", "Rehber önerisi", "Mekân / usta önerisi", "Hata bildirimi", "Diğer"];

const json = (body, status = 200) =>
  new Response(JSON.stringify(body), { status, headers: { "content-type": "application/json; charset=utf-8" } });

const clean = (v, max) => String(v ?? "").replace(/[\u0000-\u001f\u007f]/g, " ").trim().slice(0, max);

export async function onRequestPost({ request, env }) {
  if (!env.SORULAR) return json({ ok: false, error: "Form şu an kapalı. Lütfen info@merhabadubai.com adresine yaz." }, 503);

  let data;
  const type = request.headers.get("content-type") || "";
  try {
    if (type.includes("application/json")) data = await request.json();
    else data = Object.fromEntries(await request.formData());
  } catch (e) {
    return json({ ok: false, error: "Form okunamadı, tekrar dene." }, 400);
  }

  // Honeypot: real people leave this empty.
  if (clean(data.web, 200)) return json({ ok: true });

  const mesaj = clean(data.mesaj, 2000);
  if (mesaj.length < 10) return json({ ok: false, error: "Mesajın en az 10 karakter olmalı." }, 400);

  const ip = request.headers.get("cf-connecting-ip") || "0";
  const rlKey = "rl:" + ip;
  const count = parseInt((await env.SORULAR.get(rlKey)) || "0", 10);
  if (count >= 5) return json({ ok: false, error: "Çok fazla mesaj gönderdin. Biraz sonra tekrar dene." }, 429);
  await env.SORULAR.put(rlKey, String(count + 1), { expirationTtl: 3600 });

  const konu = KONULAR.includes(data.konu) ? data.konu : "Soru";
  const now = new Date();
  const kayit = {
    zaman: now.toISOString(),
    konu,
    ad: clean(data.ad, 80),
    iletisim: clean(data.iletisim, 120),
    mesaj,
    ulke: request.cf?.country || "",
  };
  const key = `soru:${now.toISOString()}:${crypto.randomUUID().slice(0, 8)}`;
  await env.SORULAR.put(key, JSON.stringify(kayit), { metadata: { konu, ozet: mesaj.slice(0, 120) } });
  return json({ ok: true });
}

export function onRequest() {
  return json({ ok: false, error: "Sadece POST" }, 405);
}
