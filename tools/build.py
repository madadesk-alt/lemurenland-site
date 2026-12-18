#!/usr/bin/env python3
"""Baut die Lemurenland-Website aus content/ und site/vorlagen/ nach _site/."""
import html
import re
import shutil
import urllib.request
from pathlib import Path

import markdown
import yaml

ROOT = Path(__file__).resolve().parent.parent
CONTENT = ROOT / "content"
VORLAGEN = ROOT / "site" / "vorlagen"
OUT = ROOT / "_site"

FONTS = {
    "josefin-sans-latin-400-normal.woff2": "josefin-sans",
    "josefin-sans-latin-600-normal.woff2": "josefin-sans",
    "josefin-sans-latin-700-normal.woff2": "josefin-sans",
    "league-gothic-latin-400-normal.woff2": "league-gothic",
}

# Platzhalterbilder der Entwürfe -> echte Fotos aus content/bilder
BILDER = {
    "img/hero-baobabs.jpg": "/bilder/ty-sary-ity-dia-atao-fond-fa-tsy-ilay-baobab-misy-mena-masoandro-io.jpg",
    "img/lagune.jpg": "/bilder/01-65.jpg",
    "img/hochland.jpg": "/bilder/imgp3695.jpg",
    "img/baobab-meer.jpg": "/bilder/imgp2774.jpg",
}

LOGO = ('<a href="/" aria-label="Lemurenland – Startseite" style="display:inline-flex;align-items:center;line-height:0">'
        '<img src="/assets/logo-dunkel.png" alt="Lemurenland – Ihre Reise durch Madagaskar" width="232" height="110" '
        'class="kopf-logo" style="position:static;inset:auto;display:block;height:110px;width:auto;max-width:none;object-fit:contain"></a>')
# Weißer Kopfbereich für die gestalteten Seiten (Logo in dunklem Braun bleibt lesbar)
KOPF_CSS = ('<style>@media (max-width:640px){.kopf-logo{height:80px!important}}</style>\n')
FAVICON = ('<link rel="icon" type="image/png" sizes="48x48" href="/assets/favicon-48.png">\n'
           '<link rel="icon" type="image/png" sizes="512x512" href="/assets/favicon-512.png">\n'
           '<link rel="apple-touch-icon" href="/assets/apple-touch-icon.png">\n')

REISEN_REIHENFOLGE = [
    "sued-madagaskar", "ost-und-sued-madagaskar", "osten-und-sainte-marie",
    "west-madagaskar", "nosy-be", "makay-sued-nach-nord",
]

LINKS = {
    "Über uns": "/uber-uns/", "Mehr über uns": "/uber-uns/", "Blog": "/blog/",
    "Impressum": "/impressum/", "Datenschutz": "/datenschutzerklarung/",
    "Datenschutzerklärung": "/datenschutzerklarung/", "AGB": "/agb/",
    "Reisen": "/#reisen", "Reisezeit": "/#reisezeit", "Lemurenland": "/",
}


# Bildergalerien der Reisen (Dateien aus content/bilder, Bildunterschrift aus medien.json)
def _serie(endung, nummern):
    return [f"{n}{endung}" for n in nummern]

