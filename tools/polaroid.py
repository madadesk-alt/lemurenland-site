"""Polaroid-Galerien in Blogartikeln und Bildnachweis für freie Fotos.

Im Markdown eines Artikels:

<div class="polaroids">
<figure data-bild="/bilder/frei-beispiel.jpg" data-fokus="0.5,0.4">Bildunterschrift</figure>
</div>

Daraus werden quadratische Abzüge mit weißem Rand, die sich per Klick vergrößern.
Für Fotos von Wikimedia Commons (frei-*.jpg) kommt unter den Artikel ein Bildnachweis.
"""
import html
import pathlib
import re
import urllib.request

ROOT = pathlib.Path(__file__).resolve().parent.parent
BILDER = ROOT / "content" / "bilder"
SCHRIFT = ("caveat-latin-500-normal.woff2", "https://cdn.jsdelivr.net/npm/@fontsource/caveat/files/caveat-latin-500-normal.woff2")

CSS = """<style>
@font-face{font-family:"Caveat";src:url(/assets/fonts/caveat-latin-500-normal.woff2) format("woff2");font-weight:500;font-display:swap}
.artikel .polaroids{display:grid;grid-template-columns:repeat(auto-fill,minmax(210px,1fr));gap:34px 26px;margin:44px 0 52px;padding:10px 4px}
.artikel figure.pola{margin:0;background:#fff;padding:11px 11px 0;box-shadow:0 1px 2px rgba(31,41,51,.10),0 8px 22px rgba(31,41,51,.16);transform:rotate(-2deg);transition:transform .25s ease,box-shadow .25s ease;position:relative}
.artikel figure.pola:nth-child(3n+2){transform:rotate(1.6deg) translateY(6px)}
.artikel figure.pola:nth-child(3n){transform:rotate(-.8deg) translateY(-4px)}
.artikel figure.pola:nth-child(4n){transform:rotate(2.4deg)}
.artikel figure.pola:hover,.artikel figure.pola:focus-within{transform:rotate(0) scale(1.04);box-shadow:0 2px 4px rgba(31,41,51,.12),0 16px 34px rgba(31,41,51,.22);z-index:2}
.artikel .pola button{all:unset;display:block;cursor:zoom-in;width:100%}
.artikel .pola button:focus-visible{outline:3px solid #E47B02;outline-offset:3px}
.artikel .pola img{display:block;width:100%;height:auto;aspect-ratio:1/1;object-fit:cover;background:#E9ECF0;margin:0;border-radius:0}
.artikel .pola figcaption{font-family:"Caveat","Segoe Print","Bradley Hand",cursive;font-size:23px;line-height:1.1;color:#2B3640;text-align:center;padding:12px 6px 16px;min-height:52px;display:flex;align-items:center;justify-content:center}
@media(max-width:600px){.artikel .polaroids{grid-template-columns:repeat(2,minmax(0,1fr));gap:22px 14px}.artikel figure.pola{padding:7px 7px 0}.artikel .pola figcaption{font-size:18px;min-height:44px;padding:8px 4px 10px}}
@media(prefers-reduced-motion:reduce){.artikel figure.pola{transition:none}}
dialog.pola-gross{border:0;padding:14px 14px 0;background:#fff;max-width:min(92vw,1100px);box-shadow:0 20px 60px rgba(0,0,0,.45)}
dialog.pola-gross::backdrop{background:rgba(20,26,32,.82)}
dialog.pola-gross img{display:block;max-width:100%;max-height:78vh;width:auto;height:auto;margin:0 auto}
dialog.pola-gross p{font-family:"Caveat","Segoe Print",cursive;font-size:26px;text-align:center;margin:10px 0 14px;color:#2B3640}
dialog.pola-gross .zu{position:absolute;top:6px;right:8px;border:0;background:#fff;font-size:30px;line-height:1;cursor:pointer;color:#1F2933;padding:2px 8px}
.foto-nachweis{font-size:13px;color:#52606D;margin-top:34px}
.foto-nachweis a{color:#52606D}
</style>
"""

JS = """<dialog class="pola-gross" aria-label="Foto"><button type="button" class="zu" aria-label="{zu}">×</button><img src="" alt=""><p></p></dialog>
<script>
(function(){var d=document.querySelector('dialog.pola-gross');if(!d||!d.showModal)return;
var i=d.querySelector('img'),p=d.querySelector('p');
document.querySelectorAll('.pola button').forEach(function(b){b.addEventListener('click',function(){
i.src=b.getAttribute('data-gross');var t=b.querySelector('img').alt;i.alt=t;p.textContent=t;d.showModal();});});
d.querySelector('.zu').addEventListener('click',function(){d.close();});
d.addEventListener('click',function(e){if(e.target===d)d.close();});})();
</script>
"""


def _freie_bilder():
    try:
        from daten import FREIE_BILDER
        return FREIE_BILDER
    except Exception:
        return {}


def _webp(out, name, quadrat, fokus):
    """Quadratischer Abzug (600 px) oder große Fassung (1600 px) als WebP; ohne Quelle der Originalpfad."""
    quelle = BILDER / name
    if not quelle.exists():
        return f"/bilder/{name}"
    try:
        from PIL import Image, ImageOps
    except ImportError:
        return f"/bilder/{name}"
    ziel_name = f"{quelle.stem}-{'pola600' if quadrat else 'gross1600'}.webp"
    ziel = out / "bilder-web" / ziel_name
    if not ziel.exists():
        ziel.parent.mkdir(parents=True, exist_ok=True)
        try:
            im = ImageOps.exif_transpose(Image.open(quelle)).convert("RGB")
        except Exception:
            return f"/bilder/{name}"
        if quadrat:
            im = ImageOps.fit(im, (600, 600), centering=fokus)
        else:
            im.thumbnail((1600, 1600))
        im.save(ziel, "WEBP", quality=80, method=4)
    return f"/bilder-web/{ziel_name}"


