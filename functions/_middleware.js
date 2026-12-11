// BAKIM MODU (11 Aralık 2026, Ahmetcan'ın kararı: NMA lisans konusu netleşene kadar site yayında olmasın).
// Siteyi yeniden açmak için KAPALI = false yap ve _routes.json'u eski haline getir (git geçmişinde var).
const KAPALI = true;

const GIZLI = [/^\/indexnow\.py$/, /^\/content(\/|$)/, /^\/build\.py$/, /^\/README\.md$/, /^\/\.git/];

const BAKIM = `<!DOCTYPE html>
<html lang="tr"><head><meta charset="UTF-8"><meta name="viewport" content="width=device-width, initial-scale=1">
<title>Merhaba Dubai</title><meta name="robots" content="noindex"><link rel="icon" href="/favicon.png">
<style>
@font-face{font-family:B;src:url(/barlow-condensed-latin-800-normal.woff2) format("woff2");font-weight:800}
@font-face{font-family:R;src:url(/barlow-latin-400-normal.woff2) format("woff2")}
html,body{height:100%;margin:0}
body{display:grid;place-items:center;background:radial-gradient(60% 60% at 20% 20%,#5A2596,transparent),radial-gradient(60% 60% at 85% 80%,#2A0E4A,transparent),#3B1460;color:#fff;font-family:R,system-ui,sans-serif;text-align:center;padding:24px;box-sizing:border-box}
.k{max-width:460px;padding:40px 34px;border-radius:28px;background:linear-gradient(135deg,rgba(255,255,255,.16),rgba(255,255,255,.05));border:1px solid rgba(255,255,255,.25);-webkit-backdrop-filter:blur(20px);backdrop-filter:blur(20px)}
img{width:88px;height:auto}
h1{font-family:B,sans-serif;font-weight:800;font-size:44px;line-height:1;margin:22px 0 12px}
p{color:#E3D6F4;font-size:18px;line-height:1.5;margin:0}
</style></head>
<body><div class="k"><img src="/logo-white.png" alt="Merhaba Dubai" width="88" height="67">
<h1>Kısa bir aradayız</h1><p>Merhaba Dubai'yi yeniliyoruz. Çok yakında yeniden buradayız.</p></div></body></html>`;

export async function onRequest(ctx) {
  const yol = new URL(ctx.request.url).pathname;
  if (KAPALI) {
    return new Response(BAKIM, { status: 503, headers: { "content-type": "text/html; charset=utf-8", "retry-after": "86400", "x-robots-tag": "noindex", "cache-control": "no-store" } });
  }
  if (GIZLI.some(r => r.test(yol))) {
    const sayfa = await ctx.env.ASSETS.fetch(new URL("/404.html", ctx.request.url));
    return new Response(sayfa.body, { status: 404, headers: { "content-type": "text/html; charset=utf-8", "x-robots-tag": "noindex" } });
  }
  return ctx.next();
}
