#!/usr/bin/env python3
"""Baut die Lemurenland-Website aus content/ und site/vorlagen/ nach _site/."""
import html
import json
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

LOGO = ('<a href="/" class="kopf-logo" aria-label="Lemurenland – Startseite" '
        'style="position:static;font-family:\'League Gothic\',\'Arial Narrow\',sans-serif;font-weight:400;'
        'font-size:40px;line-height:1;letter-spacing:.03em;text-transform:none;color:#fff;text-decoration:none">Lemurenland</a>')

KOPF_CSS = ('<style>@media (max-width:640px){.kopf-logo{font-size:32px!important}}</style>\n')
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
    "Reisen": "/reisen/", "Reise anfragen": "/angebot-anfragen/", "Reisezeit": "/#reisezeit", "Lemurenland": "/",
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
            klein = ImageOps.fit(im, (800, 600)); klein.save(ziel / f"{stamm}-klein.jpg", quality=78, optimize=True, progressive=True)
        text = html.escape((eigener_text or medien.get(name) or "").strip())
        kacheln.append(
            f'<figure><button type="button" data-gross="/galerie/{stamm}-gross.jpg" data-text="{text}">'
            f'<img src="/galerie/{stamm}-klein.jpg" alt="{text}" loading="lazy" width="800" height="600"></button>'
            + (f"<figcaption>{text}</figcaption>" if text else "") + "</figure>")
    if not kacheln:
        return ""
    return GALERIE_CSS + (
        '<section class="galerie"><div class="w"><h2>Eindrücke von unterwegs</h2>'
        f'<div class="galerie-raster">{"".join(kacheln)}</div></div>'
        '<dialog class="galerie-gross"><button type="button" class="zu" aria-label="Schließen">×</button>'
        '<img alt=""><p></p></dialog></section>') + GALERIE_JS


