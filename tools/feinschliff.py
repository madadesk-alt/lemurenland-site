"""Feinschliff nach dem Bauen: Blog (Bildtexte, Kopfbild, Autorin, Reise-Hinweise, Fotos),
einheitlicher Fußbereich, hilfreiche 404-Seite, leichtere Animationen auf dem Handy."""
import html
import re

try:
    from PIL import Image
except ImportError:  # ohne Pillow: Bildgrößen nicht prüfen
    Image = None

TEL, TEL_LINK = "+49 5401 59554", "tel:+49540159554"
WA, WA_LINK = "+49 176 73126121", "https://wa.me/4917673126121"
MAIL = "info@lemurenland.de"

CSS = """<style>
main.w>h1:first-child{margin-top:56px}
.autor{display:flex;align-items:center;gap:12px;margin:14px 0 0;font-size:16px;color:#F3F4F7}
.artikel-hero .autor{text-transform:none;letter-spacing:0;font-size:16px}
.artikel-hero .autor img{position:static;inset:auto;width:44px;height:44px;border-radius:50%;object-fit:cover;border:2px solid #fff;flex:none}
.artikel figure.bild{margin:34px 0}
.artikel figure.bild img{width:100%;height:auto;border-radius:3px;display:block}
.artikel figure.bild figcaption{font-size:14px;color:#52606D;margin-top:8px}
.artikel figure.eigen img{width:auto!important;max-width:100%!important;height:auto;margin:0 auto}
.artikel figure.bild{max-width:100%}
@media(max-width:600px){h2.disp{font-size:clamp(30px,8.5vw,52px)!important;hyphens:auto;overflow-wrap:break-word}}
@media(max-width:600px){.hb h1{font-size:clamp(40px,12vw,76px)!important;hyphens:auto;overflow-wrap:break-word}}
.reise-tipp{display:grid;grid-template-columns:minmax(0,180px) minmax(0,1fr);gap:22px;align-items:center;margin:36px 0;padding:18px;background:#F3F4F7;border-left:4px solid #E47B02;border-radius:3px}
.reise-tipp img{width:100%;aspect-ratio:3/2;object-fit:cover;border-radius:3px;display:block}
.reise-tipp small{display:block;color:#52606D;font-size:14px}
.reise-tipp b{display:block;font-size:20px;line-height:1.25;margin:2px 0 6px;color:#1F2933}
.reise-tipp a.los{color:#1F2933;font-weight:700;text-decoration:none;border-bottom:2px solid #E47B02}
.gut-zu-wissen{margin:40px 0 10px;padding:24px 26px;background:#1F2933;color:#F3F4F7;border-radius:3px}
.gut-zu-wissen h2{margin:0 0 14px;font-size:22px;color:#fff}
.gut-zu-wissen ul{list-style:none;margin:0 0 16px;padding:0;display:grid;grid-template-columns:repeat(auto-fit,minmax(150px,1fr));gap:14px}
.gut-zu-wissen li{border-left:3px solid #E47B02;padding-left:12px;display:flex;flex-direction:column}
.gut-zu-wissen li span{font-size:14px;color:#D5DAE0}.gut-zu-wissen li b{font-size:17px}
.gut-zu-wissen a{color:#E47B02;font-weight:700}
@media(max-width:600px){.reise-tipp{grid-template-columns:1fr}}
.fuss2{background:#F9F9FB;border-top:4px solid #E47B02;color:#3E4C59;font-size:16px;margin-top:0}
.fuss2 .w{max-width:1120px;margin:0 auto;padding-left:32px;padding-right:32px;box-sizing:border-box;display:grid;grid-template-columns:minmax(0,1.3fr) repeat(3,minmax(0,1fr));gap:36px;padding-top:52px;padding-bottom:36px}
.fuss2 h2{font-size:15px;text-transform:uppercase;letter-spacing:.08em;color:#1F2933;margin:0 0 14px}
.fuss2 .marke{font-family:'League Gothic','Arial Narrow',sans-serif;font-size:34px;letter-spacing:.03em;color:#1F2933;text-decoration:none;line-height:1}
.fuss2 p{margin:10px 0 0;line-height:1.55}
.fuss2 ul{list-style:none;margin:0;padding:0;display:flex;flex-direction:column;gap:9px}
.fuss2 a{color:#3E4C59;text-decoration:none}.fuss2 a:hover{color:#E47B02}
.fuss2 .kontakt a{display:inline-flex;align-items:center;gap:8px;white-space:nowrap}
.fuss2 .sozial{display:flex;gap:6px;margin-top:16px}
.fuss2 .unten{border-top:1px solid #E4E7EB}
.fuss2 .unten .w{display:flex;flex-wrap:wrap;justify-content:space-between;gap:16px;padding-top:18px;padding-bottom:22px;font-size:14px;grid-template-columns:none}
.fuss2 .unten nav{display:flex;flex-wrap:wrap;gap:20px}
@media(max-width:900px){.fuss2 .w{grid-template-columns:minmax(0,1fr) minmax(0,1fr)}}
@media(max-width:560px){.fuss2 .w{grid-template-columns:minmax(0,1fr);padding-left:20px;padding-right:20px}}
.nf-reisen{display:grid;grid-template-columns:repeat(auto-fit,minmax(220px,1fr));gap:22px;margin:30px 0 50px}
.nf-reisen a{color:#1F2933;text-decoration:none}.nf-reisen img{width:100%;aspect-ratio:3/2;object-fit:cover;border-radius:3px;display:block}
.nf-reisen b{display:block;margin-top:10px;font-size:18px}.nf-reisen small{color:#52606D}
.nf-knoepfe{display:flex;flex-wrap:wrap;gap:14px;margin:24px 0 10px}
.nf-knoepfe a{padding:14px 24px;border-radius:3px;text-decoration:none;font-weight:700;text-transform:uppercase;letter-spacing:.08em;font-size:14px;border:2px solid #1F2933;color:#1F2933}
.nf-knoepfe a.voll{background:#E47B02;border-color:#E47B02}
</style>
"""

