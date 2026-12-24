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

import sys as _sys
_sys.path.insert(0, str(Path(__file__).resolve().parent))
from daten import *  # noqa: F401,F403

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

LOGO = ('<a href="/" class="kopf-logo" aria-label="Lemurenland – Startseite" style="position:static;display:inline-flex;line-height:0">'
        '<img src="/assets/lemurenland-logo.webp?v=1" alt="Lemurenland" width="133" height="64" loading="eager" '
        'style="position:static;inset:auto;height:64px;width:auto;filter:drop-shadow(0 0 1px #fff) drop-shadow(0 0 1px #fff) drop-shadow(0 0 3px rgba(255,255,255,.7))"></a>')

KOPF_CSS = ('<style>@media (max-width:640px){.kopf-logo img{height:50px!important}}</style>\n')
FAVICON = ('<link rel="icon" type="image/png" sizes="48x48" href="/assets/favicon-48.png?v=2">\n'
           '<link rel="icon" type="image/png" sizes="512x512" href="/assets/favicon-512.png?v=2">\n'
           '<link rel="apple-touch-icon" href="/assets/apple-touch-icon.png?v=2">\n')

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
        if not (ziel / f"{stamm}-gross.webp").exists():
            im = ImageOps.exif_transpose(Image.open(quelle)).convert("RGB")
            gross = im.copy(); gross.thumbnail((1600, 1600)); gross.save(ziel / f"{stamm}-gross.webp", "WEBP", quality=80, method=4)
            klein = ImageOps.fit(im, (800, 600)); klein.save(ziel / f"{stamm}-klein.webp", "WEBP", quality=76, method=4)
        text = html.escape((eigener_text or medien.get(name) or "").strip())
        kacheln.append(
            f'<figure><button type="button" data-gross="/galerie/{stamm}-gross.webp" data-text="{text}">'
            f'<img src="/galerie/{stamm}-klein.webp" alt="{text}" loading="lazy" width="800" height="600"></button>'
            + (f"<figcaption>{text}</figcaption>" if text else "") + "</figure>")
    if not kacheln:
        return ""
    return GALERIE_CSS + (
        '<section class="galerie"><div class="w"><h2>Eindrücke von unterwegs</h2>'
        f'<div class="galerie-raster">{"".join(kacheln)}</div></div>'
        '<dialog class="galerie-gross"><button type="button" class="zu" aria-label="Schließen">×</button>'
        '<img alt=""><p></p></dialog></section>') + GALERIE_JS





def front_matter(path):
    text = path.read_text(encoding="utf-8")
    m = re.match(r"^---\n(.*?)\n---\n(.*)$", text, re.S)
    if not m:
        return {}, text
    meta = yaml.safe_load(m.group(1)) or {}
    if meta.get("slug") in BLOG_DATUM:
        meta["date"] = BLOG_DATUM[meta["slug"]]
    return meta, m.group(2)


def md(text):
    return markdown.markdown(text, extensions=["extra", "sane_lists"])


def schreibe(rel, inhalt):
    ziel = OUT / rel.strip("/") / "index.html" if not rel.endswith(".html") else OUT / rel.strip("/")
    ziel.parent.mkdir(parents=True, exist_ok=True)
    ziel.write_text(inhalt, encoding="utf-8")


HERO_SLIDES = [
    ("/bilder/ty-sary-ity-dia-atao-fond-fa-tsy-ilay-baobab-misy-mena-masoandro-io.jpg", "Allee der Baobabs bei Sonnenuntergang"),
    ("/bilder/01-133.jpg", "Boot auf türkisfarbenem Meer im Norden Madagaskars"),
    ("/bilder/1-madaschleife-1.jpg", "Zwei Geländewagen zwischen Baobabs"),
]
HERO_CSS = """<style>
.hero-slide{position:absolute;inset:0;width:100%;height:100%;object-fit:cover}
.hero-slide+.hero-slide{opacity:0;animation:heroWechsel 24s ease-in-out infinite}
.hero-s2{animation-delay:8s!important}.hero-s3{animation-delay:16s!important}
@keyframes heroWechsel{0%{opacity:0}5%{opacity:1}33%{opacity:1}38%{opacity:0}100%{opacity:0}}
@media (prefers-reduced-motion:reduce){.hero-slide+.hero-slide{animation:none;opacity:0}}
</style>
"""