GALERIE_CSS = """<style>
.galerie{padding:80px 0 96px;background:#F1ECE4;overflow:hidden}
.galerie h2{font-family:'League Gothic','Arial Narrow',sans-serif;font-weight:400;text-transform:uppercase;font-size:48px;letter-spacing:.02em;margin:0 0 36px;color:#1F2933}
.galerie-raster{display:flex;flex-wrap:wrap;justify-content:center;padding:10px 0}
.galerie figure{--r:-3deg;--y:0px;position:relative;z-index:1;width:330px;margin:14px -10px;background:#fff;padding:12px 12px 18px;min-height:0;box-shadow:0 8px 20px rgba(31,41,51,.18),0 1px 3px rgba(31,41,51,.12);transform:translateY(var(--y)) rotate(var(--r));transition:transform .35s cubic-bezier(.2,.8,.2,1),box-shadow .35s}
.galerie figure:nth-child(6n+2){--r:4deg;--y:14px}
.galerie figure:nth-child(6n+3){--r:-1.5deg;--y:-8px}
.galerie figure:nth-child(6n+4){--r:5deg;--y:10px}
.galerie figure:nth-child(6n+5){--r:-5deg;--y:-4px}
.galerie figure:nth-child(6n+6){--r:2deg;--y:16px}
.galerie figure:hover,.galerie figure:focus-within{z-index:10;transform:translateY(-6px) rotate(0deg) scale(1.1);box-shadow:0 18px 40px rgba(31,41,51,.28)}
.galerie figure button{display:block;width:100%;padding:0;border:0;background:none;cursor:zoom-in}
.galerie figure img{display:block;width:100%;height:auto;aspect-ratio:4/3;object-fit:cover}
.galerie figure button:focus-visible{outline:3px solid #E47B02;outline-offset:3px}
.galerie figcaption{font-size:15px;line-height:1.4;color:#3E4C59;margin-top:10px;min-height:2.8em;text-align:center;display:-webkit-box;-webkit-line-clamp:2;-webkit-box-orient:vertical;overflow:hidden}
.galerie-gross{border:0;padding:0;background:transparent;max-width:min(1100px,94vw)}
.galerie-gross::backdrop{background:rgba(17,24,31,.88)}
.galerie-gross img{display:block;max-width:100%;max-height:80vh;margin:0 auto;border-radius:4px}
.galerie-gross p{color:#F3F4F7;font-size:16px;line-height:1.5;margin:12px 0 0;max-width:60em}
.galerie-gross .zu{position:absolute;top:6px;right:10px;font-size:34px;line-height:1;color:#fff;background:rgba(0,0,0,.35);border:0;border-radius:50%;width:44px;height:44px;cursor:pointer}
@media (max-width:640px){.galerie figure{width:84vw;margin:12px auto}.galerie figure:nth-child(odd){--r:-2.5deg}.galerie figure:nth-child(even){--r:2.5deg}.galerie figure:hover,.galerie figure:focus-within{transform:rotate(0deg) scale(1.03)}}
@media (prefers-reduced-motion:reduce){.galerie figure{transition:none}}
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
    if name == "start.html":
        s = startseite_reisen(s)
        s = s.replace('href="#anfrage"', 'href="/angebot-anfragen/"')
    s = re.sub(r'<li><span>Preis</span><b>[^<]*</b></li>', '', s)
    if name.startswith("reise-"):
        s = reise_formular(s, name[len("reise-"):-len(".html")])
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
<link rel="stylesheet" href="/assets/seite.css?v={cssv}">
{favicon}</head>
<body>
<header class="kopf"><div class="w">
{logo}
<nav><a href="/reisen/">Reisen</a><a href="/#reisezeit">Reisezeit</a><a href="/uber-uns/">Über uns</a><a href="/blog/">Blog</a><a class="btn" href="/angebot-anfragen/">Reise anfragen</a></nav>
</div></header>
{vor}<main class="w">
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
.liste h2{font-size:22px}
.liste p{margin:0;color:var(--sl);font-size:16px}
.tags{display:flex;flex-wrap:wrap;gap:8px;padding:0;list-style:none;margin-top:40px}
.tags li{background:#F3F4F7;padding:4px 10px;border-radius:3px;font-size:14px;color:var(--sl)}
.fuss{border-top:1px solid #E4E7EB;color:var(--sl);font-size:15px}
.fuss .w{display:flex;flex-wrap:wrap;gap:20px;justify-content:space-between;padding-top:28px;padding-bottom:28px}
.fuss nav{display:flex;gap:22px}.fuss a{color:var(--sl)}
.artikel-hero{position:relative;min-height:62vh;display:flex;align-items:flex-end;color:#fff;background:var(--dk);overflow:hidden}
.artikel-hero img{position:absolute;inset:0;width:100%;height:100%;object-fit:cover}
.artikel-hero::after{content:"";position:absolute;inset:0;background:linear-gradient(to bottom,rgba(31,41,51,.15) 30%,rgba(31,41,51,.85))}
.artikel-hero .w{position:relative;z-index:1;width:100%;padding-bottom:48px}
.artikel-hero.ohne{min-height:0;padding-top:64px}
.artikel-hero p{margin:0 0 10px;font-size:15px;text-transform:uppercase;letter-spacing:.08em}
.artikel-hero p a{color:#fff}
.artikel-hero h1{margin:0;max-width:16em;color:#fff}
.artikel{max-width:42em;font-size:19px;line-height:1.75;margin-top:48px}
.artikel p{margin:0 0 1.1em}
.artikel h2,.artikel h3,.artikel h4,.artikel h5,.artikel h6{font-size:24px}
.artikel strong{font-weight:700}
.passend{max-width:42em;margin:48px 0 0;padding:28px;background:#F3F4F7;border-radius:4px}
.passend h2{margin:0 0 16px;font-size:22px}
.passend>div{display:grid;grid-template-columns:repeat(auto-fit,minmax(220px,1fr));gap:16px}
.reise-karte{display:block;text-decoration:none;color:var(--dk);background:#fff;border-radius:4px;overflow:hidden}
.reise-karte img{display:block;width:100%;aspect-ratio:3/2;object-fit:cover}
.reise-karte span{display:block;padding:12px 14px;color:#A85A00;font-weight:700;font-size:15px}
.reise-karte small{display:block;color:var(--mu);font-weight:400}
.reise-karte b{display:block;color:var(--dk);font-size:19px;margin:2px 0 6px}
.weitere{margin-top:72px}
.weitere>h2{font-size:30px;margin:0 0 20px}
.intro-blog{color:var(--sl);margin:-8px 0 32px}
.liste small{display:block;color:var(--mu);font-size:14px;margin-top:12px}
.liste h2{margin:4px 0 6px}
.reisen-h2{font-family:'League Gothic',sans-serif;font-weight:400;text-transform:uppercase;font-size:clamp(30px,8vw,44px);overflow-wrap:break-word;letter-spacing:.02em;margin:56px 0 12px}
.reisen-liste{display:grid;grid-template-columns:repeat(auto-fill,minmax(250px,1fr));gap:20px;list-style:none;padding:0;margin:0}
.reisen-liste .reise-karte{height:100%;background:#F3F4F7}
.ohne-bild{display:block;aspect-ratio:4/3;background:#E4E7EB;border-radius:4px}
.anf-hero{min-height:44vh}
.anf-lead{font-size:20px!important;text-transform:none!important;letter-spacing:0!important;max-width:34em;margin:18px 0 0!important;line-height:1.5}
.anf-raster{margin:56px 0 72px;display:grid;grid-template-columns:minmax(0,1fr) 340px;gap:48px;align-items:start}
.anf-form fieldset{border:0;padding:0;margin:0 0 40px}
.anf-form legend{font-family:'League Gothic',sans-serif;font-size:40px;text-transform:uppercase;letter-spacing:.02em;padding:0;margin:0 0 20px}
.feld{display:block;margin:0 0 22px;font-weight:700;font-size:16px}
.feld .lbl{display:block}
.hilfe{display:block;font-weight:400;color:var(--mu);font-size:15px;margin:2px 0 0}
.anf-form input:not([type=checkbox]):not([type=radio]),.anf-form select,.anf-form textarea{display:block;width:100%;margin-top:8px;font:inherit;font-weight:400;font-size:17px;padding:12px 14px;border:1px solid #CBD2D9;border-radius:3px;background:#fff;color:var(--dk)}
.anf-form textarea{resize:vertical}
.anf-form :focus-visible{outline:3px solid var(--or);outline-offset:2px}
.zwei{display:grid;grid-template-columns:1fr 1fr;gap:16px}
.zwei.eng{gap:10px}.zwei.eng select{margin-top:8px}
.wahl-raster{display:grid;grid-template-columns:repeat(auto-fill,minmax(190px,1fr));gap:10px;margin-top:12px}
.wahl,.chip{position:relative;cursor:pointer;font-weight:400}
.wahl input,.chip input{position:absolute;opacity:0;width:1px;height:1px}
.wahl span{display:block;height:100%;padding:14px 16px;border:1px solid #CBD2D9;border-radius:3px;background:#fff}
.wahl b{display:block;font-size:17px}.wahl small{display:block;color:var(--mu);font-size:14px;line-height:1.35;margin-top:2px}
.chips{display:flex;flex-wrap:wrap;gap:10px;margin-top:12px}
.chip span{display:inline-block;padding:9px 16px;border:1px solid #CBD2D9;border-radius:40px;background:#fff;font-size:16px}
.wahl input:checked+span,.chip input:checked+span{border-color:var(--dk);background:var(--dk);color:#fff}
.wahl input:checked+span small{color:#CBD2D9}
.wahl input:focus-visible+span,.chip input:focus-visible+span{outline:3px solid var(--or);outline-offset:2px}
.ck{display:flex;gap:12px;align-items:flex-start;font-size:16px;font-weight:400;margin:6px 0 0}
.ck input{margin-top:5px;width:18px;height:18px;flex:none;accent-color:var(--dk)}
.ck.klein{font-size:15px;margin-top:10px}
.anf-senden{border:0;font:inherit;font-weight:700;font-size:18px;padding:16px 34px;cursor:pointer}
.anf-fehler{background:#FDECEA;border-left:4px solid #B3261E;padding:14px 18px;margin:0 0 28px}
.hp{position:absolute;left:-9999px;width:1px;height:1px;overflow:hidden}
.anf-seite{position:sticky;top:24px;display:grid;gap:16px}
.anf-box{background:var(--dk);color:#fff;padding:24px 26px;border-radius:4px}
.anf-box h2{margin:0 0 10px;font-size:21px}
.anf-box p{margin:0 0 10px;font-size:16px}
.anf-kontakt a{display:block;color:#fff;font-weight:700;font-size:19px;text-decoration:none;margin-top:6px}
.anf-kontakt a:first-child{color:var(--or);font-size:24px}
.anf-schritte{margin:0;padding-left:20px;font-size:16px}
.anf-schritte li{margin:0 0 12px;padding-left:4px}
.anf-hell{background:#F3F4F7;color:var(--dk)}
@media (max-width:900px){.anf-raster{grid-template-columns:1fr}.anf-seite{position:static}}
@media (max-width:560px){.zwei{grid-template-columns:1fr}.anf-form legend{font-size:34px}}
@media (max-width:640px){.w{padding:0 20px}body{font-size:17px}.artikel{font-size:18px}.artikel-hero{min-height:48vh}}
"""


import hashlib
CSS_VERSION = hashlib.md5(CSS.encode("utf-8")).hexdigest()[:8]