ICON = {
    "tel": '<svg width="16" height="16" viewBox="0 0 24 24" aria-hidden="true"><path fill="#E47B02" d="M6.6 10.8a15.1 15.1 0 0 0 6.6 6.6l2.2-2.2c.3-.3.7-.4 1-.2 1.1.4 2.3.6 3.6.6.6 0 1 .4 1 1V20c0 .6-.4 1-1 1A17 17 0 0 1 3 4c0-.6.4-1 1-1h3.5c.6 0 1 .4 1 1 0 1.3.2 2.5.6 3.6.1.3 0 .7-.2 1z"/></svg>',
    "wa": '<svg width="18" height="18" viewBox="0 0 32 32" aria-hidden="true"><circle cx="16" cy="16" r="16" fill="#25D366"/><path fill="none" stroke="#fff" stroke-width="1.8" stroke-linejoin="round" d="M10.6 22.4l.9-3.1a7 7 0 1 1 2.6 2.4z"/><path fill="#fff" d="M13.4 12.6c.3-.3.7-.3.9 0l.8 1.4c.1.3 0 .6-.2.8l-.4.4c.4 1 1.2 1.8 2.2 2.2l.4-.4c.2-.2.5-.3.8-.2l1.4.8c.3.2.3.6 0 .9-.6.7-1.5.9-2.3.5-1.8-.8-3.1-2.1-3.9-3.9-.4-.8-.2-1.7.3-2.5z"/></svg>',
    "mail": '<svg width="16" height="16" viewBox="0 0 24 24" aria-hidden="true"><path fill="#E47B02" d="M3 5h18a1 1 0 0 1 1 1v12a1 1 0 0 1-1 1H3a1 1 0 0 1-1-1V6a1 1 0 0 1 1-1zm9 7.2L4.2 7v10h15.6V7z"/></svg>',
    "fb": '<svg width="34" height="34" viewBox="0 0 32 32" aria-hidden="true"><circle cx="16" cy="16" r="16" fill="#1877F2"/><path fill="#fff" d="M17.6 25v-7.4h2.5l.4-2.9h-2.9v-1.8c0-.8.2-1.4 1.4-1.4h1.6V8.9c-.3 0-1.2-.1-2.3-.1-2.3 0-3.8 1.4-3.8 3.9v2h-2.5v2.9h2.5V25z"/></svg>',
    "ig": '<svg width="34" height="34" viewBox="0 0 32 32" aria-hidden="true"><circle cx="16" cy="16" r="16" fill="#E4405F"/><rect x="9" y="9" width="14" height="14" rx="4" fill="none" stroke="#fff" stroke-width="1.8"/><circle cx="16" cy="16" r="3.3" fill="none" stroke="#fff" stroke-width="1.8"/><circle cx="20.2" cy="11.8" r="1" fill="#fff"/></svg>',
}