def hero_slider(s):
    alt = re.search(r'<img src="img/hero-baobabs.jpg" alt="Allee der Baobabs bei Sonnenuntergang"[^>]*>', s)
    if not alt:
        return s
    bilder = "".join(
        f'<img class="hero-slide hero-s{i + 1}" src="{src}" alt="{html.escape(text)}"' + (' fetchpriority="high"' if i == 0 else ' loading="lazy"') + '>'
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
    s = re.sub(r'<span class="draft">[^<]*</span>', "", s)
    s = re.sub(r'<div class="split"[^>]*>\s*<figure[^>]*><blockquote[^>]*>„\[Zitat eines Kunden\]“.*?</div>', "", s, flags=re.S)
    for alt, neu in DE_KORREKTUR.items():
        s = s.replace(alt, neu)

    s = re.sub(r'<a([^>]*?)href="#"(?=[^>]*>([^<]*)<)', lambda m: (
        f'<a{m.group(1)}href="{LINKS[m.group(2).strip()]}"' if m.group(2).strip() in LINKS else m.group(0)), s)
    s = re.sub(r'<div data-picture-slot="contain"[^>]*>Logo</div>', LOGO, s)
    s = re.sub(r'<a class="logo" href="[^"]*">Lemurenland</a>', LOGO, s)
    s = s.replace("</head>", FAVICON + KOPF_CSS + "</head>", 1)
    if name == "start.html":
        s = startseite_reisen(s)
        s = reisezeit_html(s)
        s = warum_icons(s)
        s = s.replace('<nav class="caps" style="display:flex;flex-wrap:wrap;gap:30px;', '<nav class="caps" style="display:flex;flex-wrap:wrap;gap:18px;', 1)
        s = s.replace('<div data-picture-slot style="width:100%;aspect-ratio:4 / 3;background:#F3F4F7;color:#52606D;font-size:14px;display:flex;align-items:center;justify-content:center">Foto: Lova Sandkämper</div>',
                      f'<img src="{web_bild("/bilder/lova.jpeg", 900)}" alt="Lova Sandkämper, Gründerin von Lemurenland" loading="lazy" '
                      'style="width:100%;aspect-ratio:4 / 5;max-height:620px;object-fit:cover;object-position:center 20%;border-radius:3px">', 1)
        s = s.replace('<a href="#anfrage" style="color:#1F2933;background:#E47B02', TELEFON + '<a href="#anfrage" style="color:#1F2933;background:#E47B02', 1)
        s = s.replace('href="#anfrage"', 'href="/angebot-anfragen/"')
    s = re.sub(r'<li><span>Preis</span><b>[^<]*</b></li>', '', s)
    if name.startswith("reise-"):
        s = re.sub(r'(<nav class="caps")(>.*?)(<a class="btn")', lambda m: m.group(1) + ' style="display:flex;flex-wrap:wrap;align-items:center;gap:18px"' + m.group(2) + TELEFON + m.group(3), s, count=1, flags=re.S)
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
<nav><a href="/reisen/">Reisen</a><a href="/#reisezeit">Reisezeit</a><a href="/uber-uns/">Über uns</a><a href="/blog/">Blog</a><a class="sozial" href="https://www.facebook.com/lemurenland.Madagaskar" target="_blank" rel="noopener" aria-label="Lemurenland auf Facebook" title="Facebook" style="display:inline-flex"><svg width="38" height="38" viewBox="0 0 32 32" aria-hidden="true"><circle cx="16" cy="16" r="16" fill="#1877F2"/><path fill="#fff" d="M17.6 25v-7.4h2.5l.4-2.9h-2.9v-1.8c0-.8.2-1.4 1.4-1.4h1.6V8.9c-.3 0-1.2-.1-2.3-.1-2.3 0-3.8 1.4-3.8 3.9v2h-2.5v2.9h2.5V25z"/></svg></a><a class="sozial" href="https://www.instagram.com/lemurenlandreise/" target="_blank" rel="noopener" aria-label="Lemurenland auf Instagram" title="Instagram" style="display:inline-flex"><svg width="38" height="38" viewBox="0 0 32 32" aria-hidden="true"><circle cx="16" cy="16" r="16" fill="#E4405F"/><rect x="9" y="9" width="14" height="14" rx="4" fill="none" stroke="#fff" stroke-width="1.8"/><circle cx="16" cy="16" r="3.3" fill="none" stroke="#fff" stroke-width="1.8"/><circle cx="20.2" cy="11.8" r="1" fill="#fff"/></svg></a><a class="kopf-tel" href="tel:+49540159554" style="color:#E47B02;font-weight:700;font-size:19px;text-decoration:none;white-space:nowrap;letter-spacing:.02em">+49 5401 59554</a><a class="btn" href="/angebot-anfragen/">Reise anfragen</a></nav>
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
    name = f"{quelle.stem}-{breite}{'x' + str(hoehe) if hoehe else ''}.webp"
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
        im.save(ziel, "WEBP", quality=80, method=4)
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
REGION_WAHL = {"Norden": "norden", "Nosy Be": "nosy-be", "Osten": "osten", "Westen": "westen", "Westküste": "westen", "Süden": "sueden",
               "Hochland": "hochland", "Nordwesten": "nordwesten", "Nordosten": "masoala", "Südosten": "tiefer-sueden",
               "Hochland und Süden": "sueden", "Hochland und Südosten": "hochland"}
REGION_EINZELN = {"ifaty-riff": "suedwesten", "rn7-und-anakao": "suedwesten", "tiefer-sueden": "tiefer-sueden"}
RUNDREISEN = ["nord-madagaskar", "sued-madagaskar", "ost-und-sued-madagaskar", "osten-und-sainte-marie", "west-madagaskar",
              "nosy-be", "makay-sued-nach-nord"] + [k for k, r in NEUE_REISEN.items() if r["art"] == "rund"]
AUSFLUEGE = [k for k, r in NEUE_REISEN.items() if r["art"] != "rund"]

# Freie Fotos von Wikimedia Commons: Datei -> (Titel auf Commons, Urheber, Lizenz)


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
    namen = sorted(set(m + ".jpg" for m in re.findall(r"(frei-[a-z0-9-]+?)(?:-gross|-klein|-\d+(?:x\d+)?)?\.(?:jpg|webp)", seite_html)))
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


TELEFON = '<a class="sozial" href="https://www.facebook.com/lemurenland.Madagaskar" target="_blank" rel="noopener" aria-label="Lemurenland auf Facebook" title="Facebook" style="display:inline-flex"><svg width="38" height="38" viewBox="0 0 32 32" aria-hidden="true"><circle cx="16" cy="16" r="16" fill="#1877F2"/><path fill="#fff" d="M17.6 25v-7.4h2.5l.4-2.9h-2.9v-1.8c0-.8.2-1.4 1.4-1.4h1.6V8.9c-.3 0-1.2-.1-2.3-.1-2.3 0-3.8 1.4-3.8 3.9v2h-2.5v2.9h2.5V25z"/></svg></a><a class="sozial" href="https://www.instagram.com/lemurenlandreise/" target="_blank" rel="noopener" aria-label="Lemurenland auf Instagram" title="Instagram" style="display:inline-flex"><svg width="38" height="38" viewBox="0 0 32 32" aria-hidden="true"><circle cx="16" cy="16" r="16" fill="#E4405F"/><rect x="9" y="9" width="14" height="14" rx="4" fill="none" stroke="#fff" stroke-width="1.8"/><circle cx="16" cy="16" r="3.3" fill="none" stroke="#fff" stroke-width="1.8"/><circle cx="20.2" cy="11.8" r="1" fill="#fff"/></svg></a><a class="kopf-tel" href="tel:+49540159554" style="color:#E47B02;font-weight:700;font-size:19px;text-decoration:none;white-space:nowrap;letter-spacing:.02em">+49 5401 59554</a>'




def warum_icons(s):
    for text, (farbe, pfade) in WARUM_ICONS.items():
        alt = f'<li style="border-top:3px solid #E47B02;padding-top:16px;font-weight:600">{text}</li>'
        svg = (f'<svg aria-hidden="true" width="64" height="64" viewBox="0 0 48 48" fill="none" stroke="{farbe}" stroke-width="1.6" '
               f'stroke-linecap="round" stroke-linejoin="round" style="display:block;margin:0 auto 14px">{pfade}</svg>')
        s = s.replace(alt, f'<li style="padding-top:8px;font-weight:600;text-align:center">{svg}{text}</li>')
    return s


def reisezeit_html(s):
    """Ersetzt den Abschnitt Reisezeit der Startseite durch 12 ausführliche Monate mit Temperaturen."""
    pfad = CONTENT / "reisezeit.json"
    if not pfad.exists():
        return s
    d = json.loads(pfad.read_text(encoding="utf-8"))
    tabs = "".join(f'<button class="mtab{" dry" if m["saison"] == "Trockenzeit" else ""}" role="tab" id="mt{i}" aria-controls="mp{i}" '
                   f'aria-selected="false" data-i="{i}" type="button">{m["kurz"]}</button>' for i, m in enumerate(d["monate"]))
    maxregen = max(w[2] for m in d["monate"] for w in m["werte"])
    panels = []
    for i, m in enumerate(d["monate"]):
        zeilen = "".join(
            f'<li><span class="rz-ort"><b>{html.escape(o)}</b><small>{html.escape(ok)}</small></span>'
            f'<span class="rz-temp"><b>{t} °C</b><small><span>nachts</span> {n} °C</small></span>'
            f'<span class="rz-regen"><span class="rz-balken" style="width:{max(3, round(r / maxregen * 100))}%"></span><small>{r} mm <span>Regen</span></small></span></li>'
            for o, ok, (t, n, r) in zip(d["orte"], d["orte_klein"], m["werte"]))
        text = "".join(f"<p>{html.escape(t)}</p>" for t in m["text"])
        panels.append(f'<div class="rz-panel" role="tabpanel" id="mp{i}" aria-labelledby="mt{i}" hidden>'
                      f'<div class="rz-links"><span class="rz-saison{" rz-nass" if m["saison"] == "Regenzeit" else ""}">{html.escape(m["saison"])}</span>'
                      f'<h3>{html.escape(m["name"])} in Madagaskar</h3>{text}'
                      f'<p class="rz-gut"><b>Gut für:</b> {html.escape(m["gut"])}</p>'
                      f'<a href="/angebot-anfragen/">Route für {html.escape(m["name"])} anfragen</a></div>'
                      f'<div class="rz-rechts"><span class="rz-titel">Temperaturen tagsüber</span><ul>{zeilen}</ul>'
                      f'<p class="rz-quelle">{html.escape(d["quelle"])}</p></div></div>')
    neu = (REISEZEIT_CSS + '<section id="reisezeit" class="rz"><h2 class="disp">Wann möchten Sie reisen?</h2>'
           f'<div role="tablist" aria-label="Monat wählen" class="rz-tabs">{tabs}</div>{"".join(panels)}</section>')
    s = re.sub(r'<section id="reisezeit".*?</section>', lambda _: neu, s, count=1, flags=re.S)
    skript = ("<script>(function(){var t=document.querySelectorAll('.mtab');function sel(i){t.forEach(function(b,k){"
              "b.setAttribute('aria-selected',k===i?'true':'false');document.getElementById('mp'+k).hidden=k!==i;});}"
              "t.forEach(function(b){b.addEventListener('click',function(){sel(+b.dataset.i);});});sel(new Date().getMonth());})();</script>")
    return re.sub(r'<script>\s*\(function\(\)\{var L=\[.*?</script>', lambda _: skript, s, count=1, flags=re.S)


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
    return s[:anfang] + neu + reisearten() + s[ende:]


RECHT_SEITEN = {"impressum": "Impressum", "datenschutzerklarung": "Datenschutz", "agb": "AGB"}


def rechts_seite(meta, text):
    """Impressum, Datenschutz und AGB im Seitendesign, mit Reitern und Inhaltsverzeichnis."""
    slug = meta["slug"]
    inhalt = md(text)
    kapitel = []

    def anker(m):
        titel = re.sub(r"<[^>]+>", "", m.group(1))
        k = "k" + str(len(kapitel) + 1)
        kapitel.append((k, titel))
        nr = re.match(r"(\d+)\.\s+(.*)", m.group(1))
        kopf = f'<span class="nr">{nr.group(1)}</span>{nr.group(2)}' if nr else m.group(1)
        return f'<h2 id="{k}">{kopf}</h2>'
    inhalt = re.sub(r"<h2>(.*?)</h2>", anker, inhalt)
    inhalt = re.sub(r"<p><strong>(\d+\.\d+)</strong>\s*", r'<p class="klausel"><strong>\1</strong> ', inhalt)
    reiter = "".join(f'<a href="/{k}/"' + (' aria-current="page"' if k == slug else "") + f'>{t}</a>' for k, t in RECHT_SEITEN.items())
    vor = (RECHT_CSS + '<section class="recht-kopf"><div class="w"><span class="ueber">Rechtliches</span>'
           f'<h1>{html.escape(meta.get("title", slug))}</h1><nav class="recht-reiter" aria-label="Rechtliche Seiten">{reiter}</nav></div></section>')
    verz = ""
    if len(kapitel) >= 4:
        verz = ('<nav class="recht-verz" aria-label="Inhalt"><span>Inhalt</span><ol>'
                + "".join(f'<li><a href="#{k}">{html.escape(t)}</a></li>' for k, t in kapitel) + '</ol></nav>')
    return seite(meta.get("title", slug), f'<div class="recht{" mit-verz" if verz else ""}">{verz}<div class="recht-text">{inhalt}</div></div>', vor=vor)


REISEARTEN = json.loads((CONTENT / "reisearten.json").read_text(encoding="utf-8")) if (CONTENT / "reisearten.json").exists() else {}


def reiseart_seite(slug):
    a = REISEARTEN[slug]
    bildreise = {k: r for k, _, _, r in REISEARTEN_WER + REISEARTEN_WAS}[slug]
    bild = web_bild(REISE_BILD.get(bildreise), 1800)
    vor = (ARTEN_CSS + REISEART_CSS + f'<section class="artikel-hero ra-hero"><img src="{bild}" alt="">'
           '<div class="w"><a class="ra-zurueck" href="/reisearten/">Wie möchten Sie reisen?</a>'
           f'<h1>{html.escape(a["titel"])}</h1><p class="anf-lead">{html.escape(a["unter"])}</p></div></section>')
    intro = "".join(f"<p>{html.escape(t)}</p>" for t in a["intro"])
    punkte = "".join(f'<div><h3>{html.escape(t)}</h3><p>{html.escape(x)}</p></div>' for t, x in a["punkte"])
    karten = "".join(bildkarte(r) for r in a["reisen"])
    andere = "".join(f'<a href="/reisearten/{k}/">{html.escape(v["titel"])}</a>' for k, v in REISEARTEN.items() if k != slug)
    inhalt = (START_CSS + '<div class="ra">'
              f'<div class="ra-intro"><div class="ra-text">{intro}</div>'
              '<aside class="ra-box"><h2>Ihre Reise planen</h2><p>Erzählen Sie uns, was Sie sich vorstellen. Wir melden uns persönlich mit einem Vorschlag.</p>'
              f'<a class="btn" href="/angebot-anfragen/?{a["anfrage"]}">Reise anfragen</a>'
              '<p class="ra-tel">Oder rufen Sie uns an: <a href="tel:+49540159554">+49 5401 59554</a></p></aside></div>'
              f'<div class="ra-punkte">{punkte}</div>'
              + (f'<section class="ra-wissen"><h2 class="ra-h2">Gut zu wissen</h2><div class="ra-wissen-raster">'
                 + "".join(f'<div><h3>{html.escape(t)}</h3><p>{html.escape(x)}</p></div>' for t, x in a.get("wissen", []))
                 + '</div></section>' if a.get("wissen") else "")
              + f'<h2 class="ra-h2">Reisen, die dazu passen</h2><div class="reisen-raster">{karten}</div>'
              '<p class="ra-hinweis">Jede Reise passen wir an Ihre Wünsche an.</p>'
              f'<h2 class="ra-h2">Andere Arten zu reisen</h2><nav class="ra-andere">{andere}</nav></div>')
    return seite(a["titel"], inhalt, vor=vor)


UEBER_FOTOS = [
    ("/bilder/1-madaschleife-1.jpg", "Unterwegs zwischen den Baobabs auf der Madaschleife."),
    ("/bilder/8west-1.jpg", "Auf der Piste von Morondava nach Bekopaka, mit zwei Fährüberfahrten."),
    ("/bilder/karenjy-1.jpg", "Das Auto „Made in Madagaskar“."),
    ("/bilder/4-madaschleife-2.jpg", "Nicht überall in Madagaskar ist die Straße asphaltiert."),
]


def ueber_uns_seite():
    vor = (UEBER_CSS + f'<section class="artikel-hero ue-hero"><img src="{web_bild("/bilder/1-madaschleife-1.jpg", 1800)}" alt="Zwei Geländewagen zwischen Baobabs">'
           '<div class="w"><h1>Über uns</h1><p class="anf-lead">Seit 2013 planen wir Reisen nach Madagaskar, mit einem Team in Deutschland und in Madagaskar.</p></div></section>')
    fotos = "".join(f'<figure><img src="{web_bild(b, 900, 675)}" alt="{html.escape(t)}" loading="lazy"><figcaption>{html.escape(t)}</figcaption></figure>'
                    for b, t in UEBER_FOTOS)
    inhalt = (START_CSS + '<div class="ue">'
              '<section class="ue-start"><figure class="ue-lova"><img src="' + web_bild("/bilder/lova.jpeg", 900) + '" alt="Lova Sandkämper" loading="lazy">'
              '<figcaption>Lova Sandkämper, Gründerin von Lemurenland</figcaption></figure>'
              '<div class="ue-text"><h2>Wie alles begann</h2>'
              '<p>Lova Sandkämper hat Lemurenland 2013 gegründet. Sie wollte ein umfassendes Bild von Madagaskar vermitteln, und daraus ist eine Reisevermittlung geworden, die sich ganz auf diese eine Insel konzentriert.</p>'
              '<p>Unser Sitz ist in Hagen am Teutoburger Wald. Geplant wird Ihre Reise von einem Team in Deutschland und in Madagaskar, und dieses Team ist auch unterwegs für Sie da.</p>'
              '<p>Wir arbeiten mit Partnern in Madagaskar zusammen und kennen die Strecken selbst. Darum können wir Ihnen ehrlich sagen, wie lang ein Fahrtag wirklich ist und welche Unterkunft zu Ihnen passt.</p></div></section>'
              f'<section class="ue-fotos"><h2>Unterwegs in Madagaskar</h2><div class="ue-raster">{fotos}</div></section>'
              '<section class="ue-werte"><h2>Was uns wichtig ist</h2><div class="ue-karten">'
              '<div><span class="ue-wort">Persönlich</span><p>Jede Reise planen wir einzeln, nach Ihren Wünschen. Es gibt keine festen Abfahrten und keine Reisegruppe, in die Sie passen müssen.</p></div>'
              '<div><span class="ue-wort">Vor Ort</span><p>Ein Team in Madagaskar begleitet Sie, mit Fahrern und Guides, die das Land kennen.</p></div>'
              '<div><span class="ue-wort">Ehrlich</span><p>Wir sagen Ihnen auch, was nicht geht: wenn eine Piste in der Regenzeit nicht befahrbar ist oder ein Zug nicht zuverlässig fährt.</p></div>'
              '</div></section>'
              '<section class="ue-schritte"><h2>So planen wir Ihre Reise</h2><ol>'
              '<li><b>Sie schicken uns Ihre Wünsche.</b> Je mehr wir wissen, desto genauer wird der Vorschlag.</li>'
              '<li><b>Wir melden uns persönlich</b> auf dem Weg, den Sie gewählt haben, und klären offene Fragen.</li>'
              '<li><b>Sie erhalten Ihren Reisevorschlag</b> mit Route und Unterkünften. Wir ändern ihn, bis er passt.</li>'
              '</ol></section></div>')
    cta = (f'<section class="ue-cta"><img src="{web_bild("/bilder/8west-1.jpg", 1800)}" alt="" loading="lazy"><div class="w">'
           '<h2>Erzählen Sie uns von Ihrer Reise</h2><p>Unverbindlich und kostenlos.</p>'
           '<div class="ue-cta-knopf"><a class="btn" href="/angebot-anfragen/">Reise anfragen</a>'
           '<a class="ue-tel" href="tel:+49540159554">+49 5401 59554</a></div></div></section>')
    return seite("Über uns", inhalt, vor=vor).replace("<footer", cta + "<footer", 1)


def reisearten_uebersicht():
    vor = ('<section class="recht-kopf ra-kopf"><div class="w"><h1>Wie möchten Sie reisen?</h1></div></section>' + RECHT_CSS)
    return seite("Wie möchten Sie reisen?", reisearten(), vor=vor)


def reisearten():
    bild = lambda slug, b, h: web_bild(REISE_BILD.get(slug), b, h) or ""
    wer = "".join(f'<a href="/reisearten/{k}/"><div class="bild"><img src="{bild(slug, 640, 960)}" alt="" loading="lazy"></div>'
                  f'<b>{html.escape(t)}</b><p>{html.escape(x)}</p></a>' for k, t, x, slug in REISEARTEN_WER)
    was = "".join(f'<a href="/reisearten/{k}/"><img src="{bild(slug, 400, 400)}" alt="" loading="lazy">'
                  f'<span><b>{html.escape(t)}</b><span>{html.escape(x)}</span></span></a>' for k, t, x, slug in REISEARTEN_WAS)
    return (ARTEN_CSS + '<section class="arten" id="reisearten"><div class="in"><h2>Wie möchten Sie reisen?</h2>'
            '<p class="lead">Sagen Sie uns, mit wem Sie unterwegs sind und was Sie erleben möchten. Die Route stellen wir dann für Sie zusammen.</p>'
            f'<h3>Wer reist mit?</h3><div class="wer">{wer}</div>'
            f'<h3>Was möchten Sie erleben?</h3><div class="was">{was}</div>'
            '<div class="fuss"><a class="btn" href="/angebot-anfragen/">Reise anfragen</a><span>Unverbindlich und kostenlos</span></div></div></section>')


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
    ("nosy-be", "Nosy Be & Inseln", "Strand, Riffe, Lokobe"),
    ("nordwesten", "Nordwesten", "Mahajanga, Ankarafantsika"),
    ("masoala", "Masoala", "Regenwald am Meer, Nosy Mangabe"),
    ("osten", "Osten & Sainte-Marie", "Andasibe, Indris, Buckelwale"),
    ("hochland", "Hochland & Antananarivo", "Antsirabe, Ambohimanga, Itasy"),
    ("sueden", "Süden & RN7", "Ranomafana, Andringitra, Isalo"),
    ("suedwesten", "Südwestküste", "Ifaty, Anakao, Tuléar"),
    ("tiefer-sueden", "Tiefer Süden & Fort Dauphin", "Berenty, Dornenwald, Kap Sainte-Marie"),
    ("westen", "Westen", "Baobabs, Tsingy, Kirindy"),
    ("makay", "Makay", "Canyons, Trekking, Expedition"),
    ("offen", "Noch offen", "Beraten Sie mich"),
]
REISE_REGION = {"nord-madagaskar": "norden", "sued-madagaskar": "sueden", "ost-und-sued-madagaskar": "sueden",
                "osten-und-sainte-marie": "osten", "west-madagaskar": "westen", "nosy-be": "nosy-be",
                "makay-sued-nach-nord": "makay"}