GALERIEN = {
    "osten-und-sainte-marie": _serie("-ost-u-st-marie-2.jpg", [8, 18, 10, 11, 14, 12, 9, 15, 16, 1, 19, 20, 21, 2]),
    "west-madagaskar": ["2-west-1.jpeg", "9-west-1.jpg", "18-west-1.jpeg", "6-west-1.jpg", "5-west-1.jpg", "4-west-1.jpg",
                        "8west-1.jpg", "7-west-1.jpg", "17-west-1.jpeg", "1-west-1.jpg", "11-west-1.jpg", "3-west-1.jpg"],
    "ost-und-sued-madagaskar": ["18-ost-u-st-marie-2.jpg", "14-ost-u-st-marie-2.jpg"]
        + _serie("-ost-und-sued-1.jpg", [3, 6, 11, 4, 5, 9, 7, 13, 15, 16, 17, 14]),
    "sued-madagaskar": _serie("-ost-und-sued-1.jpg", [11, 3, 6, 5, 4, 9, 7, 13, 15, 16, 8, 14]),
    "nord-madagaskar": [
        ("01-15.jpg", "Die Tsingy Rouges: rote Erosionsnadeln bei Antsiranana."),
        ("01-96.jpg", "Tsingy Rouges im Nachmittagslicht."),
        ("01-100.jpg", "Türkisfarbenes Wasser am Smaragdmeer."),
        ("01-133.jpg", "Mit dem Boot unterwegs auf dem Smaragdmeer."),
        ("01-89.jpg", "Eine Piroge im flachen Wasser der Lagune."),
        ("01-138.jpg", "Weißer Sandstrand im Norden der Insel."),
        ("01-109.jpg", "Die grauen Kalksteinnadeln der Tsingy von Ankarana."),
        ("01-68-1.jpg", "Hängebrücke über den Tsingy."),
        ("01-141.jpg", "Wegweiser zum heiligen Wasserfall im Nationalpark Montagne d'Ambre."),
        ("01-47.jpg", "Ein Lemur im Wald des Nordens."),
        ("01-63.jpg", "Braunmaki im Trockenwald."),
        ("01-60.jpg", "Ein winziges Blattchamäleon (Brookesia)."),
        ("01-14.jpg", "Felsformationen an der Küste im Abendlicht."),
        ("01-84.jpg", "Blick über die Küste im Norden."),
    ],
    "nosy-be": [
        ("nosy-be-andilana-1.jpg", "Der Strand von Andilana auf Nosy Be."),
        ("01-101.jpg", "Im Urwald von Lokobe, dem letzten Primärwald von Nosy Be."),
        ("01-29.jpg", "Blick aus dem Hotelgarten auf das Meer."),
    ],
    "makay-sued-nach-nord": ["9-scaled.jpg", "23-scaled.jpg", "12-scaled.jpg", "17a-scaled.jpg", "25-scaled.jpg",
                             "29-scaled.jpg", "54-scaled.jpg", "60-scaled.jpg", "21-scaled-e1706202672868.jpg", "3-scaled.jpg"],
}


def bilder_vorbereiten():
    try:
        from PIL import Image  # noqa
    except ImportError:
        import subprocess, sys
        subprocess.run([sys.executable, "-m", "pip", "install", "-q", "pillow"], check=True)


def galerie_html(slug, medien):
    namen = GALERIEN.get(slug)
    if not namen:
        return ""
    from PIL import Image, ImageOps
    ziel = OUT / "galerie"
    ziel.mkdir(exist_ok=True)
    kacheln = []
    for eintrag in namen:
        name, eigener_text = (eintrag if isinstance(eintrag, tuple) else (eintrag, None))
        quelle = CONTENT / "bilder" / name
        if not quelle.exists():
            continue
        stamm = Path(name).stem
        if not (ziel / f"{stamm}-gross.jpg").exists():
            im = ImageOps.exif_transpose(Image.open(quelle)).convert("RGB")
            gross = im.copy(); gross.thumbnail((1600, 1600)); gross.save(ziel / f"{stamm}-gross.jpg", quality=82, optimize=True, progressive=True)
            klein = ImageOps.fit(im, (600, 450)); klein.save(ziel / f"{stamm}-klein.jpg", quality=78, optimize=True, progressive=True)
        text = html.escape((eigener_text or medien.get(name) or "").strip())
        kacheln.append(
            f'<figure><button type="button" data-gross="/galerie/{stamm}-gross.jpg" data-text="{text}">'
            f'<img src="/galerie/{stamm}-klein.jpg" alt="{text}" loading="lazy" width="600" height="450"></button>'
            + (f"<figcaption>{text}</figcaption>" if text else "") + "</figure>")
    if not kacheln:
        return ""
    return GALERIE_CSS + (
        '<section class="galerie"><div class="w"><h2>Eindrücke von unterwegs</h2>'
        f'<div class="galerie-raster">{"".join(kacheln)}</div></div>'
        '<dialog class="galerie-gross"><button type="button" class="zu" aria-label="Schließen">×</button>'
        '<img alt=""><p></p></dialog></section>') + GALERIE_JS