T = {
    "de": dict(tours="/reisen/", blog="/blog/", anfrage="/angebot-anfragen/", ueber="/uber-uns/", arten="/reisearten/",
               slogan="Reisevermittlung für Madagaskar, seit 2013. Individuell geplante Reisen mit unserem Team vor Ort.",
               kontakt="Kontakt", reisen="Beliebte Reisen", entdecken="Entdecken",
               links=[("Alle Reisen", "/reisen/"), ("Wie möchten Sie reisen?", "/reisearten/"), ("Beste Reisezeit", "/reisezeit/"), ("Reiseführer", "/reisefuehrer/"),
                      ("Über uns", "/uber-uns/"), ("Blog", "/blog/"), ("FAQ", "/praktische-infos/faq/"), ("Reise anfragen", "/angebot-anfragen/")],
               recht=[("Impressum", "/impressum/"), ("Datenschutz", "/datenschutzerklarung/"), ("AGB", "/agb/")],
               land="Deutschland", tipp="Selbst erleben", ansehen="Reise ansehen", gzw="Gut zu wissen: mit Lemurenland nach",
               gzw_link="Zur Reise", autor="Lova Sandkämper, Gründerin von Lemurenland"),
    "en": dict(tours="/en/tours/", blog="/en/blog/", anfrage="/en/enquiry/", ueber="/en/about/", arten="/en/ways-to-travel/",
               slogan="Travel agency for Madagascar since 2013. Individually planned trips with our team on the ground.",
               kontakt="Contact", reisen="Popular tours", entdecken="Explore",
               links=[("All tours", "/en/tours/"), ("How would you like to travel?", "/en/ways-to-travel/"), ("When to go", "/en/when-to-go/"), ("Travel guide", "/en/travel-guide/"),
                      ("About us", "/en/about/"), ("Blog", "/en/blog/"), ("FAQ", "/en/practical-info/faq/"), ("Plan your trip", "/en/enquiry/")],
               recht=[("Legal notice (German)", "/impressum/"), ("Privacy (German)", "/datenschutzerklarung/"), ("Terms (German)", "/agb/")],
               land="Germany", tipp="See it for yourself", ansehen="View tour", gzw="Good to know: travelling with Lemurenland to",
               gzw_link="View the tour", autor="Lova Sandkämper, founder of Lemurenland"),
}


def _lesen(pfad):
    return pfad.read_text(encoding="utf-8") if pfad.exists() else ""


def _seite(out, url):
    return _lesen(out / url.strip("/") / "index.html")


def _reise(out, url):
    """Titel, Kopfbild, Fakten und Galeriebilder einer gebauten Reiseseite."""
    s = _seite(out, url)
    if not s:
        return None
    h1 = re.search(r"<h1[^>]*>(.*?)</h1>", s, re.S)
    kopf = re.search(r'<header class="hero">\s*<img src="([^"]+)" alt="([^"]*)"', s)
    fakten = re.findall(r"<li><span>([^<]+)</span><b>([^<]+)</b></li>", s.split('class="facts"', 1)[1]) if 'class="facts"' in s else []
    galerie = re.findall(r'data-gross="([^"]+)" data-text="([^"]*)"', s)
    return dict(url=url, titel=re.sub(r"<[^>]+>", "", h1.group(1)).strip() if h1 else "",
                bild=kopf.group(1) if kopf else "", alt=kopf.group(2) if kopf else "", fakten=fakten[:4], galerie=galerie)


