(() => {
  const $ = id => document.getElementById(id);
  const fmt = (n, d = 2) => n.toLocaleString("tr-TR", { minimumFractionDigits: d, maximumFractionDigits: d });

  // Cached fetch: keeps results for `ttl` minutes in this browser.
  async function getJSON(key, url, ttl) {
    try {
      const c = JSON.parse(localStorage.getItem(key) || "null");
      if (c && Date.now() - c.t < ttl * 60000) return c.d;
    } catch (e) {}
    const r = await fetch(url);
    if (!r.ok) throw new Error(r.status);
    const d = await r.json();
    try { localStorage.setItem(key, JSON.stringify({ t: Date.now(), d })); } catch (e) {}
    return d;
  }

  // Current time in Dubai (UTC+4, no DST), as minutes since midnight.
  function dubaiMinutes() {
    const now = new Date();
    const m = (now.getUTCHours() * 60 + now.getUTCMinutes() + 240) % 1440;
    return m;
  }

  const hava = {0:"açık",1:"az bulutlu",2:"parçalı bulutlu",3:"bulutlu",45:"sisli",48:"sisli",51:"çisenti",53:"çisenti",55:"çisenti",61:"hafif yağmur",63:"yağmurlu",65:"sağanak",80:"sağanak",81:"sağanak",82:"kuvvetli sağanak",95:"gök gürültülü",96:"gök gürültülü",99:"gök gürültülü"};

  getJSON("md_hava3", "https://api.open-meteo.com/v1/forecast?latitude=25.2048&longitude=55.2708&current=temperature_2m,weather_code&daily=temperature_2m_max,temperature_2m_min,precipitation_probability_max,wind_gusts_10m_max,sunset&hourly=visibility&timezone=Asia%2FDubai&forecast_days=1", 30)
    .then(d => {
      const el = $("s-hava");
      const t = Math.round(d.current.temperature_2m);
      const hi = Math.round(d.daily.temperature_2m_max[0]), lo = Math.round(d.daily.temperature_2m_min[0]);
      if (el) el.innerHTML = `<span class="t">Hava · ${hava[d.current.weather_code] || ""} · ${lo}°/${hi}°</span><b>${t}°</b>`;
      const gb = $("s-gunes");
      if (gb && d.daily.sunset && d.daily.sunset[0]) { gb.innerHTML = `<span class="t">Gün batımı</span><b>${d.daily.sunset[0].slice(11, 16)}</b>`; gb.hidden = false; }
      // Automatic weather alert (only if no manual alert is shown)
      const u = $("uyari");
      if (!u || !u.hidden) return;
      const yagis = d.daily.precipitation_probability_max[0] || 0, ruzgar = d.daily.wind_gusts_10m_max[0] || 0;
      const sabahGorus = (d.hourly.visibility || []).slice(0, 10).filter(x => x != null);
      const sis = sabahGorus.length && Math.min(...sabahGorus) < 1000;
      const msj = [];
      if (yagis >= 60) msj.push("Bugün yağmur bekleniyor. Yollar kayganlaşabilir, vadilerden ve su birikintilerinden uzak dur.");
      if (ruzgar >= 50) msj.push("Kuvvetli rüzgar ve toz bekleniyor. Görüş mesafesine dikkat et, denize girme.");
      if (sis) msj.push("Sabah saatlerinde sis bekleniyor. Takip mesafesini artır, farlarını yak.");
      if (hi >= 45) msj.push("Aşırı sıcak bekleniyor. Öğle saatlerinde dışarıda kalma, bol su iç.");
      if (msj.length) { $("uyari-metin").textContent = msj.join(" "); u.hidden = false; }
    }).catch(() => { const el = $("s-hava"); if (el) el.hidden = true; });

  Promise.all([getJSON("md_altin", "https://api.gold-api.com/price/XAU", 30)])
    .then(([g]) => {
      const el = $("s-altin"); if (!el || !g.price) return;
      el.innerHTML = `<span class="t">Altın 22K</span><b>${fmt(g.price / 31.1034768 * 3.6725 * 22 / 24)} AED</b>`;
    }).catch(() => { const el = $("s-altin"); if (el) el.hidden = true; });

  getJSON("md_deniz", "https://marine-api.open-meteo.com/v1/marine?latitude=25.23&longitude=55.18&current=sea_surface_temperature&timezone=Asia%2FDubai", 60)
    .then(d => {
      const el = $("s-deniz"); const v = d.current && d.current.sea_surface_temperature;
      if (!el || v == null) return;
      el.innerHTML = `<span class="t">Deniz</span><b>${Math.round(v)}°</b>`; el.hidden = false;
    }).catch(() => {});

  getJSON("md_kur", "https://open.er-api.com/v6/latest/AED", 180)
    .then(d => {
      const el = $("s-kur"); if (!el || !d.rates || !d.rates.TRY) return;
      el.innerHTML = `<span class="t">1 AED</span><b>${fmt(d.rates.TRY)} TL</b>`;
    }).catch(() => { const el = $("s-kur"); if (el) el.hidden = true; });

  // Imsakiye (Ramadan timetable) for pages that include #imsakiye
  const im = $("imsakiye");
  if (im) {
    const y = im.dataset.yil, a = im.dataset.ay;
    getJSON(`md_imsak_${y}_${a}`, `https://api.aladhan.com/v1/hijriCalendarByCity/${y}/${a}?city=Dubai&country=AE&method=16`, 1440)
      .then(d => {
        const bugun = new Date(Date.now() + 4 * 3600000).toISOString().slice(0, 10).split("-").reverse().join("-");
        const gunler = ["Paz","Pzt","Sal","Çar","Per","Cum","Cmt"];
        const aylar = ["Oca","Şub","Mar","Nis","May","Haz","Tem","Ağu","Eyl","Eki","Kas","Ara"];
        const rows = d.data.map((g, i) => {
          const [dd, mm, yy] = g.date.gregorian.date.split("-").map(Number);
          const wd = gunler[new Date(Date.UTC(yy, mm - 1, dd)).getUTCDay()];
          const t = k => g.timings[k].slice(0, 5);
          return `<tr${g.date.gregorian.date === bugun ? ' class="bugun"' : ""}><td>${i + 1}</td><td>${dd} ${aylar[mm - 1]} ${wd}</td><td>${t("Fajr")}</td><td>${t("Sunrise")}</td><td>${t("Maghrib")}</td><td>${t("Isha")}</td></tr>`;
        }).join("");
        $("imsakiye-tablo").innerHTML = `<table><thead><tr><th>Gün</th><th>Tarih</th><th>İmsak</th><th>Güneş</th><th>İftar</th><th>Yatsı</th></tr></thead><tbody>${rows}</tbody></table>`;
        im.querySelector(".not").textContent = "Dubai için hesaplanan vakitler (AlAdhan). Takvim hilalin görülmesine göre bir gün kayabilir; resmi takvimle birkaç dakika fark olabilir.";
      }).catch(() => { im.querySelector(".not").textContent = "İmsakiye şu an yüklenemedi, sayfayı yenileyip tekrar dene."; });
  }
})();