GALERIE_CSS = """<style>
.galerie{padding:72px 0;background:#F9F9FB}
.galerie h2{font-family:'League Gothic','Arial Narrow',sans-serif;font-weight:400;text-transform:uppercase;font-size:48px;letter-spacing:.02em;margin:0 0 28px;color:#1F2933}
.galerie-raster{display:grid;grid-template-columns:repeat(auto-fill,minmax(240px,1fr));gap:20px}
.galerie figure{margin:0}
.galerie figure button{display:block;width:100%;padding:0;border:0;background:none;cursor:zoom-in;border-radius:4px;overflow:hidden}
.galerie figure img{display:block;width:100%;height:auto;aspect-ratio:4/3;object-fit:cover;transition:transform .3s}
.galerie figure button:hover img{transform:scale(1.03)}
.galerie figure button:focus-visible{outline:3px solid #E47B02;outline-offset:3px}
.galerie figcaption{font-size:14px;line-height:1.45;color:#3E4C59;margin-top:8px;display:-webkit-box;-webkit-line-clamp:3;-webkit-box-orient:vertical;overflow:hidden}
.galerie-gross{border:0;padding:0;background:transparent;max-width:min(1100px,94vw)}
.galerie-gross::backdrop{background:rgba(17,24,31,.88)}
.galerie-gross img{display:block;max-width:100%;max-height:80vh;margin:0 auto;border-radius:4px}
.galerie-gross p{color:#F3F4F7;font-size:16px;line-height:1.5;margin:12px 0 0;max-width:60em}
.galerie-gross .zu{position:absolute;top:6px;right:10px;font-size:34px;line-height:1;color:#fff;background:rgba(0,0,0,.35);border:0;border-radius:50%;width:44px;height:44px;cursor:pointer}
@media (prefers-reduced-motion:reduce){.galerie figure img{transition:none}}
</style>
"""

GALERIE_JS = """<script>
(function(){var d=document.querySelector('.galerie-gross');if(!d||!d.showModal)return;var i=d.querySelector('img'),p=d.querySelector('p');
document.querySelectorAll('.galerie figure button').forEach(function(b){b.addEventListener('click',function(){i.src=b.dataset.gross;i.alt=b.dataset.text||'';p.textContent=b.dataset.text||'';d.showModal();});});
d.querySelector('.zu').addEventListener('click',function(){d.close();});d.addEventListener('click',function(e){if(e.target===d)d.close();});})();
</script>
"""


def front_matter(path):
    text = path.read_text(encoding="utf-8")
    m = re.match(r"^---\n(.*?)\n---\n(.*)$", text, re.S)
    if not m:
        return {}, text
    return yaml.safe_load(m.group(1)) or {}, m.group(2)


def md(text):
    return markdown.markdown(text, extensions=["extra", "sane_lists"])


def schreibe(rel, inhalt):
    ziel = OUT / rel.strip("/") / "index.html" if not rel.endswith(".html") else OUT / rel.strip("/")
    ziel.parent.mkdir(parents=True, exist_ok=True)
    ziel.write_text(inhalt, encoding="utf-8")


