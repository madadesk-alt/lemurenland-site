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
        '<img src="/assets/logo-dunkel.png" alt="Lemurenland – Ihre Reise durch Madagaskar" width="190" height="90" '
        'class="kopf-logo" style="position:static;inset:auto;display:block;height:90px;width:auto;max-width:none;object-fit:contain"></a>')
# Weißer Kopfbereich für die gestalteten Seiten (Logo in dunklem Braun bleibt lesbar)
KOPF_CSS = ('<style>'
    '.kopf-weiss{background:#FFFFFF;box-shadow:0 0 0 100vmax #FFFFFF;clip-path:inset(0 -100vmax);'
    'padding-top:14px!important;padding-bottom:14px!important}'
    '.kopf-weiss nav a:not([href="/#anfrage"]):not([href="#anfrage"]){color:#2A1812!important}'
    '@media (max-width:640px){.kopf-logo{height:64px!important}}'
    '</style>\n')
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


def statische_seite(name):
    s = (VORLAGEN / name).read_text(encoding="utf-8")
    for alt, neu in BILDER.items():
        s = s.replace(alt, neu)
    s = s.replace("url(fonts/", "url(/assets/fonts/")
    s = re.sub(r'<span class="draft">[^<]*bisherigen[^<]*</span>', "", s)

    s = re.sub(r'<a([^>]*?)href="#"(?=[^>]*>([^<]*)<)', lambda m: (
        f'<a{m.group(1)}href="{LINKS[m.group(2).strip()]}"' if m.group(2).strip() in LINKS else m.group(0)), s)
    s = re.sub(r'<div data-picture-slot="contain"[^>]*>Logo</div>', LOGO, s)
    s = re.sub(r'<a class="logo" href="[^"]*">Lemurenland</a>', LOGO, s)
    s = s.replace("</head>", FAVICON + KOPF_CSS + "</head>", 1)
    s = s.replace('<header style="position:relative;max-width:1280px', '<header class="kopf-weiss" style="position:relative;max-width:1280px', 1)
    s = s.replace('<div class="w top">', '<div class="w top kopf-weiss">', 1)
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
.kopf{background:#fff;color:var(--dk);border-bottom:1px solid #E4E7EB}
.kopf .w{display:flex;flex-wrap:wrap;gap:20px;align-items:center;justify-content:space-between;padding-top:14px;padding-bottom:14px}
.logo{font-family:'League Gothic',sans-serif;font-size:34px;letter-spacing:.04em;text-transform:uppercase;color:#fff;text-decoration:none}
.kopf nav{display:flex;flex-wrap:wrap;gap:26px;align-items:center;font-size:14px;text-transform:uppercase;letter-spacing:.08em}
.kopf nav a{color:#2A1812;text-decoration:none}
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
    for v in sorted(VORLAGEN.glob("reise-*.html")):
        schreibe(f"/reisen/{v.stem[len('reise-'):]}/", statische_seite(v.name))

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