def seite(titel, inhalt, vor=""):
    return KOPF.format(titel=html.escape(titel), logo=LOGO, favicon=FAVICON, vor=vor, cssv=CSS_VERSION) + inhalt + FUSS


def web_bild(url, breite, hoehe=None):
    """Verkleinerte Webfassung eines Bildes aus content/bilder (bei hoehe: zugeschnitten)."""
    if not url or not url.startswith("/bilder/"):
        return url
    quelle = CONTENT / "bilder" / url[len("/bilder/"):]
    if quelle.suffix.lower() not in (".jpg", ".jpeg", ".png", ".webp") or not quelle.exists():
        return url
    from PIL import Image, ImageOps
    name = f"{quelle.stem}-{breite}{'x' + str(hoehe) if hoehe else ''}.jpg"
    ziel = OUT / "bilder-web" / name
    if not ziel.exists():
        ziel.parent.mkdir(exist_ok=True)
        try:
            im = ImageOps.exif_transpose(Image.open(quelle)).convert("RGB")
        except Exception:
            return url
        im = ImageOps.fit(im, (breite, hoehe)) if hoehe else im
        if not hoehe:
            im.thumbnail((breite, breite * 2))
        im.save(ziel, quality=80, optimize=True, progressive=True)
    return f"/bilder-web/{name}"


REISE_INFO = {
    "nord-madagaskar": ("Nord-Madagaskar", "12 Tage", ["diego", "antsiranana", "norden madagaskar", "montagne d'ambre", "ankarana", "tsingy rouge", "joffreville", "nördlich"]),
    "nosy-be": ("Nosy Be", "5 Tage", ["nosy be", "lokobe", "nosy komba", "tanikely", "iranja", "parfüminsel"]),
    "osten-und-sainte-marie": ("Osten und Sainte-Marie", "11 Tage", ["sainte marie", "sainte-marie", "andasibe", "pangalanes", "nattes", "buckelwal", "walbeobachtung", "indri"]),
    "west-madagaskar": ("West-Madagaskar", "11 Tage", ["morondava", "kirindy", "belo sur mer", "bemaraha", "bekopaka", "allee der baobabs", "allée des baobabs", "tsingy de"]),
    "sued-madagaskar": ("Süd-Madagaskar", "13 Tage", ["isalo", "anja", "ambalavao", "ranomafana", "fianarantsoa", "antsirabe", "rn7", "tuléar", "ifaty", "onilahy", "mazana", "karenjy"]),
    "ost-und-sued-madagaskar": ("Ost- und Süd-Madagaskar", "15 Tage", ["andasibe", "isalo", "ranomafana", "ifaty"]),
    "makay-sued-nach-nord": ("Makay: Süd nach Nord", "16 Tage", ["makay"]),
}
REISE_BILD = {
    "nord-madagaskar": "/bilder/01-15.jpg", "nosy-be": "/bilder/01-65.jpg", "osten-und-sainte-marie": "/bilder/ost-u-st-marie.jpg",
    "west-madagaskar": "/bilder/imgp2260.jpg", "sued-madagaskar": "/bilder/imgp3695.jpg",
    "ost-und-sued-madagaskar": "/bilder/imgp1972.jpg", "makay-sued-nach-nord": "/bilder/9-scaled.jpg",
}


# Weitere Reisen und Ausflüge (aus site/reisen-neu.json)
NEUE_REISEN = {}
_neu = ROOT / "site" / "reisen-neu.json"
if _neu.exists():
    NEUE_REISEN = json.loads(_neu.read_text(encoding="utf-8"))
    for _slug, _r in NEUE_REISEN.items():
        REISE_INFO[_slug] = (_r["titel"], _r["dauer"], _r["woerter"])
        REISE_BILD[_slug] = _r["bild"]
        GALERIEN[_slug] = [(g[0], g[1]) if g[1] else g[0] for g in _r["galerie"]]
REGION_WAHL = {"Norden": "norden", "Nosy Be": "nosy-be", "Osten": "osten", "Westen": "westen", "Westküste": "westen", "Süden": "sueden"}
RUNDREISEN = ["nord-madagaskar", "sued-madagaskar", "ost-und-sued-madagaskar", "osten-und-sainte-marie", "west-madagaskar",
              "nosy-be", "makay-sued-nach-nord"] + [k for k, r in NEUE_REISEN.items() if r["art"] == "rund"]
AUSFLUEGE = [k for k, r in NEUE_REISEN.items() if r["art"] != "rund"]