HERO_SLIDES = [
    ("/bilder/ty-sary-ity-dia-atao-fond-fa-tsy-ilay-baobab-misy-mena-masoandro-io.jpg", "Allee der Baobabs bei Sonnenuntergang"),
    ("/bilder/01-133.jpg", "Boot auf türkisfarbenem Meer im Norden Madagaskars"),
]
HERO_CSS = """<style>
.hero-slide{position:absolute;inset:0;width:100%;height:100%;object-fit:cover}
.hero-slide+.hero-slide{opacity:0;animation:heroWechsel 16s ease-in-out infinite}
@keyframes heroWechsel{0%,42%{opacity:0}50%,92%{opacity:1}100%{opacity:0}}
@media (prefers-reduced-motion:reduce){.hero-slide+.hero-slide{animation:none;opacity:0}}
</style>
"""


def hero_slider(s):
    alt = re.search(r'<img src="img/hero-baobabs.jpg" alt="Allee der Baobabs bei Sonnenuntergang"[^>]*>', s)
    if not alt:
        return s
    bilder = "".join(
        f'<img class="hero-slide" src="{src}" alt="{html.escape(text)}"' + (' fetchpriority="high"' if i == 0 else ' loading="lazy"') + '>'
        for i, (src, text) in enumerate(HERO_SLIDES))
    s = s[:alt.start()] + bilder + s[alt.end():]
    return s.replace("</head>", HERO_CSS + "</head>", 1)


def statische_seite(name):
    s = (VORLAGEN / name).read_text(encoding="utf-8")
    if name == "start.html":
        s = hero_slider(s)
    for alt, neu in BILDER.items():
        s = s.replace(alt, neu)
    s = s.replace("url(fonts/", "url(/assets/fonts/")
    s = re.sub(r'<span class="draft">[^<]*bisherigen[^<]*</span>', "", s)

    s = re.sub(r'<a([^>]*?)href="#"(?=[^>]*>([^<]*)<)', lambda m: (
        f'<a{m.group(1)}href="{LINKS[m.group(2).strip()]}"' if m.group(2).strip() in LINKS else m.group(0)), s)
    s = re.sub(r'<div data-picture-slot="contain"[^>]*>Logo</div>', LOGO, s)
    s = re.sub(r'<a class="logo" href="[^"]*">Lemurenland</a>', LOGO, s)
    s = s.replace("</head>", FAVICON + KOPF_CSS + "</head>", 1)
    # Reisekarten auf der Startseite der Reihe nach verlinken
    karten = iter(REISEN_REIHENFOLGE)
    s = re.sub(r'<a href="#" (style="flex:0 0 290px)', lambda m: f'<a href="/reisen/{next(karten, "")}/" {m.group(1)}', s)
    return s


KOPF = """<!DOCTYPE html>
<html lang="de">
<head>
<meta charset="utf-8">
<meta name="viewport" content="width=device-width, initial-scale=1">
<meta name="robots" content="noindex, nofollow">
<title>{titel} – Lemurenland</title>
<link rel="stylesheet" href="/assets/seite.css">
{favicon}</head>
<body>
<header class="kopf"><div class="w">
{logo}
<nav><a href="/#reisen">Reisen</a><a href="/#reisezeit">Reisezeit</a><a href="/uber-uns/">Über uns</a><a href="/blog/">Blog</a><a class="btn" href="/#anfrage">Reise anfragen</a></nav>
</div></header>
<main class="w">
"""

FUSS = """</main>
<footer class="fuss"><div class="w">
<span>© Lemurenland</span>
<nav><a href="/impressum/">Impressum</a><a href="/datenschutzerklarung/">Datenschutz</a><a href="/agb/">AGB</a></nav>
</div></footer>
</body>
</html>
"""

