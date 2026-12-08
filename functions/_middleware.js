// Kaynak dosyaları (içerik verisi, derleme betiği, notlar) sitede yayınlanmasın.
const GIZLI = [/^\/indexnow\.py$/, /^\/content(\/|$)/, /^\/build\.py$/, /^\/README\.md$/, /^\/\.git/];

export async function onRequest(ctx) {
  const yol = new URL(ctx.request.url).pathname;
  if (GIZLI.some(r => r.test(yol))) {
    const sayfa = await ctx.env.ASSETS.fetch(new URL("/404.html", ctx.request.url));
    return new Response(sayfa.body, { status: 404, headers: { "content-type": "text/html; charset=utf-8", "x-robots-tag": "noindex" } });
  }
  return ctx.next();
}