# Freie Fotos von Wikimedia Commons: Datei -> (Titel auf Commons, Urheber, Lizenz)
FREIE_BILDER = {
    "frei-ambohimanga.jpg": ("Ambohimanga 14.jpg", "Olivier Lejade", "CC BY-SA 2.0"),
    "frei-ampefy-see.jpg": ("Le Lac d' Ampefy, Madagascar.jpg", "Dalbergiaada", "CC BY 4.0"),
    "frei-lily-wasserfall.jpg": ("Chute de la Lili.jpg", "dada bob", "CC BY 2.0"),
    "frei-berenty-kattas.jpg": ("Ringtailed Lemurs in Berenty.jpg", "David Dennis", "CC BY-SA 2.0"),
    "frei-berenty-sifaka.jpg": ("Verreaux's sifaka - Berenty Reserve 2012-09-27.jpg", "Swingmatism", "CC BY-SA 4.0"),
    "frei-ankarafantsika.jpg": ("Lake Ravelobe, Ankarafantsika National Park, Madagascar (4466571985).jpg", "Frank Vassen", "CC BY 2.0"),
    "frei-cirque-rouge.jpg": ("Le fabuleux Cirque Rouge de Mahajanga.jpg", "Koloina2006", "CC0"),
    "frei-mahajanga.jpg": ("Mahajanga Corniche.jpg", "Da flow", "CC BY-SA 3.0"),
    "frei-ankarokaroka.jpg": ("Canyon d'ankarokaroka.jpg", "Papango401", "CC BY-SA 4.0"),
    "frei-tsiribihina.jpg": ("Tsiribihina River.jpg", "Bernard Gagnon", "CC BY-SA 3.0"),
    "frei-belo-sur-mer.jpg": ("Pêche Belo sur mer, Madagascar.jpg", "Cactus0625", "CC BY-SA 4.0"),
    "frei-nosy-iranja.jpg": ("Nosy Iranja, Madagascar, 2025-09-17, DD 12.jpg", "Diego Delso", "CC BY-SA 4.0"),
    "frei-nosy-iranja-strand.jpg": ("Nosy Iranja, Madagascar, 2025-09-17, DD 18.jpg", "Diego Delso", "CC BY-SA 4.0"),
    "frei-dornenwald-ifaty.jpg": ("Spiny forest 1, Ifaty, Madagascar.jpg", "MeegsC", "CC BY-SA 3.0"),
    "frei-andringitra.jpg": ("Andringitra, Madagascar by Effervescing Elephant-11.jpg", "Chris (Effervescing Elephant)", "CC BY-SA 2.0"),
    "frei-andringitra-plateau.jpg": ("Andringitra, Madagascar by Effervescing Elephant-05.jpg", "Chris (Effervescing Elephant)", "CC BY-SA 2.0"),
    "frei-montagne-d-ambre.jpg": ("Waterfall Montagne d Ambre MS5563.jpg", "Marco Schmidt", "CC BY-SA 3.0"),
    "frei-masoala-strand.jpg": ("Plage de Masoala village en couchée de soleil.jpg", "Mendel264", "CC BY-SA 4.0"),
    "frei-mausmaki-mangabe.jpg": ("Brown Mouse Lemur, Nosy Mangabe, Madagascar.jpg", "Frank Vassen", "CC BY 2.0"),
    "frei-chamaeleon-mangabe.jpg": ("Antongil Leaf Chameleon, Nosy Mangabe, Madagascar (3899499361) (2).jpg", "Frank Vassen", "CC BY 2.0"),
    "frei-manakara-bahnhof.jpg": ("Manakara - train station.jpg", "Hardscarf", "CC BY-SA 3.0"),
    "frei-manakara-be.jpg": ("Manakara Be - north.jpg", "Hardscarf", "CC BY-SA 3.0"),
    "frei-manakara-fluss.jpg": ("Manakara river (cropped).jpg", "Hardscarf", "CC BY-SA 3.0"),
    "frei-zafimaniry-reis.jpg": ("Plantation du riz en pays Zafimanary.JPG", "Olivdediego", "CC BY-SA 4.0"),
    "frei-anakao.jpg": ("L'altra facia de la luna, Anakao, Madagascar (25990787371).jpg", "krishna naudin", "CC BY-SA 2.0"),
    "frei-anakao-dorf.jpg": ("Anakao Beach - 8604185680.jpg", "sussexbirder", "CC BY 2.0"),
    "frei-cap-sainte-marie.jpg": ("Falco peregrinus radama, Réserve du cap Sainte Marie, Madagascar.jpg", "Poulidori", "CC BY-SA 3.0"),
    "frei-tsaranoro.jpg": ("Tsaranoro reserve 2013 08.jpg", "Smiley.toerist", "CC BY-SA 4.0"),
    "frei-tsaranoro-2.jpg": ("Tsaranoro reserve 2013 07.jpg", "Smiley.toerist", "CC BY-SA 4.0"),
    "frei-tsaranoro-3.jpg": ("Tsaranoro reserve 2013 14.jpg", "Smiley.toerist", "CC BY-SA 4.0"),
    "frei-ranomafana-gecko.jpg": ("Satanic leaf-tailed gecko (Uroplatus phantasticus) Ranomafana 4.jpg", "Charles J. Sharp", "CC BY-SA 4.0"),
    "frei-mantadia.jpg": ("Mantadia 01.JPG", "Heinonlein", "CC BY-SA 4.0"),
    "frei-bemaraha.jpg": ("Parc Tsingy de Bemaraha, Madagascar.jpg", "Cactus0625", "CC BY-SA 4.0"),
    "frei-bemaraha-nadeln.jpg": ("Tsingy de Bemaraha 156.jpg", "Olivier Lejade", "CC BY-SA 2.0"),
    "frei-tsarabanjina.jpg": ("Nosy Tsarabanjina Mitsio (49058006).jpeg", "Eric Drakar", "CC BY-SA 3.0"),
    "frei-tsarabanjina-felsen.jpg": ("Two of the Four Brothers.jpg", "VisitingMadagascar", "CC BY-SA 2.0"),
    "frei-ambositra.jpg": ("Ambositra skyline.JPG", "Lemurbaby", "CC BY-SA 3.0"),
}


def freie_bilder_laden():
    import urllib.parse
    for datei, (titel, _, _) in FREIE_BILDER.items():
        ziel = CONTENT / "bilder" / datei
        if ziel.exists():
            continue
        url = "https://commons.wikimedia.org/wiki/Special:FilePath/" + urllib.parse.quote(titel.replace(" ", "_")) + "?width=1600"
        anfrage = urllib.request.Request(url, headers={"User-Agent": "LemurenlandWebsiteBuild/1.0 (info@lemurenland.de)"})
        try:
            ziel.write_bytes(urllib.request.urlopen(anfrage, timeout=60).read())
        except Exception as fehler:
            print("Bild nicht geladen:", datei, fehler)


def bildnachweis(seite_html):
    namen = sorted(set(m + ".jpg" for m in re.findall(r"(frei-[a-z0-9-]+?)(?:-gross|-klein|-\d+(?:x\d+)?)?\.jpg", seite_html)))
    if not namen:
        return ""
    import urllib.parse
    teile = []
    for n in namen:
        if n in FREIE_BILDER:
            titel, autor, lizenz = FREIE_BILDER[n]
            link = "https://commons.wikimedia.org/wiki/File:" + urllib.parse.quote(titel.replace(" ", "_"))
            teile.append(f'<a href="{link}" rel="noopener">{html.escape(autor)}</a> ({lizenz})')
    return ('<p style="max-width:1120px;margin:0 auto;padding:18px 32px;font-size:13px;color:#52606D">Fotos: '
            + ", ".join(teile) + ", über Wikimedia Commons.</p>")


def reisen_uebersicht():
    def raster(slugs):
        return f'<div class="reisen-raster">{"".join(bildkarte(x) for x in slugs)}</div>'
    return seite("Reisen", START_CSS + '<h1>Unsere Reisen</h1><p class="intro-blog">Jede Reise planen wir mit Ihnen individuell. '
                 'Die Programme sind Vorschläge, die wir an Ihre Zeit und Ihre Wünsche anpassen.</p>'
                 f'<h2 class="reisen-h2">Rundreisen</h2>{raster(RUNDREISEN)}'
                 '<h2 class="reisen-h2">Tagesausflüge und Kurzreisen</h2><p class="intro-blog">Ein bis drei Tage, als Ergänzung zu einer Rundreise '
                 f'oder für einen kurzen Aufenthalt.</p>{raster(AUSFLUEGE)}')