def _breite(out, src):
    if not Image or not src.startswith("/"):
        return 9999
    try:
        with Image.open(out / src.lstrip("/")) as im:
            return im.size[0]
    except Exception:
        return 9999


def _fuss(out, sprache, reihenfolge):
    t = T[sprache]
    reisen = []
    for slug in (list(reihenfolge) + [x for x in ("nord-madagaskar", "grosse-rundreise") if x not in reihenfolge])[:8]:
        r = _reise(out, t["tours"] + slug + "/")
        if r and r["titel"]:
            reisen.append(f'<li><a href="{r["url"]}">{html.escape(r["titel"])}</a></li>')
    links = "".join('<li><a href="%s">%s</a></li>' % (u, n) for n, u in t["links"])
    recht = "".join('<a href="%s">%s</a>' % (u, n) for n, u in t["recht"])
    return (f'<footer class="fuss2"><div class="w">'
            f'<div><a class="marke" href="{"/" if sprache == "de" else "/en/"}">Lemurenland</a><p>{t["slogan"]}</p>'
            f'<p>Lova Sandkämper<br>Im Siek 4<br>49170 Hagen am Teutoburger Wald<br>{t["land"]}</p></div>'
            f'<div class="kontakt"><h2>{t["kontakt"]}</h2><ul>'
            f'<li><a href="{TEL_LINK}">{ICON["tel"]}{TEL}</a></li>'
            f'<li><a href="{WA_LINK}" target="_blank" rel="noopener">{ICON["wa"]}{WA}</a></li>'
            f'<li><a href="mailto:{MAIL}">{ICON["mail"]}{MAIL}</a></li></ul>'
            f'<div class="sozial"><a href="https://www.facebook.com/lemurenland.Madagaskar" target="_blank" rel="noopener" aria-label="Facebook">{ICON["fb"]}</a>'
            f'<a href="https://www.instagram.com/lemurenlandreise/" target="_blank" rel="noopener" aria-label="Instagram">{ICON["ig"]}</a></div></div>'
            f'<div><h2>{t["reisen"]}</h2><ul>{"".join(reisen)}</ul></div>'
            f'<div><h2>{t["entdecken"]}</h2><ul>{links}</ul></div>'
            f'</div><div class="unten"><div class="w"><span>© 2013–2026 Lemurenland</span>'
            f'<nav>{recht}</nav></div></div></footer>')


def _bildtexte(s):
    # Blogkarten: Bildtext = Titel des Artikels
    s = re.sub(r'(<li><a href="[^"]+"><img src="[^"]+") alt=""( loading="lazy"><small>[^<]*</small><h2>)([^<]+)(</h2>)',
               lambda m: f'{m.group(1)} alt="{m.group(3)}"{m.group(2)}{m.group(3)}{m.group(4)}', s)
    # Reisekarten: Bildtext = Titel der Reise
    s = re.sub(r'(<a class="reise-karte" href="[^"]+"><img src="[^"]+") alt=""( loading="lazy"><span><small>[^<]*</small><b>)([^<]+)(</b>)',
               lambda m: f'{m.group(1)} alt="{m.group(3)}"{m.group(2)}{m.group(3)}{m.group(4)}', s)
    return s


# Orte und Themen, an denen sich erkennen lässt, ob ein Galeriefoto zu einem Artikel passt
_STICHWORTE = (
    "antananarivo tana ambohimanga ampefy itasy antsirabe tritriva ambositra zafimaniry fianarantsoa "
    "ranomafana ambalavao anja andringitra tsaranoro isalo ilakaka toliara tuléar tulear ifaty anakao "
    "andasibe mantadia palmarium pangalanes toamasina tamatave manakara mananjary sainte-marie nattes "
    "morondava baobab baobabs kirindy tsiribihina manambolo bekopaka bemaraha tsingy belo makay "
    "mahajanga majunga ankarafantsika cirque diego antsiranana ankarana ambre smaragdmeer "
    "nosy lokobe komba tanikely iranja masoala maroantsetra mangabe berenty taolagnaro dauphin "
    "indri indris sifaka katta kattas lemur lemuren lemurs chamäleon chamäleons chameleon "
    "wal wale wale whale whales buckelwale zebu zebus vanille vanilla litschi litschis lychee lychees "
    "reisfeld reisfelder antaimoro"
).split()


