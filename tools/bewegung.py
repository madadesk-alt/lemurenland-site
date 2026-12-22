"""Bewegte Startbilder: Baobabs mit Licht und Wolken, Boot auf bewegtem Wasser."""
import re

CSS = """<style>
.hb-wrap{overflow:hidden}
.hb-kb{position:absolute;inset:0;animation:hbKb 18s ease-in-out infinite alternate}
.hb-kb>img,.hb-kb>canvas,.hb-kb>svg{position:absolute;inset:0;width:100%;height:100%;object-fit:cover;display:block}
@keyframes hbKb{from{transform:scale(1)}to{transform:scale(1.12) translate(var(--dx,-1.5%),var(--dy,-1%))}}
.hb-licht{position:absolute;inset:0;background:radial-gradient(60% 70% at 12% 55%,rgba(255,178,90,.55),rgba(255,150,60,0) 70%);mix-blend-mode:soft-light;animation:hbAtem 9s ease-in-out infinite}
@keyframes hbAtem{0%,100%{opacity:.35}50%{opacity:1}}
@media (prefers-reduced-motion:reduce){.hb-kb,.hb-licht{animation:none}}
</style>
"""

def _boot(src, alt):
    i = f'<image href="{src}" width="1600" height="1204"/>'
    sp = 'calcMode="spline" keySplines=".4 0 .6 1;.4 0 .6 1;.4 0 .6 1" repeatCount="indefinite"'
    return (f'<div class="hero-slide hero-s2 hb-wrap"><div class="hb-kb" style="transform-origin:54% 48%;--dx:0%;--dy:0%">'
            f'<svg id="hb-meer" viewBox="0 0 1600 1204" preserveAspectRatio="xMidYMid slice" role="img" aria-label="{alt}"><defs>'
            '<filter id="hb-welle" filterUnits="userSpaceOnUse" x="0" y="470" width="1600" height="500">'
            '<feTurbulence type="fractalNoise" baseFrequency="0.004 0.035" numOctaves="2" seed="4" result="n">'
            '<animate attributeName="baseFrequency" dur="7s" values="0.004 0.035;0.0046 0.041;0.004 0.035" repeatCount="indefinite"/></feTurbulence>'
            '<feDisplacementMap in="SourceGraphic" in2="n" scale="9" xChannelSelector="R" yChannelSelector="G"/></filter>'
            '<linearGradient id="hb-gw" x1="0" y1="0" x2="0" y2="1"><stop offset="0" stop-color="#000"/><stop offset=".12" stop-color="#fff"/><stop offset=".85" stop-color="#fff"/><stop offset="1" stop-color="#000"/></linearGradient>'
            '<mask id="hb-mw" maskUnits="userSpaceOnUse"><rect x="0" y="490" width="1600" height="440" fill="url(#hb-gw)"/></mask>'
            '<radialGradient id="hb-gb"><stop offset=".55" stop-color="#fff"/><stop offset="1" stop-color="#000"/></radialGradient>'
            '<mask id="hb-mb" maskUnits="userSpaceOnUse"><ellipse cx="856" cy="560" rx="130" ry="115" fill="url(#hb-gb)"/></mask>'
            '<linearGradient id="hb-gg" x1="0" y1="0" x2="0" y2="1"><stop offset="0" stop-color="#000"/><stop offset=".3" stop-color="#fff"/><stop offset=".7" stop-color="#fff"/><stop offset="1" stop-color="#000"/></linearGradient>'
            '<mask id="hb-mg" maskUnits="userSpaceOnUse"><rect x="0" y="820" width="1600" height="190" fill="url(#hb-gg)"/></mask></defs>'
            + i +
            f'<g mask="url(#hb-mg)"><g>{i}<animateTransform attributeName="transform" type="translate" dur="8s" values="0 0;0 -9;0 2;0 0" keyTimes="0;.45;.8;1" {sp}/></g></g>'
            f'<g mask="url(#hb-mw)"><image href="{src}" width="1600" height="1204" filter="url(#hb-welle)"/></g><g id="hb-glanz"></g>'
            f'<g mask="url(#hb-mb)"><g>{i}'
            f'<animateTransform attributeName="transform" type="rotate" dur="5s" values="0 856 630;-0.7 856 630;0.5 856 630;0 856 630" keyTimes="0;.35;.7;1" {sp}/>'
            f'<animateTransform attributeName="transform" type="translate" additive="sum" dur="4s" values="0 0;0 -3;0 1.5;0 0" keyTimes="0;.4;.75;1" {sp}/>'
            '</g></g></svg></div></div>')