# Startseite: Abschnitt "Unsere Reisen" als feste Raster aus 2 x 4 Karten
START_REISEN = [
    ("grosse-rundreise", "Ganz Madagaskar", "Regenwald, Hochland, Süden, Norden und Strand in drei Wochen."),
    ("sued-madagaskar", "Süden", "Hochland, Isalo und die Strände von Ifaty."),
    ("nord-madagaskar", "Norden", "Tsingy, Smaragdmeer und der Bergwald der Montagne d’Ambre."),
    ("west-madagaskar", "Westen", "Allee der Baobabs, Morondava und die Tsingy."),
    ("ost-und-sued-madagaskar", "Osten und Süden", "Regenwald und Lemuren in Andasibe, dann bis ans Meer."),
    ("lemuren-naturreise", "Naturreise", "Eine Reise, die sich nach den Lemuren richtet."),
    ("osten-und-sainte-marie", "Osten", "Pangalanes-Kanal und die Insel Sainte-Marie."),
    ("makay-sued-nach-nord", "Expedition", "Trekking durch die Canyons des Makay."),
]
START_CSS = """<style>
.reisen-raster{display:grid;grid-template-columns:repeat(4,minmax(0,1fr));gap:20px}
.reisen-raster a{position:relative;height:420px;display:flex;flex-direction:column;justify-content:flex-end;text-decoration:none;color:#fff;overflow:hidden;border-radius:4px}
.reisen-raster img{position:absolute;inset:0;width:100%;height:100%;object-fit:cover}
.reisen-raster .schleier{position:absolute;inset:0;background:linear-gradient(to top,rgba(31,41,51,.92) 0%,rgba(31,41,51,.5) 45%,rgba(31,41,51,0) 75%)}
.reisen-raster .txt{position:relative;padding:22px;display:flex;flex-direction:column;gap:8px}
.reisen-raster .meta{font-size:15px;font-weight:700;color:#fff;margin:0}
.reisen-raster strong{font-family:'League Gothic','Arial Narrow',sans-serif;font-weight:400;text-transform:uppercase;font-size:34px;line-height:1;letter-spacing:.02em}
.reisen-raster .kurz{font-size:16px;line-height:1.45;color:#F3F4F7;display:-webkit-box;-webkit-line-clamp:3;-webkit-box-orient:vertical;overflow:hidden}
.reisen-raster .mehr{margin-top:6px;font-size:15px;font-weight:700;border-bottom:2px solid #E47B02;align-self:flex-start}
.reisen-alle{display:flex;justify-content:flex-end;margin-top:4px}
.reisen-alle a{display:inline-flex;align-items:center;gap:12px;font-weight:700;font-size:18px;color:#1F2933;text-decoration:none;border-bottom:2px solid #E47B02;padding-bottom:4px}
.reisen-alle a span{font-size:24px;line-height:1;transition:transform .25s}
.reisen-alle a:hover span{transform:translateX(6px)}
@media (max-width:1000px){.reisen-raster{grid-template-columns:repeat(2,minmax(0,1fr))}.reisen-raster a{height:380px}}
@media (max-width:520px){.reisen-raster{grid-template-columns:1fr}.reisen-raster a{height:340px}.reisen-alle{justify-content:flex-start}}
@media (prefers-reduced-motion:reduce){.reisen-alle a span{transition:none}}
</style>"""


ALT_REISEN = {
    "nord-madagaskar": ("Norden", "Tsingy, Smaragdmeer und der Bergwald der Montagne d’Ambre."),
    "sued-madagaskar": ("Süden", "Hochland, Isalo und die Strände von Ifaty."),
    "ost-und-sued-madagaskar": ("Osten und Süden", "Regenwald und Lemuren in Andasibe, dann bis ans Meer."),
    "osten-und-sainte-marie": ("Osten", "Pangalanes-Kanal und die Insel Sainte-Marie."),
    "west-madagaskar": ("Westen", "Allee der Baobabs, Morondava und die Tsingy."),
    "nosy-be": ("Nosy Be", "Nosy Komba, Nosy Tanikely und der Wald von Lokobe."),
    "makay-sued-nach-nord": ("Expedition", "Trekking durch die Canyons des Makay."),
}


def bildkarte(slug, region=None, kurz=None):
    if slug not in REISE_INFO:
        return ""
    titel, dauer, _ = REISE_INFO[slug]
    if region is None or kurz is None:
        r = NEUE_REISEN.get(slug)
        region, kurz = (r["region"], r["lead"]) if r else ALT_REISEN.get(slug, ("", ""))
    return (f'<a href="/reisen/{slug}/"><img src="{web_bild(REISE_BILD[slug], 640, 880)}" alt="" loading="lazy">'
            '<span class="schleier" aria-hidden="true"></span><span class="txt">'
            f'<span class="meta">{dauer} · {html.escape(region)}</span><strong>{html.escape(titel)}</strong>'
            f'<span class="kurz">{html.escape(kurz)}</span><span class="mehr">Reise ansehen</span></span></a>')


def startseite_reisen(s):
    anfang = s.find('<section id="reisen"')
    if anfang < 0:
        return s
    ende = s.find("</section>", anfang) + len("</section>")
    karten = [bildkarte(slug, region, kurz) for slug, region, kurz in START_REISEN]
    neu = (START_CSS + '<section id="reisen" style="background:#F9F9FB">'
           '<div style="max-width:1280px;margin:0 auto;box-sizing:border-box;padding:90px 40px;display:flex;flex-direction:column;gap:32px">'
           '<div style="display:flex;flex-wrap:wrap;justify-content:space-between;align-items:baseline;gap:16px">'
           '<h2 class="disp" style="margin:0;font-weight:700;font-size:52px;line-height:1.05">Unsere Reisen</h2>'
           '<span style="color:#52606D">Jede Route lässt sich an Ihre Wünsche anpassen.</span></div>'
           f'<div class="reisen-raster">{"".join(karten)}</div>'
           f'<div class="reisen-alle"><a href="/reisen/">Weitere Reisen ansehen <span aria-hidden="true">→</span></a></div>'
           '</div></section>')
    return s[:anfang] + neu + s[ende:]


def passende_reisen(text, anzahl=2):
    t = text.lower()
    wertung = []
    for slug, (_, _, woerter) in REISE_INFO.items():
        n = sum(t.count(w) for w in woerter)
        if n:
            wertung.append((n, slug))
    return [s for _, s in sorted(wertung, reverse=True)[:anzahl]]


def reise_karte(slug):
    titel, dauer, _ = REISE_INFO[slug]
    return (f'<a class="reise-karte" href="/reisen/{slug}/"><img src="{web_bild(REISE_BILD[slug], 600, 400)}" alt="" loading="lazy">'
            f'<span><small>{dauer}</small><b>{html.escape(titel)}</b>Reise ansehen</span></a>')