CSS = """@font-face{font-family:'Josefin Sans';font-weight:400;font-display:swap;src:url(/assets/fonts/josefin-sans-latin-400-normal.woff2) format('woff2')}
@font-face{font-family:'Josefin Sans';font-weight:600;font-display:swap;src:url(/assets/fonts/josefin-sans-latin-600-normal.woff2) format('woff2')}
@font-face{font-family:'Josefin Sans';font-weight:700;font-display:swap;src:url(/assets/fonts/josefin-sans-latin-700-normal.woff2) format('woff2')}
@font-face{font-family:'League Gothic';font-weight:400;font-display:swap;src:url(/assets/fonts/league-gothic-latin-400-normal.woff2) format('woff2')}
:root{--or:#E47B02;--dk:#1F2933;--sl:#3E4C59;--mu:#52606D;--bg:#F9F9FB}
*{box-sizing:border-box}
body{margin:0;font:18px/1.65 'Josefin Sans',system-ui,sans-serif;color:var(--dk);background:#fff}
.w{max-width:1120px;margin:0 auto;padding:0 32px}
a{color:#A85A00}
.kopf{background:var(--dk);color:#fff}
.kopf .w{display:flex;flex-wrap:wrap;gap:20px;align-items:center;justify-content:space-between;padding-top:16px;padding-bottom:16px}
.logo{font-family:'League Gothic',sans-serif;font-size:34px;letter-spacing:.04em;text-transform:uppercase;color:#fff;text-decoration:none}
.kopf nav{display:flex;flex-wrap:wrap;gap:26px;align-items:center;font-size:14px;text-transform:uppercase;letter-spacing:.08em}
.kopf nav a{color:#fff;text-decoration:none}
.btn{background:var(--or);color:var(--dk)!important;padding:11px 20px;border-radius:3px;font-weight:700}
main{padding-top:56px;padding-bottom:80px}
h1{font-family:'League Gothic',sans-serif;font-weight:400;font-size:clamp(48px,7vw,84px);line-height:.95;text-transform:uppercase;letter-spacing:.02em;margin:0 0 24px}
h2,h3,h4,h5,h6{font-weight:700;line-height:1.25;margin:1.6em 0 .5em}
h2{font-size:30px}h3{font-size:24px}h4,h5,h6{font-size:19px}
.text{max-width:46em}
.text img{max-width:100%;height:auto;border-radius:4px;margin:12px 0}
.meta{color:var(--mu);font-size:15px;margin:0 0 28px}
.titelbild{width:100%;max-height:520px;object-fit:cover;border-radius:4px;margin:0 0 36px}
.liste{display:grid;grid-template-columns:repeat(auto-fill,minmax(300px,1fr));gap:32px;padding:0;list-style:none}
.liste a{text-decoration:none;color:var(--dk);display:block}
.liste img{width:100%;aspect-ratio:4/3;object-fit:cover;border-radius:4px;background:#E4E7EB}
.liste h2{font-size:22px;margin:14px 0 6px}
.liste p{margin:0;color:var(--sl);font-size:16px}
.tags{display:flex;flex-wrap:wrap;gap:8px;padding:0;list-style:none;margin-top:40px}
.tags li{background:#F3F4F7;padding:4px 10px;border-radius:3px;font-size:14px;color:var(--sl)}
.fuss{border-top:1px solid #E4E7EB;color:var(--sl);font-size:15px}
.fuss .w{display:flex;flex-wrap:wrap;gap:20px;justify-content:space-between;padding-top:28px;padding-bottom:28px}
.fuss nav{display:flex;gap:22px}.fuss a{color:var(--sl)}
@media (max-width:640px){.w{padding:0 20px}body{font-size:17px}}
"""


def seite(titel, inhalt):
    return KOPF.format(titel=html.escape(titel), logo=LOGO, favicon=FAVICON) + inhalt + FUSS


def datum_de(d):
    d = str(d)
    return f"{d[8:10]}.{d[5:7]}.{d[0:4]}" if len(d) >= 10 else d