JS = """<script>
{
const still = matchMedia('(prefers-reduced-motion: reduce)').matches, ns = 'http://www.w3.org/2000/svg';
const meer = document.getElementById('hb-meer'), glanz = document.getElementById('hb-glanz');
if (meer && still) meer.pauseAnimations();
const klein = matchMedia('(max-width: 700px)').matches;
// Handy: das rechenintensive Wellenfilter weglassen, Boot und Gischt bewegen sich weiter
if (meer && klein) meer.querySelectorAll('[filter]').forEach(e => e.removeAttribute('filter'));
let sichtbar = true;
const buehne = (meer || document.getElementById('hb-wolken'))?.closest('.hero-slide')?.parentElement;
if (buehne && 'IntersectionObserver' in window) new IntersectionObserver(e => {
  sichtbar = e[0].isIntersecting;
  if (meer && !still) sichtbar ? meer.unpauseAnimations() : meer.pauseAnimations();
  if (sichtbar && window.hbWeiter) window.hbWeiter();
}).observe(buehne);
if (glanz && !still && !klein) for (let i = 0; i < 26; i++) {
  const c = document.createElementNS(ns, 'ellipse'), y = 520 + Math.random() * 360;
  c.setAttribute('cx', (Math.random() * 1600).toFixed(0)); c.setAttribute('cy', y.toFixed(0));
  c.setAttribute('rx', (2 + (y - 500) / 90).toFixed(1)); c.setAttribute('ry', '1.3');
  c.setAttribute('fill', '#fff'); c.setAttribute('opacity', '0');
  const a = document.createElementNS(ns, 'animate');
  a.setAttribute('attributeName', 'opacity'); a.setAttribute('values', '0;0;.85;0;0'); a.setAttribute('keyTimes', '0;.4;.5;.6;1');
  a.setAttribute('dur', (3 + Math.random() * 4).toFixed(1) + 's'); a.setAttribute('begin', (Math.random() * 5).toFixed(1) + 's');
  a.setAttribute('repeatCount', 'indefinite'); c.appendChild(a); glanz.appendChild(c);
}
const cv = document.getElementById('hb-wolken'), bild = document.getElementById('hb-baobab');
function wolken() {
  const W = 400, H = 300, ctx = cv.getContext('2d');
  const m = document.createElement('canvas'); m.width = W; m.height = H;
  const mc = m.getContext('2d'); mc.drawImage(bild, 0, 0, W, H);
  const md = mc.getImageData(0, 0, W, H), p = md.data;
  for (let y = 0; y < H; y++) for (let x = 0; x < W; x++) {
    const k = (y * W + x) * 4, r = p[k], b = p[k + 2], lum = (r + p[k + 1] + b) / 3;
    let a = Math.min(1, Math.max(0, (b - r + 12) / 30)) * Math.min(1, Math.max(0, (lum - 95) / 50));
    a *= Math.min(1, Math.max(0, (0.66 - y / H) / 0.12));
    p[k] = p[k + 1] = p[k + 2] = 255; p[k + 3] = a * 255;
  }
  mc.putImageData(md, 0, 0);
  const TW = 800, TH = 300, t = document.createElement('canvas'); t.width = TW; t.height = TH;
  const tc = t.getContext('2d'), td = tc.createImageData(TW, TH), q = td.data;
  const glatt = v => v * v * (3 - 2 * v);
  const okt = [[8, 4, .55], [16, 8, .28], [32, 16, .17]].map(([gx, gy, w]) => {
    const g = []; for (let i = 0; i < gx * (gy + 1); i++) g.push(Math.random()); return {gx, gy, w, g};
  });
  for (let y = 0; y < TH; y++) for (let x = 0; x < TW; x++) {
    let n = 0;
    for (const o of okt) {
      const fx = x / TW * o.gx, fy = y / TH * o.gy, x0 = Math.floor(fx), y0 = Math.floor(fy);
      const sx = glatt(fx - x0), sy = glatt(fy - y0), x1 = (x0 + 1) % o.gx, v = (i, j) => o.g[j * o.gx + i];
      const a = v(x0, y0) + (v(x1, y0) - v(x0, y0)) * sx, b = v(x0, y0 + 1) + (v(x1, y0 + 1) - v(x0, y0 + 1)) * sx;
      n += (a + (b - a) * sy) * o.w;
    }
    const s = Math.min(1, Math.max(0, (n - .5) / .22)), k = (y * TW + x) * 4;
    const z = glatt(s); q[k] = 255; q[k + 1] = 150 + 60 * z; q[k + 2] = 120 + 50 * z; q[k + 3] = z * 165;
  }
  tc.putImageData(td, 0, 0);
  const t0 = performance.now();
  function malen(now) {
    const off = ((now - t0) / 1000 * 50) % TW;
    ctx.globalCompositeOperation = 'copy'; ctx.drawImage(t, -off, 0, TW, H);
    ctx.globalCompositeOperation = 'source-over'; ctx.drawImage(t, TW - off, 0, TW, H);
    ctx.globalCompositeOperation = 'destination-in'; ctx.drawImage(m, 0, 0);
    if (!still && sichtbar) requestAnimationFrame(malen); else laeuft = false;
  }
  let laeuft = true;
  window.hbWeiter = () => { if (!laeuft && !still) { laeuft = true; requestAnimationFrame(malen); } };
  requestAnimationFrame(malen);
}
if (cv && bild) { if (bild.complete && bild.naturalWidth) setTimeout(wolken, 300); else bild.addEventListener('load', () => setTimeout(wolken, 300)); }
}
</script>
"""