def artikel_karte(a):
    bild = web_bild(a.get("image"), 600, 450) if a.get("image") else ""
    auszug = html.escape((a.get("excerpt") or "")[:150].rsplit(" ", 1)[0] + "…") if a.get("excerpt") else ""
    return (f'<li><a href="/blog/{a["slug"]}/">' + (f'<img src="{bild}" alt="" loading="lazy">' if bild else '<span class="ohne-bild"></span>')
            + f'<small>{datum_de(a.get("date"))}</small><h2>{html.escape(a["title"])}</h2><p>{auszug}</p></a></li>')


def datum_de(d):
    d = str(d)
    return f"{d[8:10]}.{d[5:7]}.{d[0:4]}" if len(d) >= 10 else d


# ---------- Reiseanfrage ----------
EMPFAENGER = "info@lemurenland.de"
REGIONEN = [
    ("norden", "Norden", "Diego, Ankarana, Montagne d'Ambre"),
    ("sueden", "Süden & RN7", "Hochland, Ranomafana, Isalo"),
    ("osten", "Osten & Sainte-Marie", "Regenwald, Indris, Buckelwale"),
    ("westen", "Westen", "Baobabs, Tsingy, Kirindy"),
    ("nosy-be", "Nosy Be & Inseln", "Strand, Riffe, Lokobe"),
    ("makay", "Makay", "Canyons, Trekking, Expedition"),
    ("offen", "Noch offen", "Beraten Sie mich"),
]
REISE_REGION = {"nord-madagaskar": "norden", "sued-madagaskar": "sueden", "ost-und-sued-madagaskar": "sueden",
                "osten-und-sainte-marie": "osten", "west-madagaskar": "westen", "nosy-be": "nosy-be",
                "makay-sued-nach-nord": "makay"}
INTERESSEN = ["Lemuren & Tierwelt", "Wandern & Trekking", "Strand & Baden", "Begegnungen & Kultur", "Fotografie", "Ruhe & Erholung"]
MONATE = ["Januar", "Februar", "März", "April", "Mai", "Juni", "Juli", "August", "September", "Oktober", "November", "Dezember"]
HONEYPOT = '<div class="hp" aria-hidden="true"><label>Website<input name="website" tabindex="-1" autocomplete="off"></label></div><input type="hidden" name="t" value="">'
ZEIT_JS = "<script>document.querySelectorAll('input[name=t]').forEach(i=>i.value=Date.now());</script>"


def _opt(werte, leer):
    return f'<option value="">{leer}</option>' + "".join(f"<option>{html.escape(w)}</option>" for w in werte)


def reise_formular(s, slug):
    """Schliesst das kurze Anfrageformular einer Reiseseite an anfrage.php an."""
    titel, dauer, _ = REISE_INFO.get(slug, (slug, "", []))
    form = ('<form id="f" method="post" action="/anfrage.php">'
            f'<input type="hidden" name="reise" value="{html.escape(titel)}, {dauer}">'
            f'<label>Reise<input value="{html.escape(titel)}, {dauer}" readonly></label>'
            '<label>Ihr Name<input name="name" autocomplete="name" required></label>'
            '<label>Ihre E-Mail-Adresse<input name="email" type="email" autocomplete="email" required></label>'
            '<label>Reisezeitraum und Personenzahl<input name="zeitraum_personen" placeholder="z. B. Juni 2027, 2 Personen"></label>'
            '<label>Ihre Nachricht<textarea name="nachricht" rows="4"></textarea></label>'
            '<label class="ck"><input type="checkbox" name="datenschutz" value="ja" required><span>Ich habe die '
            '<a href="/datenschutzerklarung/" style="color:var(--dk)">Datenschutzerklärung</a> gelesen und bin einverstanden, '
            'dass meine Angaben zur Bearbeitung der Anfrage gespeichert werden.</span></label>'
            + HONEYPOT +
            '<button class="send" type="submit">Anfrage senden</button>'
            f'<p style="font-size:15px;margin:4px 0 0">Mehr Wünsche? <a href="/angebot-anfragen/?reise={slug}" style="color:var(--dk)">Zum ausführlichen Anfrageformular</a></p>'
            '</form><style>.hp{position:absolute;left:-9999px;width:1px;height:1px;overflow:hidden}</style>')
    s = re.sub(r'<form id="f">.*?</form>', lambda m: form, s, count=1, flags=re.S)
    s = s.replace("document.getElementById('f').addEventListener('submit',e=>{e.preventDefault();document.getElementById('ok').hidden=false;});", "")
    fehler = ("<script>if(/[?&]fehler=/.test(location.search)){var p=document.createElement('p');"
              "p.textContent='Ihre Anfrage konnte nicht gesendet werden. Bitte prüfen Sie Ihre Angaben oder schreiben Sie an " + EMPFAENGER + ".';"
              "p.style.cssText='background:#FDECEA;border-left:4px solid #B3261E;padding:12px 16px;margin:0';"
              "document.getElementById('f').prepend(p);}</script>")
    return s.replace("</body>", ZEIT_JS + fehler + "</body>", 1)