/* Mobil kaydırmalı kartlar: nokta göstergesi */
(function(){var L=document.querySelectorAll('#akis,.rehberler .izgara');for(var q=0;q<L.length;q++)(function(a){var k=a.children;if(k.length<2)return;
var n=a.nextElementSibling&&a.nextElementSibling.classList.contains('akis-nokta')?a.nextElementSibling:null;
if(!n){n=document.createElement('div');n.className='akis-nokta';n.setAttribute('aria-hidden','true');a.parentNode.insertBefore(n,a.nextSibling);}
for(var i=0;i<k.length;i++)n.appendChild(document.createElement('i'));
function g(){var w=k[0].offsetWidth+14,x=Math.round(a.scrollLeft/w);if(a.scrollLeft+a.clientWidth>=a.scrollWidth-4)x=k.length-1;for(var j=0;j<n.children.length;j++)n.children[j].className=j===x?'on':'';}
a.addEventListener('scroll',function(){requestAnimationFrame(g)},{passive:true});g();})(L[q]);})();

/* Şeritte canlı Dubai saati */
(function(){var el=document.querySelector('#s-saat b');if(!el)return;
function t(){try{el.textContent=new Date().toLocaleTimeString('tr-TR',{timeZone:'Asia/Dubai',hour:'2-digit',minute:'2-digit'})}catch(e){}}
t();setInterval(t,15000);})();

/* Şeritte tarih her zaman Dubai'deki bugünün tarihi */
(function(){var el=document.querySelector('.serit .tarih b');if(!el)return;
try{el.textContent=new Date().toLocaleDateString('tr-TR',{timeZone:'Asia/Dubai',day:'numeric',month:'long',year:'numeric',weekday:'long'}).replace(/ (\S+)$/,', $1')}catch(e){}})();

(function(){if(!window.matchMedia||matchMedia('(hover:none)').matches)return;
document.addEventListener('pointermove',function(e){var el=e.target.closest&&e.target.closest('.panel,.bilgi,.rkart,.takip .wrap');if(!el)return;var r=el.getBoundingClientRect();el.style.setProperty('--mx',(e.clientX-r.left)+'px');el.style.setProperty('--my',(e.clientY-r.top)+'px')},{passive:true})})();