def einbauen(html):
    m1 = re.search(r'<img class="hero-slide hero-s1" src="([^"]+)" alt="([^"]*)"([^>]*)>', html)
    m2 = re.search(r'<img class="hero-slide hero-s2" src="([^"]+)" alt="([^"]*)"[^>]*>', html)
    if not (m1 and m2):
        return html
    boot = _boot(m2.group(1), m2.group(2))
    html = html[:m2.start()] + boot + html[m2.end():]
    baobab = (f'<div class="hero-slide hero-s1 hb-wrap"><div class="hb-kb" style="animation:none">'
              f'<img id="hb-baobab" src="{m1.group(1)}" alt="{m1.group(2)}"{m1.group(3)}>'
              '<canvas id="hb-wolken" width="400" height="300" aria-hidden="true"></canvas></div></div>')
    html = html[:m1.start()] + baobab + html[m1.end():]
    html = html.replace("</head>", CSS + "</head>", 1)
    return html.replace("</body>", JS + "</body>", 1)


def vorschau(out):
    quelle = out.parent / "site" / "vorschau" / "index.html"
    if quelle.exists():
        (out / "vorschau").mkdir(exist_ok=True)
        (out / "vorschau" / "index.html").write_text(quelle.read_text(encoding="utf-8"), encoding="utf-8")
        (out / "vorschau" / ".htaccess").write_text('Header set X-Robots-Tag "noindex, nofollow"\n', encoding="utf-8")


def startseiten(out):
    vorschau(out)
    for datei in (out / "index.html", out / "en" / "index.html"):
        if datei.exists():
            datei.write_text(einbauen(datei.read_text(encoding="utf-8")), encoding="utf-8")