def anfrage_seite():
    def _opts(slugs):
        return "".join(f'<option data-s="{k}">{html.escape(REISE_INFO[k][0])} ({REISE_INFO[k][1]})</option>' for k in slugs if k in REISE_INFO)
    reisen = (f'<optgroup label="Rundreisen">{_opts(RUNDREISEN)}</optgroup>'
              f'<optgroup label="Tagesausflüge und Kurzreisen">{_opts(AUSFLUEGE)}</optgroup>')
    region = dict(REISE_REGION)
    region.update({k: REGION_WAHL[r["region"]] for k, r in NEUE_REISEN.items() if r["region"] in REGION_WAHL})
    regionen = "".join(f'<label class="wahl"><input type="checkbox" name="regionen[]" value="{html.escape(t)}" data-r="{k}">'
                       f'<span><b>{html.escape(t)}</b><small>{html.escape(u)}</small></span></label>' for k, t, u in REGIONEN)
    interessen = "".join(f'<label class="chip"><input type="checkbox" name="interessen[]" value="{html.escape(i)}"><span>{html.escape(i)}</span></label>'
                         for i in INTERESSEN)
    jahre = ["2027", "2028", "2029"]
    vor = ('<section class="artikel-hero anf-hero"><img src="' + web_bild("/bilder/01-65.jpg", 1800) + '" alt="Lagune an der Küste von Madagaskar">'
           '<div class="w"><h1>Ihre Reise anfragen</h1>'
           '<p class="anf-lead">Erzählen Sie uns, was Sie in Madagaskar erleben möchten. Wir stellen daraus eine Route zusammen, '
           'die zu Ihnen passt – unverbindlich und kostenlos.</p></div></section>')
    inhalt = f'''<div class="anf-raster">
<form class="anf-form" method="post" action="/anfrage.php">
<p class="anf-fehler" hidden>Ihre Anfrage konnte nicht gesendet werden. Bitte prüfen Sie Name, E-Mail-Adresse und die Einwilligung, oder schreiben Sie uns direkt an <a href="mailto:{EMPFAENGER}">{EMPFAENGER}</a>.</p>
<fieldset><legend>Ihre Reise</legend>
<div class="feld"><span class="lbl">Wohin soll es gehen?</span><span class="hilfe">Mehrere Regionen möglich.</span>
<div class="wahl-raster">{regionen}</div></div>
<label class="feld">Gibt es schon eine Reise, die Ihnen gefällt?
<select name="reise" id="reise"><option value="">Nein, ich möchte eine eigene Route</option>{reisen}</select></label>
<div class="zwei">
<div class="feld"><span class="lbl">Wann möchten Sie reisen?</span>
<div class="zwei eng"><select name="monat" aria-label="Monat">{_opt(MONATE, "Monat")}</select><select name="jahr" aria-label="Jahr">{_opt(jahre, "Jahr")}</select></div>
<label class="ck klein"><input type="checkbox" name="flexibel" value="ja"><span>Ich bin zeitlich flexibel</span></label></div>
<label class="feld">Wie lange?<select name="dauer">{_opt(["bis 10 Tage", "11 bis 14 Tage", "15 bis 21 Tage", "mehr als 3 Wochen", "weiß ich noch nicht"], "Reisedauer wählen")}</select></label>
</div>
<div class="zwei">
<label class="feld">Erwachsene<input type="number" name="erwachsene" min="1" max="30" value="2" inputmode="numeric"></label>
<label class="feld">Kinder (unter 12)<input type="number" name="kinder" min="0" max="20" value="0" inputmode="numeric"></label>
</div>
<div class="feld"><span class="lbl">Was ist Ihnen wichtig?</span><div class="chips">{interessen}</div></div>
<div class="feld"><span class="lbl">Wie möchten Sie übernachten?</span><div class="chips">
<label class="chip"><input type="radio" name="unterkunft" value="Einfach und landestypisch"><span>Einfach und landestypisch</span></label>
<label class="chip"><input type="radio" name="unterkunft" value="Komfortabel"><span>Komfortabel</span></label>
<label class="chip"><input type="radio" name="unterkunft" value="Besonders schön"><span>Besonders schön</span></label></div></div>
<label class="feld">Was sollten wir noch wissen?
<textarea name="nachricht" rows="5" placeholder="z. B. Hochzeitsreise, Sie möchten unbedingt Indris sehen, keine langen Fahrtage, schon einmal in Madagaskar gewesen …"></textarea></label>
</fieldset>
<fieldset><legend>Über Sie</legend>
<div class="zwei">
<label class="feld">Vorname*<input name="vorname" autocomplete="given-name" required></label>
<label class="feld">Nachname*<input name="nachname" autocomplete="family-name" required></label>
</div>
<div class="zwei">
<label class="feld">E-Mail-Adresse*<input type="email" name="email" autocomplete="email" required></label>
<label class="feld">Telefon<input type="tel" name="telefon" autocomplete="tel" placeholder="Für einen Rückruf"></label>
</div>
<div class="feld"><span class="lbl">Wie sollen wir uns melden?</span><div class="chips">
<label class="chip"><input type="radio" name="kontaktweg" value="E-Mail" checked><span>Per E-Mail</span></label>
<label class="chip"><input type="radio" name="kontaktweg" value="Telefon"><span>Per Telefon</span></label>
<label class="chip"><input type="radio" name="kontaktweg" value="Videogespräch"><span>Im Videogespräch</span></label></div></div>
<label class="feld">Wie sind Sie auf uns aufmerksam geworden?
<select name="quelle">{_opt(["Suchmaschine", "Empfehlung von Freunden", "Unser Blog", "Social Media", "Vortrag oder Messe", "Anders"], "Bitte wählen")}</select></label>
<label class="ck"><input type="checkbox" name="datenschutz" value="ja" required><span>Ich habe die <a href="/datenschutzerklarung/">Datenschutzerklärung</a> gelesen und bin einverstanden, dass meine Angaben zur Bearbeitung meiner Anfrage gespeichert und verwendet werden.*</span></label>
{HONEYPOT}
</fieldset>
<button class="btn anf-senden" type="submit">Anfrage senden</button>
<p class="hilfe">* Pflichtfelder. Alles andere hilft uns, Ihnen schneller einen passenden Vorschlag zu machen.</p>
</form>
<aside class="anf-seite">
<div class="anf-box">
<h2>Lieber persönlich sprechen?</h2>
<p>Rufen Sie uns an oder schreiben Sie uns.</p>
<p class="anf-kontakt"><a href="tel:+49540159554">+49 5401 59554</a><a href="mailto:{EMPFAENGER}">{EMPFAENGER}</a></p>
</div>
<div class="anf-box">
<h2>So geht es weiter</h2>
<ol class="anf-schritte">
<li><b>Sie schicken uns Ihre Wünsche.</b> Je mehr wir wissen, desto genauer wird der Vorschlag.</li>
<li><b>Wir melden uns persönlich</b> auf dem Weg, den Sie gewählt haben, und klären offene Fragen.</li>
<li><b>Sie erhalten Ihren Reisevorschlag</b> mit Route und Unterkünften. Wir ändern ihn, bis er passt.</li>
</ol>
</div>
<div class="anf-box anf-hell">
<p><b>Unverbindlich und kostenlos.</b> Eine Anfrage verpflichtet Sie zu nichts.</p>
<p><b>Mit Team vor Ort.</b> Wir planen mit unseren Partnern in Madagaskar und kennen die Strecken selbst.</p>
</div>
</aside>
</div>
<script>
(function(){{
var q=new URLSearchParams(location.search),r=q.get('reise'),map={json.dumps(region)};
var o=document.querySelector('#reise [data-s="'+r+'"]');if(o){{o.selected=true;}}if(r&&map[r]){{var c=document.querySelector('[data-r="'+map[r]+'"]');if(c)c.checked=true;}}
if(q.get('fehler'))document.querySelector('.anf-fehler').hidden=false;
}})();
</script>
{ZEIT_JS}'''
    return seite("Reise anfragen", inhalt, vor=vor)


def danke_seite():
    return seite("Vielen Dank", '<div class="text"><h1>Vielen Dank!</h1>'
                 '<p>Ihre Anfrage ist bei uns angekommen. Wir sehen sie uns in Ruhe an und melden uns persönlich bei Ihnen.</p>'
                 f'<p>Falls Sie in der Zwischenzeit etwas ergänzen möchten, schreiben Sie uns an <a href="mailto:{EMPFAENGER}">{EMPFAENGER}</a>.</p>'
                 '<p><a href="/blog/">Zum Blog</a> · <a href="/">Zur Startseite</a></p></div>')