def _stichworte(text):
    t = re.sub(r"<[^>]+>", " ", html.unescape(text)).lower()
    return {w for w in _STICHWORTE if re.search(r"(?<![\wäöü])" + re.escape(w) + r"(?![\wäöü])", t)}


def _passende_fotos(galerie, hauptbild, text):
    """Höchstens zwei Galeriefotos, deren Bildtext einen Ort oder ein Thema des Artikels nennt."""
    im_text = _stichworte(text)
    gewaehlt = []
    for src, txt in galerie:
        if src == hauptbild or not txt or src in text:
            continue
        if _stichworte(txt) & im_text:
            gewaehlt.append((src, txt))
        if len(gewaehlt) == 2:
            break
    return gewaehlt


def _artikel(out, s, sprache, lova):
    t = T[sprache]
    titel = re.search(r'<section class="artikel-hero[^"]*">.*?<h1>([^<]+)</h1>', s, re.S)
    if not titel:
        return s
    titel = titel.group(1)
    # leeren Bildtext im Kopfbild füllen
    s = re.sub(r'(<section class="artikel-hero"><img src="[^"]+") alt=""', lambda m: f'{m.group(1)} alt="{titel}"', s, count=1)
    # Autorin unter dem Titel
    if lova:
        s = s.replace(f"<h1>{titel}</h1></div></section>",
                      f'<h1>{titel}</h1><p class="autor"><img src="{lova}" alt="" width="44" height="44">{t["autor"]}</p></div></section>', 1)
    passend = re.search(r'<a class="reise-karte" href="([^"]+)"', s)
    reise = _reise(out, passend.group(1)) if passend else None
    m = re.search(r'(<article class="artikel text">)(.*?)(<ul class="tags">|</article>)', s, re.S)
    if not m:
        return s
    # aus WordPress übernommene Zeilenumbrüche wieder zu Absätzen machen
    text = re.sub(r"<p>(.*?)</p>", lambda p: "<p>" + re.sub(r"\s*\n\s*", "</p><p>", p.group(1).strip()) + "</p>", m.group(2), flags=re.S)
    absaetze = [a.end() for a in re.finditer(r"</p>", text)]
    einfuegen = {}  # Position im Text -> HTML

    # Kopfbild: zu kleine Fotos wirken vergrößert unscharf -> Reisefoto oben, eigenes Foto in den Text
    kopf = re.search(r'<section class="artikel-hero"><img src="([^"]+)" alt="([^"]*)"', s)
    if kopf and reise and reise["bild"] and _breite(out, kopf.group(1)) < 1300 and absaetze:
        eigen, eigen_alt = kopf.group(1), kopf.group(2)
        s = s.replace(f'<section class="artikel-hero"><img src="{eigen}" alt="{eigen_alt}"',
                      f'<section class="artikel-hero"><img src="{reise["bild"]}" alt="{html.escape(reise["alt"])}"', 1)
        einfuegen.setdefault(absaetze[0], []).append(f'<figure class="bild eigen"><img src="{eigen}" alt="{eigen_alt}" loading="lazy"></figure>')

    if reise and absaetze:
        # Hinweis auf die passende Reise nach etwa 40 % des Textes
        mitte = absaetze[min(len(absaetze) - 1, max(1, len(absaetze) * 2 // 5))]
        dauer = next((w for k, w in reise["fakten"] if k in ("Dauer", "Duration")), "")
        einfuegen.setdefault(mitte, []).append(
            f'<aside class="reise-tipp"><img src="{reise["bild"]}" alt="" loading="lazy"><div><small>{t["tipp"]}{" · " + dauer if dauer else ""}</small>'
            f'<b>{html.escape(reise["titel"])}</b><a class="los" href="{reise["url"]}">{t["ansehen"]}</a></div></aside>')
        # zwei Fotos aus der Galerie der Reise
        fotos = _passende_fotos(reise["galerie"], reise["bild"], text)
        stellen = [absaetze[min(len(absaetze) - 1, 1)], absaetze[min(len(absaetze) - 1, max(2, len(absaetze) * 3 // 4))]]
        for (src, txt), pos in zip(fotos, stellen):
            if pos == mitte:
                continue
            cap = f"<figcaption>{txt}</figcaption>" if txt else ""
            einfuegen.setdefault(pos, []).append(f'<figure class="bild"><img src="{src}" alt="{txt}" loading="lazy">{cap}</figure>')
    neu = text
    for pos in sorted(einfuegen, reverse=True):
        neu = neu[:pos] + "".join(einfuegen[pos]) + neu[pos:]
    if reise and reise["fakten"]:
        neu += (f'<section class="gut-zu-wissen"><h2>{t["gzw"]} „{html.escape(reise["titel"])}“</h2><ul>'
                + "".join(f"<li><span>{k}</span><b>{w}</b></li>" for k, w in reise["fakten"])
                + f'</ul><a href="{reise["url"]}">{t["gzw_link"]} →</a></section>')
    m = re.search(r'(<article class="artikel text">)(.*?)(<ul class="tags">|</article>)', s, re.S)
    return s[:m.start(2)] + neu + s[m.end(2):]


def _nicht_gefunden(out, reihenfolge):
    datei = out / "404.html"
    s = _lesen(datei)
    if not s:
        return
    karten = []
    for slug in reihenfolge[:3]:
        r = _reise(out, "/reisen/" + slug + "/")
        if r and r["bild"]:
            dauer = next((w for k, w in r["fakten"] if k == "Dauer"), "")
            karten.append(f'<a href="{r["url"]}"><img src="{r["bild"]}" alt="{html.escape(r["alt"])}" loading="lazy"><b>{html.escape(r["titel"])}</b><small>{dauer}</small></a>')
    inhalt = ('<h1>Seite nicht gefunden</h1>'
              '<p>Diese Seite gibt es nicht mehr. Vielleicht stammt der Link noch von unserer alten Website. '
              'Hier finden Sie unsere Reisen und alles, um Ihre Madagaskar-Reise zu planen.</p>'
              '<p lang="en" style="font-size:15px;color:#52606D">Page not found. <a href="/en/">Go to the English version</a></p>'
              '<div class="nf-knoepfe"><a class="voll" href="/angebot-anfragen/">Reise anfragen</a><a href="/reisen/">Alle Reisen</a><a href="/blog/">Blog</a></div>'
              f'<h2>Beliebte Reisen</h2><div class="nf-reisen">{"".join(karten)}</div>')
    s = re.sub(r"(<main[^>]*>).*?(</main>)", lambda m: m.group(1) + inhalt + m.group(2), s, count=1, flags=re.S)
    datei.write_text(s, encoding="utf-8")


def anwenden(out, reihenfolge):
    import base64, pathlib
    ziel = out / "assets" / "lemurenland-logo.webp"
    ziel.parent.mkdir(parents=True, exist_ok=True)
    quelle = pathlib.Path(__file__).parent / "logo_webp.b64"
    if quelle.exists():
        ziel.write_bytes(base64.b64decode(quelle.read_text().strip()))
    lova = next((f"/bilder-web/{p.name}" for p in sorted((out / "bilder-web").glob("lova*.webp"))), "")
    _nicht_gefunden(out, reihenfolge)
    fuss = {"de": _fuss(out, "de", reihenfolge), "en": _fuss(out, "en", reihenfolge)}
    for datei in out.rglob("*.html"):
        rel = datei.relative_to(out).as_posix()
        if rel.startswith("vorschau/"):
            continue
        sprache = "en" if rel.startswith("en/") else "de"
        s = alt = _lesen(datei)
        s = _bildtexte(s)
        if re.match(r"(en/)?blog/[^/]+/index\.html$", rel):
            s = _artikel(out, s, sprache, lova)
        s = re.sub(r"<footer\b.*?</footer>", lambda m: fuss[sprache], s, count=1, flags=re.S)
        if s != alt:
            s = s.replace("</head>", CSS + "</head>", 1)
            datei.write_text(s, encoding="utf-8")
    import polaroid
    polaroid.anwenden(out)
    import reisefuehrer
    reisefuehrer.verlinken(out)