def main():
    if OUT.exists():
        shutil.rmtree(OUT)
    OUT.mkdir()

    # Schriften und Bilder
    fonts = OUT / "assets" / "fonts"
    fonts.mkdir(parents=True)
    for datei, paket in FONTS.items():
        url = f"https://cdn.jsdelivr.net/npm/@fontsource/{paket}/files/{datei}"
        (fonts / datei).write_bytes(urllib.request.urlopen(url, timeout=60).read())
    (OUT / "assets" / "seite.css").write_text(CSS, encoding="utf-8")
    shutil.copytree(CONTENT / "bilder", OUT / "bilder")
    statisch = ROOT / "site" / "static"
    if statisch.exists():
        shutil.copytree(statisch, OUT / "assets", dirs_exist_ok=True)

    # Gestaltete Seiten
    schreibe("/", statische_seite("start.html"))
    bilder_vorbereiten()
    medien = {}
    if (CONTENT / "medien.json").exists():
        import json
        medien = {m["datei"].split("/")[-1]: m.get("alt", "") for m in json.loads((CONTENT / "medien.json").read_text(encoding="utf-8"))}
    for v in sorted(VORLAGEN.glob("reise-*.html")):
        slug = v.stem[len('reise-'):]
        seite_html = statische_seite(v.name)
        gal = galerie_html(slug, medien)
        if gal:
            seite_html = seite_html.replace('<section class="inc">', gal + '<section class="inc">', 1)
        schreibe(f"/reisen/{slug}/", seite_html)

    # Übrige Reisen (noch ohne eigenes Design)
    for f in sorted((CONTENT / "reisen").glob("*.md")):
        meta, text = front_matter(f)
        ziel = f"/reisen/{meta.get('slug', f.stem)}/"
        if (OUT / ziel.strip("/") / "index.html").exists():
            continue
        bild = f'<img class="titelbild" src="{meta["image"]}" alt="">' if meta.get("image") else ""
        schreibe(ziel, seite(meta.get("title", f.stem), f'{bild}<div class="text">{md(text)}</div>'))

    # Seiten
    for f in sorted((CONTENT / "seiten").glob("*.md")):
        meta, text = front_matter(f)
        schreibe(f"/{meta.get('slug', f.stem)}/", seite(meta.get("title", f.stem),
                 f'<h1>{html.escape(meta.get("title", ""))}</h1><div class="text">{md(text)}</div>'))

    # Blog
    artikel = []
    for f in sorted((CONTENT / "blog").glob("*.md"), reverse=True):
        meta, text = front_matter(f)
        artikel.append(meta)
        bild = f'<img class="titelbild" src="{meta["image"]}" alt="{html.escape(meta.get("image_alt") or "")}">' if meta.get("image") else ""
        tags = "".join(f"<li>{html.escape(t)}</li>" for t in meta.get("tags") or [])
        schreibe(f"/blog/{meta['slug']}/", seite(meta["title"],
                 f'<h1>{html.escape(meta["title"])}</h1><p class="meta">{datum_de(meta.get("date"))}</p>{bild}'
                 f'<div class="text">{md(text)}</div>' + (f'<ul class="tags">{tags}</ul>' if tags else "")))
    karten = "".join(
        f'<li><a href="/blog/{a["slug"]}/">'
        + (f'<img src="{a["image"]}" alt="" loading="lazy">' if a.get("image") else '<img alt="">')
        + f'<h2>{html.escape(a["title"])}</h2><p>{datum_de(a.get("date"))}</p></a></li>'
        for a in artikel)
    schreibe("/blog/", seite("Blog", f'<h1>Blog</h1><ul class="liste">{karten}</ul>'))

    # 404, robots, Server-Einstellungen
    schreibe("/404.html", seite("Seite nicht gefunden",
             '<h1>Seite nicht gefunden</h1><p>Diese Seite gibt es nicht. <a href="/">Zur Startseite</a></p>'))
    (OUT / "robots.txt").write_text("User-agent: *\nDisallow: /\n", encoding="utf-8")
    (OUT / ".htaccess").write_text(
        "Options -Indexes\nErrorDocument 404 /404.html\n"
        "Header set X-Robots-Tag \"noindex, nofollow\"\n", encoding="utf-8")

    seiten = len(list(OUT.rglob("index.html")))
    print(f"Fertig: {seiten} Seiten, {len(artikel)} Blogartikel")


if __name__ == "__main__":
    main()