ANFRAGE_PHP = r"""<?php
// Reiseanfrage per E-Mail weiterleiten
date_default_timezone_set('Europe/Berlin');
$ziel = 'EMPFAENGER';
function feld($n) { $v = $_POST[$n] ?? ''; if (is_array($v)) $v = implode(', ', $v); return trim(str_replace(["\r", "\0"], '', (string)$v)); }
function zurueck($url) { header('Location: ' . $url, true, 303); exit; }
if ($_SERVER['REQUEST_METHOD'] !== 'POST') zurueck('/angebot-anfragen/');
$formular = (strpos($_SERVER['HTTP_REFERER'] ?? '', '/reisen/') !== false) ? ($_SERVER['HTTP_REFERER']) : '/angebot-anfragen/';
// Spamschutz: verstecktes Feld muss leer sein, Formular nicht schneller als 3 Sekunden ausgefuellt
if (feld('website') !== '') zurueck('/anfrage-danke/');
$t = (int)feld('t'); if ($t > 0 && (microtime(true) * 1000 - $t) < 3000) zurueck('/anfrage-danke/');
$name = feld('name') !== '' ? feld('name') : trim(feld('vorname') . ' ' . feld('nachname'));
$name = str_replace("\n", ' ', $name);
$email = str_replace("\n", '', feld('email'));
if ($name === '' || !filter_var($email, FILTER_VALIDATE_EMAIL) || feld('datenschutz') !== 'ja' || mb_strlen(feld('nachricht')) > 5000) {
  zurueck(strtok($formular, '?#') . '?fehler=1#anfrage');
}
$felder = ['reise' => 'Reise', 'regionen' => 'Regionen', 'monat' => 'Monat', 'jahr' => 'Jahr', 'flexibel' => 'Zeitlich flexibel',
  'zeitraum_personen' => 'Zeitraum und Personen', 'dauer' => 'Reisedauer', 'erwachsene' => 'Erwachsene', 'kinder' => 'Kinder',
  'budget' => 'Budget pro Person', 'interessen' => 'Wichtig', 'unterkunft' => 'Unterkunft', 'nachricht' => 'Nachricht',
  'telefon' => 'Telefon', 'kontaktweg' => 'Kontakt gewünscht per', 'quelle' => 'Aufmerksam geworden durch'];
$text = "Neue Reiseanfrage über die Website\n\nName: $name\nE-Mail: $email\n";
foreach ($felder as $k => $label) { $v = feld($k); if ($v !== '') $text .= "$label: $v\n"; }
$text .= "\nEinwilligung Datenschutz: ja\nGesendet: " . date('d.m.Y H:i') . "\n";
$betreff = 'Reiseanfrage von ' . mb_substr($name, 0, 60) . (feld('reise') !== '' ? ' – ' . mb_substr(feld('reise'), 0, 60) : '');
$kopf = "From: Lemurenland Website <website@lemurenland.de>\r\nReply-To: $email\r\nContent-Type: text/plain; charset=UTF-8\r\n";
$ok = mail($ziel, '=?UTF-8?B?' . base64_encode($betreff) . '?=', $text, $kopf);
zurueck($ok ? '/anfrage-danke/' : strtok($formular, '?#') . '?fehler=1#anfrage');
""".replace("EMPFAENGER", EMPFAENGER)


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
    freie_bilder_laden()
    shutil.copytree(CONTENT / "bilder", OUT / "bilder")
    statisch = ROOT / "site" / "static"
    if statisch.exists():
        shutil.copytree(statisch, OUT / "assets", dirs_exist_ok=True)

    # Gestaltete Seiten
    bilder_vorbereiten()
    schreibe("/", statische_seite("start.html"))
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
        nachweis = bildnachweis(seite_html)
        if nachweis:
            seite_html = seite_html.replace("<footer", nachweis + "<footer", 1)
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
        if meta.get("slug", f.stem) == "angebot-anfragen":
            continue
        schreibe(f"/{meta.get('slug', f.stem)}/", seite(meta.get("title", f.stem),
                 f'<h1>{html.escape(meta.get("title", ""))}</h1><div class="text">{md(text)}</div>'))

    # Blog
    artikel = []
    for f in sorted((CONTENT / "blog").glob("*.md"), reverse=True):
        meta, text = front_matter(f)
        meta["_text"] = text
        artikel.append(meta)
    for i, meta in enumerate(artikel):
        text = meta["_text"]
        titel = html.escape(meta["title"])
        if meta.get("image"):
            vor = (f'<section class="artikel-hero"><img src="{web_bild(meta["image"], 1800)}" alt="{html.escape(meta.get("image_alt") or "")}">'
                   f'<div class="w"><p><a href="/blog/">Blog</a> · {datum_de(meta.get("date"))}</p><h1>{titel}</h1></div></section>')
        else:
            vor = (f'<section class="artikel-hero ohne"><div class="w"><p><a href="/blog/">Blog</a> · {datum_de(meta.get("date"))}</p>'
                   f'<h1>{titel}</h1></div></section>')
        tags = "".join(f"<li>{html.escape(t)}</li>" for t in meta.get("tags") or [])
        reisen = passende_reisen(meta["title"] + " " + " ".join(meta.get("tags") or []) + " " + text)
        reisen_html = (f'<aside class="passend"><h2>Passende Reise</h2><div>{"".join(reise_karte(r) for r in reisen)}</div></aside>' if reisen else "")
        weitere = [x for x in artikel if x is not meta][:3] if i == 0 else (artikel[max(0, i - 1):i] + artikel[i + 1:i + 3])[:3]
        weitere_html = f'<section class="weitere"><h2>Weitere Artikel</h2><ul class="liste">{"".join(artikel_karte(x) for x in weitere)}</ul></section>'
        schreibe(f"/blog/{meta['slug']}/", seite(meta["title"],
                 f'<article class="artikel text">{md(text)}' + (f'<ul class="tags">{tags}</ul>' if tags else "") + '</article>'
                 + reisen_html + weitere_html, vor=vor))
    schreibe("/blog/", seite("Blog",
             '<h1>Blog</h1><p class="intro-blog">Geschichten, Orte und Wissenswertes rund um Madagaskar.</p>'
             f'<ul class="liste">{"".join(artikel_karte(a) for a in artikel)}</ul>'))

    schreibe("/reisen/", reisen_uebersicht())

    # Reiseanfrage
    schreibe("/angebot-anfragen/", anfrage_seite())
    schreibe("/anfrage-danke/", danke_seite())
    (OUT / "anfrage.php").write_text(ANFRAGE_PHP, encoding="utf-8")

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