INTERESSEN = [("lemuren", "Lemuren & Tierwelt"), ("wandern", "Wandern & Trekking"), ("strand", "Strand & Baden"),
              ("wale", "Wale beobachten"), ("fluss", "Fluss & Piste"), ("tsingy", "Tsingy & Felsen"),
              ("kultur", "Begegnungen & Kultur"), ("zug", "Zugfahrt"), ("foto", "Fotografie"), ("ruhe", "Ruhe & Erholung")]
MITREISENDE = [("zu-zweit", "Zu zweit"), ("kinder", "Mit Kindern"), ("freunde", "Mit Freunden"), ("allein", "Allein")]
# Startseite: Reisearten (Wer / Was) unter den Reisen
REISEARTEN_WER = [
    ("zu-zweit", "Zu zweit", "Hochzeitsreise, Jubiläum oder einfach Zeit füreinander: ruhige Lodges, Inseln und Abende an den Baobabs.", "hochzeitsreise"),
    ("kinder", "Mit Kindern", "Kurze Fahrstrecken, Lemuren aus nächster Nähe und genug Zeit am Strand.", "fort-dauphin-berenty"),
    ("freunde", "Mit Freunden", "Eigener Fahrer und Guide für Ihre Gruppe, Termin und Tempo bestimmen Sie.", "west-madagaskar"),
    ("allein", "Allein unterwegs", "Von unserem Team vor Ort begleitet, mit Fahrer und Guide auf der ganzen Strecke.", "andringitra-trekking"),
]
REISEARTEN_WAS = [
    ("lemuren", "Lemuren und Regenwald", "Indris, Kattas und Chamäleons", "lemuren-naturreise"),
    ("wandern", "Wandern", "Andringitra, Isalo, Hochland", "wandern-im-hochland"),
    ("strand", "Strände und Inseln", "Nosy Be, Iranja, Sainte-Marie", "nosy-iranja"),
    ("wale", "Wale beobachten", "Juli bis September", "sainte-marie-wale"),
    ("fluss", "Fluss und Piste", "Tsiribihina, Makay, der Westen", "tsiribihina"),
    ("tsingy", "Tsingy und Felsen", "Bemaraha, Ankarana, rote Tsingy", "tsingy-und-fluss"),
    ("kultur", "Dörfer und Handwerk", "Zafimaniry, Ambalavao, Märkte", "anja-ambalavao"),
    ("zug", "Mit dem Zug", "Von Fianarantsoa nach Manakara", "zug-nach-manakara"),
]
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
    region.update(REGION_EINZELN)
    regionen = "".join(f'<label class="wahl"><input type="checkbox" name="regionen[]" value="{html.escape(t)}" data-r="{k}">'
                       f'<span><b>{html.escape(t)}</b><small>{html.escape(u)}</small></span></label>' for k, t, u in REGIONEN)
    interessen = "".join(f'<label class="chip"><input type="checkbox" name="interessen[]" value="{html.escape(i)}" data-i="{k}"><span>{html.escape(i)}</span></label>'
                         for k, i in INTERESSEN)
    mitreisende = "".join(f'<label class="chip"><input type="radio" name="mitreisende" value="{html.escape(t)}" data-m="{k}"><span>{html.escape(t)}</span></label>'
                          for k, t in MITREISENDE)
    jahre = ["2027", "2028", "2029"]
    vor = ('<section class="artikel-hero anf-hero"><img src="' + web_bild("/bilder/tsingy-haengebruecke.jpg", 1800) + '" alt="Reisende auf einer Hängebrücke im Tsingy de Bemaraha">'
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
<div class="feld"><span class="lbl">Wer reist mit?</span><div class="chips">{mitreisende}</div></div>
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
(q.get('interesse')||'').split(',').forEach(function(k){{var i=document.querySelector('[data-i="'+k+'"]');if(i)i.checked=true;}});
var m=document.querySelector('[data-m="'+q.get('mit')+'"]');if(m)m.checked=true;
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




EN_BLOG = {}
for _f in sorted((CONTENT / "en").glob("blog*.json")):
    EN_BLOG.update(json.loads(_f.read_text(encoding="utf-8")))


def blog_laden(en=False):
    artikel = []
    for f in sorted((CONTENT / "blog").glob("*.md"), reverse=True):
        meta, text = front_matter(f)
        if en:
            roh = EN_BLOG.get(meta["slug"])
            if not roh:
                continue
            _, kopf, text = roh.split("---", 2)
            meta_en = yaml.safe_load(kopf) or {}
            meta = {**meta, **{k: v for k, v in meta_en.items() if v is not None and k != "date"}}
        meta["_text"] = text
        artikel.append(meta)
    return sorted(artikel, key=lambda a: str(a.get("date")), reverse=True)


def blog_seiten(artikel):
    seiten = {}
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
        seiten[f"/blog/{meta['slug']}/"] = seite(meta["title"],
                 f'<article class="artikel text">{md(text)}' + (f'<ul class="tags">{tags}</ul>' if tags else "") + '</article>'
                 + reisen_html + weitere_html, vor=vor)
    seiten["/blog/"] = seite("Blog",
             '<h1>Blog</h1><p class="intro-blog">Geschichten, Orte und Wissenswertes rund um Madagaskar.</p>'
             f'<ul class="liste">{"".join(artikel_karte(a) for a in artikel)}</ul>')
    return seiten


# ---------- Englische Fassung ----------
UEBERSETZUNG = {}
for _tsv in sorted((CONTENT / "en").glob("uebersetzungen*.tsv")):
    for _zeile in _tsv.read_text(encoding="utf-8").splitlines():
        if "\t" in _zeile:
            _de, _en = _zeile.split("\t", 1)
            UEBERSETZUNG[_de.strip()] = _en.strip()
FEHLT = set()
EN_PFADE = [("/praktische-infos/", "/en/practical-info/"), ("/reisearten/", "/en/ways-to-travel/"), ("/reisen/", "/en/tours/"), ("/blog/", "/en/blog/"), ("/angebot-anfragen/", "/en/enquiry/"),
            ("/uber-uns/", "/en/about/"), ("/anfrage-danke/", "/en/thank-you/")]
JS_EN = [
    ('["Januar", "Februar", "März", "April", "Mai", "Juni", "Juli", "August", "September", "Oktober", "November", "Dezember"]',
     '["January", "February", "March", "April", "May", "June", "July", "August", "September", "October", "November", "December"]'),
    ("' in Madagaskar'", "' in Madagascar'"),
    ("'Trockenzeit: kühl und angenehm trocken.'", "'Dry season: cool and pleasantly dry.'"),
    ("'Regenzeit: wärmer, mit mehr Niederschlag.'", "'Rainy season: warmer, with more rain.'"),
    ("' Dazu ziehen Buckelwale vor Sainte-Marie vorbei.'", "' And humpback whales pass Sainte-Marie.'"),
    ("Ihre Anfrage konnte nicht gesendet werden. Bitte prüfen Sie Ihre Angaben oder schreiben Sie an ",
     "Your enquiry could not be sent. Please check your details or write to "),
]


def en_pfad(pfad):
    teil, zeichen, rest = (pfad.partition("#") if "#" in pfad else pfad.partition("?"))
    if teil == "/":
        neu = "/en/"
    else:
        neu = next((en + teil[len(de):] for de, en in EN_PFADE if teil.startswith(de)), None)
    return None if neu is None else neu + zeichen + rest


def de_pfad(pfad):
    if pfad == "/en/":
        return "/"
    return next((de + pfad[len(en):] for de, en in EN_PFADE if pfad.startswith(en)), None)


def _tr(x):
    if not x or not re.search("[A-Za-zÄÖÜäöüß]", x):
        return x
    if x in UEBERSETZUNG:
        return UEBERSETZUNG[x]
    m = re.fullmatch(r"(.+?) – (Lemurenland|Reiseseite|Reisevorschlag)", x)
    if m:
        return _tr(m.group(1)) + " – Lemurenland"
    m = re.fullmatch(r"(\d+) Tage", x)
    if m:
        return m.group(1) + " days"
    if x == "1 Tag":
        return "1 day"
    m = re.fullmatch(r"Tag (\S+)", x)
    if m:
        return "Day " + m.group(1)
    m = re.fullmatch(r"(.+), (\d+ Tage?)", x)
    if m:
        return _tr(m.group(1)) + ", " + _tr(m.group(2))
    m = re.fullmatch(r"(.+) \((\d+ Tage?)\)", x)
    if m:
        return _tr(m.group(1)) + " (" + _tr(m.group(2)) + ")"
    if x.startswith("Karte mit dem Ablauf: "):
        return "Map of the itinerary: " + _tr(x[len("Karte mit dem Ablauf: "):])
    if " · " in x:
        return " · ".join(_tr(t) for t in x.split(" · "))
    if " – " in x:
        return " – ".join(_tr(t) for t in x.split(" – "))
    if "über Wikimedia Commons" in x:
        return x.replace("über Wikimedia Commons", "via Wikimedia Commons")
    if re.search(r"[äöüÄÖÜß]|\b(und|der|die|das|mit|für|nach|zum|zur|Sie|Ihre?)\b", x):
        FEHLT.add(x)
    return x


def _tr_roh(roh):
    t = html.unescape(roh)
    kern = t.strip()
    if not kern:
        return roh
    neu = _tr(kern)
    if neu == kern:
        return roh
    vorne = t[:len(t) - len(t.lstrip())]
    hinten = t[len(t.rstrip()):]
    return vorne + html.escape(neu, quote=False) + hinten


def uebersetzen(seite_html):
    teile = re.split(r"(<script\b.*?</script>|<style\b.*?</style>)", seite_html, flags=re.S)
    for i, teil in enumerate(teile):
        if teil.startswith("<script"):
            for de, en in JS_EN:
                teil = teil.replace(de, en)
            teile[i] = teil
            continue
        if teil.startswith("<style"):
            continue
        teil = re.sub(r">([^<>]+)<", lambda m: ">" + _tr_roh(m.group(1)) + "<", teil)
        teil = re.sub(r'(\s(?:alt|aria-label|placeholder|title|content|data-text|value)=")([^"]*)(")',
                      lambda m: m.group(1) + html.escape(_tr(html.unescape(m.group(2)).strip()) if m.group(2).strip() else m.group(2)) + m.group(3), teil)
        teil = re.sub(r'(href|action)="(/[^"]*)"', lambda m: f'{m.group(1)}="{en_pfad(m.group(2)) or m.group(2)}"', teil)
        teile[i] = teil
    s = "".join(teile)
    s = s.replace('<html lang="de">', '<html lang="en">', 1)
    s = re.sub(r'(<form[^>]*action="/anfrage.php"[^>]*>)', r'\1<input type="hidden" name="sprache" value="en">', s)
    return s


FLAGGE_DE = ('<svg viewBox="0 0 5 3" preserveAspectRatio="xMidYMid slice" aria-hidden="true">'
             '<rect width="5" height="1" fill="#000"/><rect y="1" width="5" height="1" fill="#DD0000"/><rect y="2" width="5" height="1" fill="#FFCE00"/></svg>')
FLAGGE_GB = ('<svg viewBox="0 0 60 30" preserveAspectRatio="xMidYMid slice" aria-hidden="true"><clipPath id="gbt"><path d="M30,15 h30 v15 z v15 h-30 z h-30 v-15 z v-15 h30 z"/></clipPath>'
             '<path d="M0,0 v30 h60 v-30 z" fill="#012169"/><path d="M0,0 L60,30 M60,0 L0,30" stroke="#fff" stroke-width="6"/>'
             '<path d="M0,0 L60,30 M60,0 L0,30" clip-path="url(#gbt)" stroke="#C8102E" stroke-width="4"/>'
             '<path d="M30,0 v30 M0,15 h60" stroke="#fff" stroke-width="10"/><path d="M30,0 v30 M0,15 h60" stroke="#C8102E" stroke-width="6"/></svg>')


def sprachwahl(de_url, en_url, aktiv):
    return (SPRACH_CSS + '<span class="sprachen" role="group" aria-label="Sprache / Language">'
            f'<a class="flagge" href="{de_url}" hreflang="de" lang="de" aria-label="Deutsch" title="Deutsch"'
            + (' aria-current="true"' if aktiv == "de" else "") + f'>{FLAGGE_DE}</a>'
            f'<a class="flagge" href="{en_url}" hreflang="en" lang="en" aria-label="English" title="English"'
            + (' aria-current="true"' if aktiv == "en" else "") + f'>{FLAGGE_GB}</a></span>')


def englisch_bauen():
    # 1) Seiten, die direkt aus der deutschen Fassung übersetzt werden
    for datei in list(OUT.rglob("index.html")):
        rel = "/" + str(datei.parent.relative_to(OUT)).replace("\\", "/").strip(".") + "/"
        rel = rel.replace("//", "/")
        if rel.startswith(("/en/", "/blog", "/praktische-infos")):
            continue
        ziel = en_pfad(rel)
        if ziel:
            schreibe(ziel, uebersetzen(datei.read_text(encoding="utf-8")))
    # 2) Blog und Über uns aus englischen Texten
    for rel, inhalt in blog_seiten(blog_laden(en=True)).items():
        schreibe(en_pfad(rel), uebersetzen(inhalt))
    import ratgeber
    for rel, inhalt in ratgeber.seiten(CONTENT, seite, md, front_matter, en=True).items():
        schreibe(en_pfad(rel), uebersetzen(inhalt))
    schreibe("/en/thank-you/", uebersetzen(danke_seite()))
    # 3) Sprachwahl in alle Seiten einsetzen
    for datei in OUT.rglob("index.html"):
        rel = ("/" + str(datei.parent.relative_to(OUT)).replace("\\", "/").strip(".") + "/").replace("//", "/")
        if rel.startswith("/en/"):
            de = de_pfad(rel) or "/"
            de = de if (OUT / de.strip("/") / "index.html").exists() else "/"
            wahl = sprachwahl(de, rel, "en")
        else:
            en = en_pfad(rel) or "/en/"
            en = en if (OUT / en.strip("/") / "index.html").exists() else "/en/"
            wahl = sprachwahl(rel, en, "de")
        inhalt = datei.read_text(encoding="utf-8")
        if "</nav>" in inhalt:
            inhalt = inhalt.replace("</nav>", wahl + "</nav>", 1)
        datei.write_text(inhalt, encoding="utf-8")
    if FEHLT:
        print("Ohne Übersetzung:", len(FEHLT))
        for t in sorted(FEHLT)[:400]:
            print("  ", t[:120])



def webp_umstellen():
    """Alle übrigen Verweise auf /bilder/*.jpg|png in den Seiten durch WebP-Fassungen ersetzen."""
    muster = re.compile(r'(src|data-gross|content)="(/bilder/[^"?]+\.(?:jpe?g|png))"', re.I)
    for seite_datei in OUT.rglob("*.html"):
        text = seite_datei.read_text(encoding="utf-8")
        neu = muster.sub(lambda m: f'{m.group(1)}="{web_bild(m.group(2), 1800)}"', text)
        if neu != text:
            seite_datei.write_text(neu, encoding="utf-8")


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
        if meta.get("slug", f.stem) in RECHT_SEITEN:
            schreibe(f"/{meta['slug']}/", rechts_seite(meta, text))
            continue
        schreibe(f"/{meta.get('slug', f.stem)}/", seite(meta.get("title", f.stem),
                 f'<h1>{html.escape(meta.get("title", ""))}</h1><div class="text">{md(text)}</div>'))

    # Blog
    artikel = blog_laden()
    for rel, inhalt in blog_seiten(artikel).items():
        schreibe(rel, inhalt)
    import ratgeber
    for rel, inhalt in ratgeber.seiten(CONTENT, seite, md, front_matter).items():
        schreibe(rel, inhalt)

    schreibe("/reisen/", reisen_uebersicht())
    schreibe("/uber-uns/", ueber_uns_seite())
    for slug in REISEARTEN:
        schreibe(f"/reisearten/{slug}/", reiseart_seite(slug))
    if REISEARTEN:
        schreibe("/reisearten/", reisearten_uebersicht())

    # Reiseanfrage
    anf = anfrage_seite()
    nachweis = bildnachweis(anf)
    if nachweis:
        anf = anf.replace("<footer", nachweis + "<footer", 1)
    schreibe("/angebot-anfragen/", anf)
    schreibe("/anfrage-danke/", danke_seite())
    (OUT / "anfrage.php").write_text(ANFRAGE_PHP, encoding="utf-8")

    englisch_bauen()

    # 404, robots, Server-Einstellungen
    schreibe("/404.html", seite("Seite nicht gefunden",
             '<h1>Seite nicht gefunden</h1><p>Diese Seite gibt es nicht. <a href="/">Zur Startseite</a></p>'))
    webp_umstellen()
    import whatsapp; whatsapp.alle_seiten(OUT)
    import bewegung; bewegung.startseiten(OUT)
    import feinschliff; feinschliff.anwenden(OUT, REISEN_REIHENFOLGE)
    from live import ist_live, live_umstellen
    if ist_live(ROOT):
        print("LIVE:", live_umstellen(OUT, en_pfad, de_pfad), "Seiten in der Sitemap")
    else:
        (OUT / "robots.txt").write_text("User-agent: *\nDisallow: /\n", encoding="utf-8")
        (OUT / ".htaccess").write_text(
            "Options -Indexes\nErrorDocument 404 /404.html\n"
            "Header set X-Robots-Tag \"noindex, nofollow\"\n", encoding="utf-8")

    import seo; seo.anwenden(OUT)
    seiten = len(list(OUT.rglob("index.html")))
    print(f"Fertig: {seiten} Seiten, {len(artikel)} Blogartikel")


if __name__ == "__main__":
    main()