def _figur(out, m, en):
    attrs, text = m.group(1), m.group(2).strip()
    bild = re.search(r'data-bild="/bilder/([^"]+)"', attrs)
    if not bild:
        return m.group(0)
    name = bild.group(1)
    fokus = (0.5, 0.5)
    f = re.search(r'data-fokus="([\d.]+),([\d.]+)"', attrs)
    if f:
        fokus = (float(f.group(1)), float(f.group(2)))
    klein = _webp(out, name, True, fokus)
    gross = _webp(out, name, False, fokus)
    alt = html.escape(html.unescape(re.sub(r"<[^>]+>", "", text)), quote=True)
    hinweis = "Foto vergrößern" if not en else "Enlarge photo"
    return (f'<figure class="pola"><button type="button" data-gross="{gross}" aria-label="{hinweis}: {alt}">'
            f'<img src="{klein}" alt="{alt}" width="600" height="600" loading="lazy"></button>'
            f'<figcaption>{text}</figcaption></figure>')


def _nachweis(s, en, freie):
    m = re.search(r'(<article class="artikel text">)(.*?)(<ul class="tags">|</article>)', s, re.S)
    if not m or "Wikimedia Commons" in m.group(2):
        return s
    kopf = re.search(r'<section class="artikel-hero.*?</section>', s, re.S)
    bereich = (kopf.group(0) if kopf else "") + m.group(2)
    bereich = re.sub(r'<aside class="(passend|reise-tipp)".*?</aside>', "", bereich, flags=re.S)
    namen = []
    for n in re.findall(r"(frei-[a-z0-9-]+?)(?:-pola600|-gross1600|-\d+(?:x\d+)?)?\.(?:jpe?g|webp)", bereich):
        if n + ".jpg" in freie and n + ".jpg" not in namen:
            namen.append(n + ".jpg")
    if not namen:
        return s
    teile = []
    for n in namen:
        titel, autor, lizenz = freie[n]
        teile.append(f'{html.escape(autor)} ({lizenz})')
    satz = ("Photos: " if en else "Fotos: ") + ", ".join(teile) + (", via Wikimedia Commons." if en else ", über Wikimedia Commons.")
    absatz = f'<p class="foto-nachweis" style="font-size:13px;color:#52606D;margin-top:34px">{satz}</p>'
    return s[:m.end(2)] + absatz + s[m.end(2):]


def _schrift(out):
    ziel = out / "assets" / "fonts" / SCHRIFT[0]
    if ziel.exists():
        return
    ziel.parent.mkdir(parents=True, exist_ok=True)
    try:
        ziel.write_bytes(urllib.request.urlopen(SCHRIFT[1], timeout=60).read())
    except Exception as fehler:
        print("Schrift für Polaroids nicht geladen:", fehler)


LISTE_CSS = """<style>
.liste li a img{box-sizing:border-box;background:#fff;padding:10px;border-radius:0!important;box-shadow:0 2px 4px rgba(31,41,51,.10),0 10px 24px rgba(31,41,51,.16);transform:rotate(-1.2deg);transition:transform .25s ease,box-shadow .25s ease}
.liste li:nth-child(even) a img{transform:rotate(1.2deg)}
.liste li a:hover img,.liste li a:focus-visible img{transform:rotate(0) scale(1.02);box-shadow:0 3px 6px rgba(31,41,51,.12),0 16px 32px rgba(31,41,51,.20)}
.liste small{display:inline-block;margin-top:14px;padding-left:12px;border-left:3px solid #E47B02;color:#52606D}
@media(prefers-reduced-motion:reduce){.liste li a img{transition:none}}
</style>
"""


def anwenden(out):
    freie = _freie_bilder()
    galerien = 0
    for datei in [out / "blog" / "index.html", out / "en" / "blog" / "index.html"]:
        if datei.exists():
            s = datei.read_text(encoding="utf-8")
            if 'class="liste"' in s and "LISTE_POLA" not in s:
                datei.write_text(s.replace("</head>", "<!-- LISTE_POLA -->" + LISTE_CSS + "</head>", 1), encoding="utf-8")
    for datei in list(out.glob("blog/*/index.html")) + list(out.glob("en/blog/*/index.html")):
        s = alt = datei.read_text(encoding="utf-8")
        en = datei.relative_to(out).as_posix().startswith("en/")
        if 'class="polaroids"' in s:
            s = re.sub(r'<figure((?:\s+data-[a-z]+="[^"]*")+)\s*>(.*?)</figure>', lambda m: _figur(out, m, en), s, flags=re.S)
            s = s.replace("</head>", CSS + "</head>", 1)
            s = s.replace("</body>", JS.replace("{zu}", "Close" if en else "Schließen") + "</body>", 1)
            galerien += 1
        s = _nachweis(s, en, freie)
        if s != alt:
            datei.write_text(s, encoding="utf-8")
    if galerien:
        _schrift(out)
    return galerien
