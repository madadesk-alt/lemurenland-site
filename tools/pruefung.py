"""Letzter Durchgang nach allen anderen Schritten (Ergebnisse der SEO/GEO-Prüfung vom 30.12.2026).

- Sitemap: umgeleitete Adressen raus, echtes lastmod je Seite (Inhalts-Fingerabdruck, gespeichert in /stand.json)
- og:image: Seiten ohne eigenes Bild bekommen das erste Foto der Seite statt des Favicons
- BlogPosting: Autorin, dateModified, vollständiger Herausgeber
- Foto der Autorin: richtiger Alt-Text
- Preload für das Titelbild (LCP)
- FAQ: erste Frage aufgeklappt
- ItemList auf den Übersichtsseiten
- Markdown-Fassungen: Karten als Liste, Zeile "Stand"
- llms-full.txt mit dem vollständigen Text der wichtigsten Seiten
"""
import hashlib
import html
import json
import re
import shutil
import urllib.request
from datetime import date
from pathlib import Path

DOMAIN = "https://lemurenland.de"
HEUTE = date.today().isoformat()
AUTORIN = {"@type": "Person", "name": "Lova Sandkämper", "url": DOMAIN + "/uber-uns/",
           "jobTitle": "Gründerin von Lemurenland", "image": DOMAIN + "/bilder-web/lova-900.webp"}
HERAUSGEBER = {"@type": "TravelAgency", "@id": DOMAIN + "/#lemurenland", "name": "Lemurenland",
               "url": DOMAIN + "/", "logo": DOMAIN + "/assets/favicon-512.png"}


def _rel(datei, out):
    r = "/" + datei.parent.relative_to(out).as_posix() + "/"
    return "/" if r == "/./" else r


# ---------------------------------------------------------------- Umleitungen

def _umgeleitet(out):
    """Pfade, die per 301 auf eine andere Seite zeigen (aus der .htaccess)."""
    ht = out / ".htaccess"
    pfade = {}
    if ht.exists():
        for m in re.finditer(r"^RewriteRule \^([a-z0-9/_-]+?)/\?\$ (\S+) \[R=301", ht.read_text(encoding="utf-8"), re.M):
            pfade["/" + m.group(1) + "/"] = m.group(2)
    return pfade


# ---------------------------------------------------------------- Stand je Seite

def _fingerabdruck(s):
    a = s.find("</header>")
    b = s.find("<footer")
    teil = s[a + 9 if a >= 0 else 0: b if b > 0 else len(s)]
    teil = re.sub(r"<(script|style|noscript|svg)\b.*?</\1>", " ", teil, flags=re.S | re.I)
    teil = re.sub(r'<p class="(foto-nachweis|rf-nachweis)".*?</p>', " ", teil, flags=re.S)
    teil = re.sub(r"<[^>]+>", " ", teil)
    teil = re.sub(r"\s+", " ", teil).strip()
    return hashlib.sha256(teil.encode("utf-8")).hexdigest()[:16]


def _alter_stand():
    try:
        with urllib.request.urlopen(DOMAIN + "/stand.json", timeout=20) as r:
            daten = json.loads(r.read().decode("utf-8"))
        return daten if isinstance(daten, dict) else {}
    except Exception:
        return {}


def _veroeffentlicht(s):
    m = re.search(r'"datePublished": "(\d{4}-\d{2}-\d{2})', s)
    return m.group(1) if m else None


# ---------------------------------------------------------------- Seitenkopf

def _og_bild(s):
    """Erstes Foto der Seite (größte Variante) statt des Favicons."""
    if "favicon-512.png" not in (re.search(r'og:image" content="([^"]*)', s) or [""])[0]:
        return s
    a = s.find("</header>")
    b = s.find("<footer")
    m = re.search(r'<img[^>]+src="(/bilder-web/[^"]+?)(?:-\d+(?:x\d+)?)?\.webp"', s[a if a > 0 else 0:b if b > 0 else len(s)])
    if not m:
        return s
    return m.group(1)


def _preload(s):
    if 'rel="preload" as="image"' in s:
        return s
    m = re.search(r"<img\b[^>]*fetchpriority=\"high\"[^>]*>", s)
    if not m:
        return s
    tag = m.group(0)
    src = re.search(r'\ssrc="([^"]+)"', tag)
    if not src:
        return s
    link = f'<link rel="preload" as="image" href="{src.group(1)}" fetchpriority="high"'
    srcset = re.search(r'\ssrcset="([^"]+)"', tag)
    sizes = re.search(r'\ssizes="([^"]+)"', tag)
    if srcset:
        link += f' imagesrcset="{srcset.group(1)}"'
    if sizes:
        link += f' imagesizes="{sizes.group(1)}"'
    link += ">"
    # so früh wie möglich im Kopf
    return s.replace("<meta charset=\"utf-8\">", "<meta charset=\"utf-8\">" + link, 1) if '<meta charset="utf-8">' in s \
        else s.replace("</head>", link + "</head>", 1)


def _blogposting(s, stand):
    def ersetzen(m):
        try:
            daten = json.loads(m.group(1))
        except Exception:
            return m.group(0)
        if daten.get("@type") not in ("BlogPosting", "Article"):
            return m.group(0)
        daten.setdefault("author", AUTORIN)
        daten["publisher"] = HERAUSGEBER
        if stand:
            daten["dateModified"] = max(stand, daten.get("datePublished", stand))
        return '<script type="application/ld+json">%s</script>' % json.dumps(daten, ensure_ascii=False)
    return re.sub(r'<script type="application/ld\+json">(\{.*?\})</script>', ersetzen, s, flags=re.S)


def _itemlist(s, rel, out):
    """ItemList für Übersichtsseiten: alle Karten, die auf Unterseiten dieses Bereichs zeigen."""
    bereiche = {"/reisen/": "/reisen/", "/en/tours/": "/en/tours/", "/reisefuehrer/": "/reisefuehrer/",
                "/en/travel-guide/": "/en/travel-guide/", "/blog/": "/blog/", "/en/blog/": "/en/blog/",
                "/praktische-infos/": "/praktische-infos/", "/en/practical-info/": "/en/practical-info/"}
    if rel not in bereiche or '"ItemList"' in s:
        return s
    a = s.find("</header>")
    b = s.find("<footer")
    teil = s[a:b]
    gesehen = []
    for href in re.findall(r'<a[^>]+href="(' + re.escape(rel) + r'[a-z0-9-]+/)"', teil):
        if href not in gesehen and (out / href.strip("/") / "index.html").exists():
            gesehen.append(href)
    if len(gesehen) < 3:
        return s
    daten = {"@context": "https://schema.org", "@type": "ItemList", "numberOfItems": len(gesehen),
             "itemListElement": [{"@type": "ListItem", "position": i + 1, "url": DOMAIN + h} for i, h in enumerate(gesehen)]}
    return s.replace("</head>", '<script type="application/ld+json">%s</script></head>' % json.dumps(daten, ensure_ascii=False), 1)


# ---------------------------------------------------------------- Markdown

KARTE = re.compile(r"\[([^\[\]]*?)\*\*([^\[\]*]+?)\*\*([^\[\]]*?)\]\((https?://[^)\s]+)\)")
SCHLUSS = re.compile(r"\s*(Reise ansehen|Mehr erfahren|Weiterlesen|Lesen|Ansehen|View tour|Read more|Read|View|See the trip)\s*$")


def _md_aufraeumen(md, stand):
    def karte(m):
        vorne, titel, hinten, url = (x.strip() for x in m.groups())
        hinten = SCHLUSS.sub("", hinten).strip()
        teile = [t for t in (vorne.replace(" · ", ", "), hinten) if t]
        return f"\n- [{titel}]({url})" + (": " + ". ".join(teile) if teile else "")
    md = KARTE.sub(karte, md)
    md = re.sub(r"\n{3,}", "\n\n", md)
    md = re.sub(r"^(- \[.*)\n\n(?=- \[)", r"\1\n", md, flags=re.M)
    if "\nStand: " not in md:
        md = re.sub(r"^(Quelle: \S+)$", r"\1\nStand: " + stand, md, count=1, flags=re.M)
    return md


LLMS_FULL = [
    "/", "/uber-uns/", "/reisen/", "/reisearten/", "/praktische-infos/faq/", "/praktische-infos/",
    "/praktische-infos/beste-reisezeit/", "/praktische-infos/einreise-visum/", "/praktische-infos/sicherheit/",
    "/praktische-infos/malaria-impfungen/", "/praktische-infos/wie-viele-tage-madagaskar/",
    "/praktische-infos/erste-madagaskar-reise-welche-region/", "/reisezeit/", "/reisefuehrer/",
    "/reisen/grosse-rundreise/", "/reisen/sued-madagaskar/", "/reisen/nord-madagaskar/",
    "/reisen/ost-und-sued-madagaskar/", "/reisen/west-madagaskar/", "/reisen/lemuren-naturreise/",
    "/angebot-anfragen/",
]


def _llms_full(out):
    teile = ["# Lemurenland: vollständige Texte der wichtigsten Seiten\n",
             "> Lemurenland ist eine Reisevermittlung aus Hagen am Teutoburger Wald für individuell geplante Reisen "
             "nach Madagaskar, gegründet 2013 von Lova Sandkämper, mit einem Team in Deutschland und in Madagaskar. "
             "Diese Datei enthält den Text der wichtigsten Seiten, damit nicht jede Seite einzeln abgerufen werden muss. "
             "Die Übersicht aller Seiten steht in " + DOMAIN + "/llms.txt\n",
             f"Stand: {HEUTE}\n"]
    for rel in LLMS_FULL:
        md = out / rel.strip("/") / "index.md" if rel != "/" else out / "index.md"
        if md.exists():
            text = md.read_text(encoding="utf-8").strip()
            text = re.sub(r"^(#{1,5}) ", r"#\1 ", text, flags=re.M)
            teile.append("\n---\n\n" + text + "\n")
    (out / "llms-full.txt").write_text("\n".join(teile), encoding="utf-8")
    llms = out / "llms.txt"
    if llms.exists():
        s = llms.read_text(encoding="utf-8")
        if "llms-full.txt" not in s:
            s = s.replace("\n\n## ", f"\n\nVollständige Texte der wichtigsten Seiten: {DOMAIN}/llms-full.txt\n\n## ", 1)
            llms.write_text(s, encoding="utf-8")


# ---------------------------------------------------------------- Bild für soziale Netze (1200 x 630)

SCHRIFTEN = Path(__file__).parent / "schriften"
LOGO = Path(__file__).parent.parent / "site" / "static" / "logo-hell.png"


def _rubrik(rel):
    en = rel.startswith("/en/")
    for pfad, de, eng in (("/praktische-infos/", "Praktische Infos", "Practical info"),
                          ("/en/practical-info/", "Praktische Infos", "Practical info"),
                          ("/reisearten/", "Reisearten", "Ways to travel"),
                          ("/en/ways-to-travel/", "Reisearten", "Ways to travel"),
                          ("/reisefuehrer/", "Reiseführer", "Travel guide"),
                          ("/en/travel-guide/", "Reiseführer", "Travel guide"),
                          ("/reisezeit/", "Reisezeit", "When to go"),
                          ("/en/when-to-go/", "Reisezeit", "When to go"),
                          ("/blog/", "Blog", "Blog"), ("/en/blog/", "Blog", "Blog")):
        if rel.startswith(pfad) or rel.startswith("/en" + pfad):
            return eng if en else de
    return "Madagaskar-Reisen seit 2013" if not en else "Madagascar trips since 2013"


def _titel(s):
    m = re.search(r"<h1[^>]*>(.*?)</h1>", s, re.S)
    t = m.group(1) if m else (re.search(r"<title>(.*?)</title>", s, re.S) or [None, ""])[1]
    t = re.sub(r"<[^>]+>", "", t)
    t = re.sub(r"\s*\|\s*Lemurenland\s*$", "", t)
    import html as _h
    return _h.unescape(re.sub(r"\s+", " ", t)).strip()


SCHRIFT_QUELLEN = {
    "LeagueGothic": "https://cdn.jsdelivr.net/npm/@fontsource/league-gothic@5/files/league-gothic-latin-400-normal.woff",
    "JosefinSans-SemiBold": "https://cdn.jsdelivr.net/npm/@fontsource/josefin-sans@5/files/josefin-sans-latin-600-normal.woff",
}
_SCHRIFT_DATEN = {}


def _schrift(name, groesse):
    """Schrift (OFL) beim Build laden: zuerst aus tools/schriften, sonst von jsDelivr (Fontsource)."""
    import io
    from PIL import ImageFont
    if name not in _SCHRIFT_DATEN:
        daten = None
        for endung in (".ttf", ".woff"):
            lokal = SCHRIFTEN / (name + endung)
            if lokal.exists():
                daten = lokal.read_bytes()
                break
        if daten is None:
            try:
                with urllib.request.urlopen(SCHRIFT_QUELLEN[name], timeout=30) as r:
                    daten = r.read()
            except Exception:
                daten = b""
        _SCHRIFT_DATEN[name] = daten
    if not _SCHRIFT_DATEN[name]:
        raise OSError("Schrift nicht verfügbar: " + name)
    return ImageFont.truetype(io.BytesIO(_SCHRIFT_DATEN[name]), groesse)


def _sozialbild(out, rel, titel, cache):
    try:
        from PIL import Image, ImageDraw
    except Exception:
        return None
    rubrik = _rubrik(rel)
    name = hashlib.sha256(f"v1|{rubrik}|{titel}".encode("utf-8")).hexdigest()[:16] + ".jpg"
    ziel = out / "bilder-web" / "teilen" / name
    pfad = "/bilder-web/teilen/" + name
    if name in cache:
        return pfad
    ziel.parent.mkdir(parents=True, exist_ok=True)
    W, H = 1200, 630
    im = Image.new("RGB", (W, H), "#1F2933")
    d = ImageDraw.Draw(im)
    d.rectangle([0, H - 14, W, H], fill="#E47B02")
    if LOGO.exists():
        logo = Image.open(LOGO).convert("RGBA")
        logo.thumbnail((300, 143))
        im.paste(logo, (64, 52), logo)
    kl = _schrift("JosefinSans-SemiBold", 30)
    d.text((W - 64, 70), rubrik.upper(), font=kl, fill="#F4A64A", anchor="ra")
    # Titel: größte Schrift, mit der er in höchstens drei Zeilen passt
    breite = W - 128
    for groesse in (112, 100, 90, 80, 72, 64, 56):
        f = _schrift("LeagueGothic", groesse)
        zeilen, zeile = [], ""
        for wort in titel.upper().split():
            probe = (zeile + " " + wort).strip()
            if d.textlength(probe, font=f) <= breite:
                zeile = probe
            else:
                if zeile:
                    zeilen.append(zeile)
                zeile = wort
        if zeile:
            zeilen.append(zeile)
        if len(zeilen) <= 3 and all(d.textlength(z, font=f) <= breite for z in zeilen):
            break
    hoehe = int(groesse * 0.95)
    y = H - 96 - hoehe * len(zeilen)
    for z in zeilen:
        d.text((64, y), z, font=f, fill="#FFFFFF")
        y += hoehe
    fs = _schrift("JosefinSans-SemiBold", 26)
    d.text((64, H - 62), "lemurenland.de", font=fs, fill="#E4E7EB")
    im.save(ziel, "JPEG", quality=86, optimize=True)
    cache.add(name)
    return pfad


# ---------------------------------------------------------------- Kopf der Reiseübersicht

KOPF = {
    "/reisen/": (
        '<h1>Unsere Reisen</h1><p class="intro-blog">Jede Reise planen wir mit Ihnen individuell. '
        'Die Programme sind Vorschläge, die wir an Ihre Zeit und Ihre Wünsche anpassen.</p>',
        '<h1>Madagaskar Rundreisen, individuell geplant</h1><p class="intro-blog">Regenwald, Baobabs, Tsingy und Strand: '
        'Jede Madagaskar Rundreise planen wir mit Ihnen individuell, mit privatem Fahrer und unserem Team vor Ort. '
        'Die Routen unten sind Vorschläge. Wir passen sie an Ihre Zeit und Ihre Wünsche an.</p>'),
    "/en/tours/": (
        '<h1>Our tours</h1><p class="intro-blog">We plan every trip individually with you. '
        'The programmes are suggestions that we adapt to your time and wishes.</p>',
        '<h1>Madagascar tours, planned around you</h1><p class="intro-blog">Rainforest, baobabs, tsingy and beaches: '
        'we plan every Madagascar tour individually with you, with a private driver and our team on the ground. '
        'The routes below are suggestions. We adapt them to your time and your wishes.</p>'),
}


def _kopf(datei, rel):
    if rel not in KOPF:
        return
    alt, neu = KOPF[rel]
    s = datei.read_text(encoding="utf-8")
    if alt in s:
        datei.write_text(s.replace(alt, neu, 1), encoding="utf-8")
    md = datei.parent / "index.md"
    if md.exists():
        import html as _h
        t = md.read_text(encoding="utf-8")
        a_h1, a_p = re.findall(r"<h1>(.*?)</h1><p[^>]*>(.*?)</p>", alt)[0]
        n_h1, n_p = re.findall(r"<h1>(.*?)</h1><p[^>]*>(.*?)</p>", neu)[0]
        t = t.replace("# " + a_h1 + "\n", "# " + n_h1 + "\n", 1).replace(_h.unescape(a_p), n_p, 1)
        md.write_text(t, encoding="utf-8")


# ---------------------------------------------------------------- Vergleichstabelle der Rundreisen

TABELLE_TEXT = {
    "/reisen/": dict(h2="Alle Rundreisen im Vergleich", kopf=("Reise", "Dauer", "Region", "Beste Reisezeit"),
                     intro="Dauer, Region und beste Reisezeit auf einen Blick. Jede Route lässt sich verlängern, kürzen oder mit einer anderen verbinden.",
                     marke="Tagesausflüge", label=("Beste Reisezeit",)),
    "/en/tours/": dict(h2="All tours compared", kopf=("Tour", "Duration", "Region", "Best time to travel"),
                       intro="Duration, region and the best time to travel at a glance. Every route can be extended, shortened or combined with another.",
                       marke="Day trips", label=("Best time to travel", "Best time")),
}
TABELLE_CSS = ("<style>.rt-wrap{overflow-x:auto;margin:8px 0 48px}.rt{width:100%;border-collapse:collapse;font-size:16px;line-height:1.4}"
               ".rt th,.rt td{text-align:left;padding:12px 14px;border-bottom:1px solid #D9DEE3;vertical-align:top}"
               ".rt th{font-weight:700;border-bottom:2px solid #1F2933;white-space:nowrap}"
               ".rt td:nth-child(2){white-space:nowrap}.rt a{font-weight:700}"
               "@media(max-width:640px){.rt thead{display:none}.rt tr{display:block;padding:12px 0;border-bottom:1px solid #D9DEE3}"
               ".rt td{display:block;border:0;padding:2px 0;white-space:normal!important}"
               ".rt td[data-l]::before{content:attr(data-l) \": \";font-weight:700}}</style>")


def _tabelle(datei, rel, out):
    cfg = TABELLE_TEXT.get(rel)
    if not cfg:
        return
    s = datei.read_text(encoding="utf-8")
    if 'class="rt"' in s:
        return
    i = s.find('<h2 class="reisen-h2">' + cfg["marke"])
    if i < 0:
        return
    zeilen = []
    for href, meta, name in re.findall(r'<a href="(' + re.escape(rel) + r'[a-z0-9-]+/)">.*?<span class="meta">([^<]*)</span><strong>([^<]*)</strong>', s[:i], re.S):
        dauer, _, region = meta.partition(" · ")
        seite = out / href.strip("/") / "index.html"
        zeit = ""
        if seite.exists():
            fakten = dict(re.findall(r"<span[^>]*>([^<]{2,30})</span><b>([^<]*)</b>", seite.read_text(encoding="utf-8")))
            zeit = next((fakten[k] for k in cfg["label"] if k in fakten), "")
        tage = int(re.match(r"\d+", dauer).group(0)) if re.match(r"\d+", dauer) else 0
        k = cfg["kopf"]
        zeilen.append((tage, f'<tr><td><a href="{href}">{name}</a></td><td data-l="{k[1]}">{dauer}</td>'
                              f'<td data-l="{k[2]}">{region}</td><td data-l="{k[3]}">{zeit}</td></tr>'))
    if len(zeilen) < 3:
        return
    zeilen.sort(key=lambda z: z[0])
    k = cfg["kopf"]
    block = (TABELLE_CSS + f'<h2 class="reisen-h2" id="vergleich">{cfg["h2"]}</h2><p class="intro-blog">{cfg["intro"]}</p>'
             f'<div class="rt-wrap"><table class="rt"><thead><tr><th scope="col">{k[0]}</th><th scope="col">{k[1]}</th>'
             f'<th scope="col">{k[2]}</th><th scope="col">{k[3]}</th></tr></thead><tbody>'
             + "".join(z[1] for z in zeilen) + "</tbody></table></div>")
    datei.write_text(s[:i] + block + s[i:], encoding="utf-8")


# ---------------------------------------------------------------- Reisedauer und Fragen auf der Reiseübersicht

def _a(href, text):
    return f'<a href="{href}">{text}</a>'


def _dauer_und_fragen(sprache):
    if sprache == "de":
        r, p = "/reisen/", "/praktische-infos/"
        dauer = dict(
            h2="Wie viele Tage für eine Madagaskar Rundreise?",
            intro="Madagaskar ist gut anderthalbmal so groß wie Deutschland, und viele Strecken sind Erdpisten. "
                  "Für eine erste Reise empfehlen wir mindestens zwei Wochen.",
            karten=[("10 bis 12 Tage", "Eine Region gründlich, zum Beispiel " + _a(r + "osten-und-sainte-marie/", "Osten und Sainte-Marie") + ", "
                     + _a(r + "west-madagaskar/", "West-Madagaskar") + " oder " + _a(r + "nord-madagaskar/", "Nord-Madagaskar") + "."),
                    ("14 Tage", "Zwei Landschaften verbinden, ohne jeden Tag die Koffer zu packen: die "
                     + _a(r + "lemuren-naturreise/", "Naturreise zu den Lemuren") + ", " + _a(r + "sued-madagaskar/", "Süd-Madagaskar")
                     + " oder " + _a(r + "ost-und-sued-madagaskar/", "Ost- und Süd-Madagaskar") + "."),
                    ("21 Tage", "Eine echte Rundreise über die ganze Insel: die " + _a(r + "grosse-rundreise/", "große Madagaskar-Rundreise") + ".")],
            mehr=_a(p + "wie-viele-tage-madagaskar/", "Mehr dazu: Wie viele Tage braucht man für Madagaskar?")
                 + "<br>" + _a("/reisen/madagaskar-rundreise-und-baden/", "Rundreisen mit Strand und Badetagen"))
        fragen_h2 = "Häufige Fragen zur Madagaskar Rundreise"
        fragen = [
            ("Wann ist die beste Reisezeit für eine Madagaskar Rundreise?",
             "Für die meisten Regionen die Trockenzeit von Mai bis Oktober. Der Osten ist zwischen Juli und November am trockensten, "
             "der Westen zwischen Juli und September. Von Dezember bis April ist Regen- und Zyklonzeit. Die beste Zeit für jede unserer Reisen "
             "steht in der Tabelle oben.", p + "beste-reisezeit/", "Mehr zur Reisezeit"),
            ("Ist Madagaskar sicher?",
             "Die Lage hat sich nach den Protesten von 2025 beruhigt. Das Auswärtige Amt rät, nachts nicht zu fahren und in Antananarivo "
             "auf Wertsachen zu achten, und warnt vor einigen Orten. Auf unseren Reisen fahren Sie mit privatem Fahrer und nur bei Tageslicht.",
             p + "sicherheit/", "Mehr zur Sicherheit"),
            ("Kann man Madagaskar auf eigene Faust bereisen?",
             "Ja, mit Buschtaxis und Taxis. Mietwagen gibt es in Madagaskar meist nur mit Fahrer. Rechnen Sie mit langen Fahrzeiten: "
             "Für die RN7 von Antananarivo nach Toliara braucht ein Buschtaxi rund 36 Stunden. Deshalb reisen viele Gäste mit privatem Fahrer, "
             "so wie auf unseren Rundreisen.", p + "wie-viele-tage-madagaskar/", "Mehr zu Strecken und Fahrzeiten"),
            ("Ist Madagaskar teuer?",
             "Vor Ort ist vieles günstig: Der Eintritt in einen Nationalpark kostet für ausländische Erwachsene 55.000 oder 65.000 Ariary, "
             "etwa 11 bis 13 Euro. Ins Gewicht fallen vor allem der Flug, Fahrer, Guides und Unterkünfte. Was Ihre Reise kostet, hängt von Dauer, "
             "Route und Unterkünften ab. Den Preis nennen wir Ihnen in Ihrem persönlichen Angebot.", "/angebot-anfragen/", "Reise anfragen"),
        ]
    else:
        r, p = "/en/tours/", "/en/practical-info/"
        dauer = dict(
            h2="How many days for a Madagascar tour?",
            intro="Madagascar is about one and a half times the size of Germany, and many roads are dirt tracks. "
                  "For a first trip we recommend at least two weeks.",
            karten=[("10 to 12 days", "One region in depth, for example " + _a(r + "osten-und-sainte-marie/", "the East and Sainte-Marie") + ", "
                     + _a(r + "west-madagaskar/", "West Madagascar") + " or " + _a(r + "nord-madagaskar/", "North Madagascar") + "."),
                    ("14 days", "Two landscapes without packing your bags every day: the "
                     + _a(r + "lemuren-naturreise/", "lemur nature tour") + ", " + _a(r + "sued-madagaskar/", "South Madagascar")
                     + " or " + _a(r + "ost-und-sued-madagaskar/", "East and South Madagascar") + "."),
                    ("21 days", "A real tour of the whole island: the " + _a(r + "grosse-rundreise/", "grand Madagascar tour") + ".")],
            mehr=_a(p + "wie-viele-tage-madagaskar/", "More: how many days do you need for Madagascar?")
                 + "<br>" + _a("/en/tours/madagascar-tour-and-beach/", "Tours with beach days"))
        fragen_h2 = "Frequently asked questions about Madagascar tours"
        fragen = [
            ("When is the best time for a Madagascar tour?",
             "For most regions, the dry season from May to October. The east is driest between July and November, the west between July "
             "and September. December to April is the rainy and cyclone season. The best time for each of our tours is in the table above.",
             p + "beste-reisezeit/", "More on when to go"),
            ("Is Madagascar safe?",
             "The situation has calmed down since the protests of 2025. The German Foreign Office advises against driving at night, asks "
             "travellers to watch their valuables in Antananarivo and warns about some places. On our tours you travel with a private driver "
             "and only in daylight.", p + "sicherheit/", "More on safety"),
            ("Can you travel Madagascar independently?",
             "Yes, by bush taxi and taxi. Hire cars in Madagascar usually come with a driver. Expect long journeys: a bush taxi takes about "
             "36 hours on the RN7 from Antananarivo to Toliara. That is why many guests travel with a private driver, as on our tours.",
             p + "wie-viele-tage-madagaskar/", "More on routes and driving times"),
            ("Is Madagascar expensive?",
             "Many things on the ground are cheap: a national park ticket for foreign adults costs 55,000 or 65,000 ariary, about 11 to 13 euros. "
             "The main costs are the flight, driver, guides and accommodation. What your trip costs depends on its length, route and lodges. "
             "We give you the price in your personal quote.", "/en/enquiry/", "Send an enquiry"),
        ]
    karten = "".join(f'<div class="rd-karte"><b>{t}</b><p>{x}</p></div>' for t, x in dauer["karten"])
    html = (DAUER_CSS + f'<h2 class="reisen-h2" id="dauer">{dauer["h2"]}</h2><p class="intro-blog">{dauer["intro"]}</p>'
            f'<div class="rd">{karten}</div><p class="rd-mehr">{dauer["mehr"]}</p>'
            f'<h2 class="reisen-h2" id="fragen">{fragen_h2}</h2><div class="rf">'
            + "".join(f'<details{" open" if i == 0 else ""}><summary>{q}</summary><p>{a} <a href="{h}">{l}</a></p></details>'
                      for i, (q, a, h, l) in enumerate(fragen))
            + "</div>")
    schema = {"@context": "https://schema.org", "@type": "FAQPage",
              "mainEntity": [{"@type": "Question", "name": q, "acceptedAnswer": {"@type": "Answer", "text": a}} for q, a, _, _ in fragen]}
    return html, schema


DAUER_CSS = ("<style>.rd{display:grid;grid-template-columns:repeat(auto-fit,minmax(240px,1fr));gap:20px;margin:8px 0 12px}"
             ".rd-karte{border:1px solid #D9DEE3;border-top:4px solid #E47B02;border-radius:4px;padding:18px 20px}"
             ".rd-karte b{display:block;font-size:22px;margin-bottom:6px}.rd-karte p{margin:0;font-size:16px;line-height:1.5}"
             ".rd-mehr{margin:0 0 48px;font-size:16px}"
             ".rf{max-width:52em;margin:0 0 56px}.rf details{border-bottom:1px solid #E4E7EB}"
             ".rf summary{cursor:pointer;list-style:none;padding:16px 36px 16px 0;font-weight:700;font-size:18px;position:relative}"
             ".rf summary::-webkit-details-marker{display:none}"
             ".rf summary::after{content:\"+\";position:absolute;right:6px;top:12px;font-size:24px;color:#E47B02;font-weight:400}"
             ".rf details[open] summary::after{content:\"\\2212\"}.rf p{margin:0 0 16px;font-size:16px;line-height:1.6}</style>")


def _dauer_einfuegen(datei, rel):
    if rel not in ("/reisen/", "/en/tours/"):
        return
    s = datei.read_text(encoding="utf-8")
    if 'id="dauer"' in s:
        return
    marke = '<h2 class="reisen-h2">' + ("Tagesausflüge" if rel == "/reisen/" else "Day trips")
    i = s.find(marke)
    if i < 0:
        return
    html, schema = _dauer_und_fragen("de" if rel == "/reisen/" else "en")
    s = s[:i] + html + s[i:]
    s = s.replace("</head>", '<script type="application/ld+json">%s</script></head>' % json.dumps(schema, ensure_ascii=False), 1)
    datei.write_text(s, encoding="utf-8")


# ---------------------------------------------------------------- Sammelseiten unter /reisen/ (14 Tage, Rundreise und Baden)

VIERZEHN = "/reisen/madagaskar-rundreise-14-tage/"
BADEN = "/reisen/madagaskar-rundreise-und-baden/"
ZEHN = "/reisen/madagaskar-rundreise-10-tage/"

ANFRAGE_KNOPF = ('<p style="margin:0 0 64px"><a href="/angebot-anfragen/" style="display:inline-block;background:#E47B02;color:#1F2933;'
                 'font-weight:700;text-decoration:none;padding:14px 26px;border-radius:3px">Reise anfragen</a></p>')

ANFRAGE_KNOPF_EN = ('<p style="margin:0 0 64px"><a href="/en/enquiry/" style="display:inline-block;background:#E47B02;color:#1F2933;'
                    'font-weight:700;text-decoration:none;padding:14px 26px;border-radius:3px">Send an enquiry</a></p>')

STRAENDE = {
    "madaschleife": "Andavadoaka, Ifaty",
    "tiefer-sueden": "Anakao, Nosy Ve",
    "osten-und-sainte-marie": "Sainte-Marie",
    "nord-madagaskar": "Ramena, Smaragdmeer, Nosy Be",
    "rn7-und-anakao": "Anakao, Nosy Ve",
    "hochzeitsreise": "Tsarabanjina, Nosy Be",
    "sued-madagaskar": "Ifaty",
    "ost-und-sued-madagaskar": "Ifaty",
    "grosse-rundreise": "Ifaty, Smaragdmeer",
}

STRAENDE_EN = {k: v.replace("Smaragdmeer", "Emerald Sea") for k, v in STRAENDE.items()}

SAMMELSEITEN = [
    dict(
        pfad=VIERZEHN, partner="/en/tours/madagascar-tour-14-days/",
        titel="Madagaskar Rundreise 14 Tage: Routen für zwei Wochen | Lemurenland",
        beschr="Madagaskar in zwei Wochen: Rundreisen von 13 bis 15 Tagen durch Süden, Osten, Hochland und Regenwald. "
               "Mit privatem Fahrer, individuell an Ihre Wünsche angepasst.",
        h1="Madagaskar Rundreise in 14 Tagen", kurzname="Madagaskar Rundreise 14 Tage",
        listenname="Madagaskar Rundreisen von 13 bis 15 Tagen",
        intro="Für eine erste Madagaskar-Reise empfehlen wir mindestens zwei Wochen. In dieser Zeit verbinden Sie zwei "
              "Landschaften, ohne jeden Tag die Koffer zu packen. Hier sind unsere Rundreisen von 13 bis 15 Tagen. Jede passen wir an Ihre Zeit "
              "und Ihre Wünsche an.",
        h2_karten="Unsere Rundreisen für zwei Wochen",
        auswahl=lambda href, tage: 13 <= tage <= 15,
        spalte=None,
        abschnitte=lambda: (
            '<h2 class="reisen-h2">Mehr oder weniger Zeit?</h2>'
            '<p class="intro-blog">Für eine Region reichen zehn bis zwölf Tage, zum Beispiel '
            + _a("/reisen/osten-und-sainte-marie/", "Osten und Sainte-Marie") + " oder " + _a("/reisen/nord-madagaskar/", "Nord-Madagaskar")
            + '. Wer den Osten, den Süden und den Westen in einer Reise sehen möchte, nimmt sich drei Wochen: Die '
            + _a("/reisen/grosse-rundreise/", "große Madagaskar-Rundreise") + ' dauert 21 Tage. Alle Routen finden Sie in der '
            + _a("/reisen/", "Übersicht unserer Rundreisen") + '. Warum die Entfernungen auf der Karte täuschen, erklärt unser Ratgeber '
            + _a("/praktische-infos/wie-viele-tage-madagaskar/", "Wie viele Tage braucht man für Madagaskar?") + '.</p>'
            '<h2 class="reisen-h2">Ihre zwei Wochen planen</h2>'
            '<p class="intro-blog">Sagen Sie uns, wann Sie reisen möchten und was Ihnen wichtig ist. Wir schlagen Ihnen eine Route vor, '
            'die in Ihre zwei Wochen passt.</p>' + ANFRAGE_KNOPF),
        md_intro="Für eine erste Madagaskar-Reise empfehlen wir mindestens zwei Wochen. Hier sind unsere Rundreisen von 13 bis 15 Tagen:",
    ),
    dict(
        pfad=BADEN, partner="/en/tours/madagascar-tour-and-beach/",
        titel="Madagaskar Rundreise und Baden: Routen mit Strand | Lemurenland",
        beschr="Rundreise und Strand verbinden: Routen durch Madagaskar mit Tagen am Meer in Ifaty, Anakao, Nosy Be, "
               "Sainte-Marie oder am Smaragdmeer. Mit privatem Fahrer, individuell geplant.",
        h1="Madagaskar Rundreise mit Baden", kurzname="Madagaskar Rundreise und Baden",
        listenname="Madagaskar Rundreisen mit Strandtagen",
        intro="Nach Regenwald, Lemuren und langen Fahrtagen tun ein paar Tage am Meer gut. Diese Rundreisen verbinden beides: "
              "Sie sehen das Landesinnere und verbringen Zeit an einem Strand, mal zwischendurch, meist zum Schluss. "
              "Jede Route passen wir an, auch mit mehr Badetagen.",
        h2_karten="Rundreisen mit Strand",
        auswahl=lambda slug, tage: slug in STRAENDE,
        spalte=STRAENDE,
        abschnitte=lambda: (
            '<h2 class="reisen-h2">Welcher Strand zu welcher Route?</h2>'
            '<p class="intro-blog"><b>Im Südwesten</b> liegen Ifaty und Anakao. Bei Ifaty schützt ein Korallenriff eine flache Lagune, '
            'gut zum Schnorcheln und für Familien. Anakao erreichen Sie nur mit dem Boot ab Toliara, davor liegt die kleine Insel Nosy Ve. '
            'Hierhin führen die Routen über die RN7.</p>'
            '<p class="intro-blog"><b>Im Norden</b> ist das Meer rund um Nosy Be ruhig und warm. Vor Diego-Suarez liegen die türkisfarbenen '
            'Buchten des Smaragdmeers mit dem ruhigen Strand von Ramena.</p>'
            '<p class="intro-blog"><b>Im Osten</b> schützt ein Riff große Teile der Insel Sainte-Marie, dahinter liegen ruhige Lagunen. '
            'Von Juni bis September ziehen dort Buckelwale vorbei.</p>'
            '<h2 class="reisen-h2">Gut zu wissen</h2>'
            '<p class="intro-blog">An der Ostküste ist das offene Meer an vielen Stellen gefährlich, baden Sie dort nur in geschützten Lagunen. '
            'Am wärmsten ist das Wasser von Dezember bis April, das ist aber Regen- und Zyklonzeit. Im Oktober liegen die meisten Küsten bei '
            '25 bis 26 Grad, bei trockenem Wetter. Mehr dazu in unserem Ratgeber '
            + _a("/praktische-infos/baden-straende-madagaskar/", "Baden und Strände in Madagaskar") + ' und unter '
            + _a("/reisearten/strand/", "Strände und Inseln") + '. Alle Routen finden Sie in der '
            + _a("/reisen/", "Übersicht unserer Rundreisen") + '.</p>'
            '<h2 class="reisen-h2">Ihre Reise mit Strand planen</h2>'
            '<p class="intro-blog">Sagen Sie uns, ob Sie lieber schnorcheln, Wale sehen oder einfach im Wasser liegen, und wie viele Tage am Meer '
            'Sie sich wünschen. Dann schlagen wir Ihnen die passende Route vor.</p>' + ANFRAGE_KNOPF),
        md_intro="Rundreisen mit Strandtagen in Ifaty, Anakao, Nosy Be, Sainte-Marie oder am Smaragdmeer:",
    ),
    dict(
        pfad=ZEHN, partner="/en/tours/madagascar-tour-10-days/",
        titel="Madagaskar Rundreise 10 Tage: Routen für 9 bis 12 Tage | Lemurenland",
        beschr="Madagaskar in zehn Tagen: Rundreisen von 9 bis 12 Tagen durch den Norden, Osten, Westen oder Süden. "
               "Eine Region gründlich, mit privatem Fahrer und individuell angepasst.",
        h1="Madagaskar Rundreise in 10 Tagen", kurzname="Madagaskar Rundreise 10 Tage",
        listenname="Madagaskar Rundreisen von 9 bis 12 Tagen",
        intro="Mit zehn bis zwölf Tagen sehen Sie eine Region gründlich, statt die ganze Insel im Eiltempo. "
              "Hier sind unsere Rundreisen von 9 bis 12 Tagen: der Norden mit Tsingy und Nosy Be, der Osten mit Regenwald und Sainte-Marie, "
              "der Westen mit Baobabs und Tsingy oder der Süden über die RN7 bis ans Meer. Jede Route passen wir an Ihre Zeit an.",
        h2_karten="Unsere Rundreisen für zehn Tage",
        auswahl=lambda href, tage: 9 <= tage <= 12,
        spalte=None,
        abschnitte=lambda: (
            '<h2 class="reisen-h2">Mehr Zeit?</h2>'
            '<p class="intro-blog">Mit zwei Wochen verbinden Sie zwei Landschaften: Die Routen dafür stehen unter '
            + _a(VIERZEHN, "Madagaskar Rundreise in 14 Tagen") + '. Wer zum Schluss ein paar Tage am Meer möchte, findet die passenden Routen unter '
            + _a(BADEN, "Rundreise mit Baden") + '. Die ganze Insel in drei Wochen zeigt die '
            + _a("/reisen/grosse-rundreise/", "große Madagaskar-Rundreise") + '. Alle Routen finden Sie in der '
            + _a("/reisen/", "Übersicht unserer Rundreisen") + '.</p>'
            '<h2 class="reisen-h2">Ihre zehn Tage planen</h2>'
            '<p class="intro-blog">Sagen Sie uns, wann Sie reisen möchten und welche Region Sie reizt. Wir schlagen Ihnen eine Route vor, '
            'die in Ihre Tage passt, ohne dass Sie jeden Tag im Auto sitzen.</p>' + ANFRAGE_KNOPF),
        md_intro="Mit zehn bis zwölf Tagen sehen Sie eine Region gründlich. Hier sind unsere Rundreisen von 9 bis 12 Tagen:",
    ),
    dict(
        sprache="en", pfad="/en/tours/madagascar-tour-14-days/", partner=VIERZEHN,
        titel="Madagascar tour in 14 days: routes for two weeks | Lemurenland",
        beschr="Madagascar in two weeks: tours of 13 to 15 days through the south, east, highlands and rainforest. "
               "With a private driver, tailored to your wishes.",
        h1="Madagascar tour in 14 days", kurzname="Madagascar tour in 14 days",
        listenname="Madagascar tours of 13 to 15 days",
        intro="For a first trip to Madagascar we recommend at least two weeks. That is enough to combine two landscapes "
              "without packing your bags every day. Here are our tours of 13 to 15 days. We adapt each one to your time and wishes.",
        h2_karten="Our tours for two weeks",
        auswahl=lambda slug, tage: 13 <= tage <= 15,
        spalte=None,
        abschnitte=lambda: (
            '<h2 class="reisen-h2">More or less time?</h2>'
            '<p class="intro-blog">Ten to twelve days are enough for one region, for example '
            + _a("/en/tours/osten-und-sainte-marie/", "the East and Sainte-Marie") + " or " + _a("/en/tours/nord-madagaskar/", "North Madagascar")
            + ': see ' + _a("/en/tours/madagascar-tour-10-days/", "Madagascar tour in 10 days") + '. If you want to see the east, the south and the west '
            'in one trip, allow three weeks: the ' + _a("/en/tours/grosse-rundreise/", "grand Madagascar tour") + ' takes 21 days. All routes are in the '
            + _a("/en/tours/", "overview of our tours") + '. Why distances on the map are misleading is explained in our guide '
            + _a("/en/practical-info/wie-viele-tage-madagaskar/", "How many days do you need for Madagascar?") + '.</p>'
            '<h2 class="reisen-h2">Plan your two weeks</h2>'
            '<p class="intro-blog">Tell us when you would like to travel and what matters to you. We will suggest a route that fits your two weeks.</p>'
            + ANFRAGE_KNOPF_EN),
        md_intro="For a first trip to Madagascar we recommend at least two weeks. Here are our tours of 13 to 15 days:",
    ),
    dict(
        sprache="en", pfad="/en/tours/madagascar-tour-and-beach/", partner=BADEN,
        titel="Madagascar tour and beach: routes with time by the sea | Lemurenland",
        beschr="Combine a tour and the beach: routes through Madagascar with days by the sea in Ifaty, Anakao, Nosy Be, "
               "Sainte-Marie or on the Emerald Sea. With a private driver, tailored to you.",
        h1="Madagascar tour with beach days", kurzname="Madagascar tour and beach",
        listenname="Madagascar tours with beach days",
        intro="After rainforest, lemurs and long days on the road, a few days by the sea do you good. These tours combine both: "
              "you see the interior and spend time on a beach, sometimes along the way, usually at the end. "
              "We adapt every route, including with more beach days.",
        h2_karten="Tours with a beach",
        auswahl=lambda slug, tage: slug in STRAENDE,
        spalte=STRAENDE_EN,
        abschnitte=lambda: (
            '<h2 class="reisen-h2">Which beach for which route?</h2>'
            '<p class="intro-blog"><b>In the south-west</b> are Ifaty and Anakao. At Ifaty a coral reef shelters a shallow lagoon, '
            'good for snorkelling and for families. Anakao can only be reached by boat from Toliara, with the small island of Nosy Ve offshore. '
            'The routes along the RN7 lead here.</p>'
            '<p class="intro-blog"><b>In the north</b> the sea around Nosy Be is calm and warm. Off Diego-Suarez lie the turquoise bays '
            'of the Emerald Sea and the calm beach of Ramena.</p>'
            '<p class="intro-blog"><b>In the east</b> a reef protects much of Sainte-Marie, with calm lagoons behind it. '
            'Humpback whales pass by from June to September.</p>'
            '<h2 class="reisen-h2">Good to know</h2>'
            '<p class="intro-blog">On the east coast the open sea is dangerous in many places, so swim only in sheltered lagoons. '
            'The water is warmest from December to April, but that is the rainy and cyclone season. In October most coasts are at '
            '25 to 26 degrees, with dry weather. More in our guide '
            + _a("/en/practical-info/baden-straende-madagaskar/", "Swimming and beaches in Madagascar") + ' and under '
            + _a("/en/ways-to-travel/strand/", "Beaches and islands") + '. All routes are in the '
            + _a("/en/tours/", "overview of our tours") + '.</p>'
            '<h2 class="reisen-h2">Plan your trip with a beach</h2>'
            '<p class="intro-blog">Tell us whether you would rather snorkel, see whales or simply lie in the water, and how many days by the sea '
            'you would like. We will suggest the right route.</p>' + ANFRAGE_KNOPF_EN),
        md_intro="Tours with days by the sea in Ifaty, Anakao, Nosy Be, Sainte-Marie or on the Emerald Sea:",
    ),
    dict(
        sprache="en", pfad="/en/tours/madagascar-tour-10-days/", partner=ZEHN,
        titel="Madagascar tour in 10 days: routes of 9 to 12 days | Lemurenland",
        beschr="Madagascar in ten days: tours of 9 to 12 days through the north, east, west or south. "
               "One region in depth, with a private driver and tailored to you.",
        h1="Madagascar tour in 10 days", kurzname="Madagascar tour in 10 days",
        listenname="Madagascar tours of 9 to 12 days",
        intro="With ten to twelve days you see one region properly instead of rushing round the whole island. "
              "Here are our tours of 9 to 12 days: the north with the Tsingy and Nosy Be, the east with rainforest and Sainte-Marie, "
              "the west with baobabs and Tsingy, or the south along the RN7 to the sea. We adapt each route to your time.",
        h2_karten="Our tours for ten days",
        auswahl=lambda slug, tage: 9 <= tage <= 12,
        spalte=None,
        abschnitte=lambda: (
            '<h2 class="reisen-h2">More time?</h2>'
            '<p class="intro-blog">With two weeks you can combine two landscapes: the routes are under '
            + _a("/en/tours/madagascar-tour-14-days/", "Madagascar tour in 14 days") + '. If you would like a few days by the sea at the end, see '
            + _a("/en/tours/madagascar-tour-and-beach/", "Madagascar tour and beach") + '. The whole island in three weeks is the '
            + _a("/en/tours/grosse-rundreise/", "grand Madagascar tour") + '. All routes are in the '
            + _a("/en/tours/", "overview of our tours") + '.</p>'
            '<h2 class="reisen-h2">Plan your ten days</h2>'
            '<p class="intro-blog">Tell us when you would like to travel and which region appeals to you. We will suggest a route that fits '
            'your days without sitting in the car every day.</p>' + ANFRAGE_KNOPF_EN),
        md_intro="With ten to twelve days you see one region properly. Here are our tours of 9 to 12 days:",
    ),
]


SPRACHE = {
    "de": dict(basis="/reisen/", tage=r"(\d+) Tage", kopf="/reisen/", zeit=("Beste Reisezeit",), vergleich="Die Routen im Vergleich",
               start="Start", reisen="Reisen", alle="Alle Reisen", anfrage="Reise anfragen", anfrage_url="/angebot-anfragen/",
               strand="Strand", quelle="Quelle"),
    "en": dict(basis="/en/tours/", tage=r"(\d+) days?", kopf="/en/tours/", zeit=("Best time to travel", "Best time"),
               vergleich="The routes compared", start="Home", reisen="Tours", alle="All tours", anfrage="Send an enquiry",
               anfrage_url="/en/enquiry/", strand="Beach", quelle="Source"),
}


def _slug(href):
    return href.rstrip("/").rsplit("/", 1)[-1]


def _sammelseite(out, cfg):
    sp = cfg.get("sprache", "de")
    L = SPRACHE[sp]
    basis = out / L["basis"].strip("/") / "index.html"
    if not basis.exists():
        return
    s = basis.read_text(encoding="utf-8")
    a, b = s.find("<main"), s.find("</main>")
    if a < 0 or b < 0:
        return
    karten = []
    for m in re.finditer(r'<a href="(' + re.escape(L["basis"]) + r'[a-z0-9-]+/)">(.*?)</a>', s[a:b], re.S):
        meta = re.search(r'<span class="meta">' + L["tage"], m.group(2))
        if meta and cfg["auswahl"](_slug(m.group(1)), int(meta.group(1))) and m.group(1) not in [k[0] for k in karten]:
            karten.append((m.group(1), int(meta.group(1)), m.group(0)))
    if len(karten) < 3:
        return
    karten.sort(key=lambda k: k[1])
    kk = list(TABELLE_TEXT[L["kopf"]]["kopf"])
    if cfg["spalte"]:
        kk[2] = L["strand"]
    zeilen = []
    for href, tage, karte in karten:
        meta = re.search(r'<span class="meta">([^<]*)</span><strong>([^<]*)</strong>', karte)
        dauer, _, region = meta.group(1).partition(" · ")
        dritte = cfg["spalte"].get(_slug(href), region) if cfg["spalte"] else region
        seite = out / href.strip("/") / "index.html"
        fakten = dict(re.findall(r"<span[^>]*>([^<]{2,30})</span><b>([^<]*)</b>", seite.read_text(encoding="utf-8"))) if seite.exists() else {}
        zeit = next((fakten[k] for k in L["zeit"] if k in fakten), "")
        zeilen.append(f'<tr><td><a href="{href}">{meta.group(2)}</a></td><td data-l="{kk[1]}">{dauer}</td>'
                      f'<td data-l="{kk[2]}">{dritte}</td><td data-l="{kk[3]}">{zeit}</td></tr>')
    stil = s[a:b]
    stil = stil[stil.find("<style>"):stil.find("</style>") + 8] if "<style>" in stil else ""
    inhalt = (
        '<main class="w">' + stil + TABELLE_CSS + f'<h1>{cfg["h1"]}</h1><p class="intro-blog">{cfg["intro"]}</p>'
        f'<h2 class="reisen-h2">{cfg["h2_karten"]}</h2><div class="reisen-raster">' + "".join(k[2] for k in karten) + '</div>'
        f'<h2 class="reisen-h2" id="vergleich">{L["vergleich"]}</h2>'
        f'<div class="rt-wrap"><table class="rt"><thead><tr><th scope="col">{kk[0]}</th><th scope="col">{kk[1]}</th>'
        f'<th scope="col">{kk[2]}</th><th scope="col">{kk[3]}</th></tr></thead><tbody>' + "".join(zeilen) + '</tbody></table></div>'
        + cfg["abschnitte"]() + '</main>')
    url = DOMAIN + cfg["pfad"]
    de_pfad = cfg["pfad"] if sp == "de" else cfg.get("partner")
    en_pfad = cfg["pfad"] if sp == "en" else cfg.get("partner")
    kopf = s[:a]
    kopf = re.sub(r'<script type="application/ld\+json">.*?</script>', "", kopf, flags=re.S)
    kopf = re.sub(r'<link rel="alternate" hreflang="[^"]*" href="[^"]*">', "", kopf)
    kopf = re.sub(r'<link rel="alternate" type="text/markdown"[^>]*>', "", kopf)
    kopf = re.sub(r'<link rel="preload" as="image"[^>]*>', "", kopf)
    if de_pfad and en_pfad:
        alt = (f'<link rel="alternate" hreflang="de" href="{DOMAIN}{de_pfad}"><link rel="alternate" hreflang="en" href="{DOMAIN}{en_pfad}">'
               f'<link rel="alternate" hreflang="x-default" href="{DOMAIN}{de_pfad}">')
        kopf = kopf.replace("</head>", alt + "</head>", 1)
    kopf = re.sub(r"<title>.*?</title>", "<title>" + cfg["titel"] + "</title>", kopf, flags=re.S)
    kopf = re.sub(r'(<link rel="canonical" href=")[^"]*', lambda m: m.group(1) + url, kopf)
    kopf = re.sub(r'(<meta property="og:url" content=")[^"]*', lambda m: m.group(1) + url, kopf)
    kopf = re.sub(r'(<meta (?:property|name)="(?:og|twitter):title" content=")[^"]*', lambda m: m.group(1) + cfg["titel"].split(" | ")[0], kopf)
    for muster in (r'(<meta name="description" content=")[^"]*', r'(<meta (?:property|name)="(?:og|twitter):description" content=")[^"]*'):
        kopf = re.sub(muster, lambda m: m.group(1) + cfg["beschr"], kopf)
    bild = re.search(r'<img[^>]+src="(/bilder-web/[^"]+?)-640x880\.webp"', karten[0][2])
    if bild and (out / (bild.group(1).strip("/") + "-1800.webp")).exists():
        kopf = re.sub(r'((?:og|twitter):image" content=")[^"]*', lambda m: m.group(1) + DOMAIN + bild.group(1) + "-1800.webp", kopf)
    if de_pfad:
        kopf = kopf.replace('href="/reisen/" hreflang="de"', f'href="{de_pfad}" hreflang="de"')
    if en_pfad:
        kopf = kopf.replace('href="/en/tours/" hreflang="en"', f'href="{en_pfad}" hreflang="en"')
    pfad = [{"@type": "ListItem", "position": 1, "name": L["start"], "item": DOMAIN + ("/" if sp == "de" else "/en/")},
            {"@type": "ListItem", "position": 2, "name": L["reisen"], "item": DOMAIN + L["basis"]},
            {"@type": "ListItem", "position": 3, "name": cfg["kurzname"], "item": url}]
    liste = {"@context": "https://schema.org", "@type": "ItemList", "name": cfg["listenname"], "numberOfItems": len(karten),
             "itemListElement": [{"@type": "ListItem", "position": i + 1, "url": DOMAIN + k[0]} for i, k in enumerate(karten)]}
    kopf = kopf.replace("</head>", '<script type="application/ld+json">%s</script><script type="application/ld+json">%s</script></head>' % (
        json.dumps({"@context": "https://schema.org", "@type": "BreadcrumbList", "itemListElement": pfad}, ensure_ascii=False),
        json.dumps(liste, ensure_ascii=False)), 1)
    rest = re.sub(r'<p class="foto-nachweis".*?</p>', "", s[b + 7:], flags=re.S)
    ziel = out / cfg["pfad"].strip("/") / "index.html"
    ziel.parent.mkdir(parents=True, exist_ok=True)
    ziel.write_text(kopf + inhalt + rest, encoding="utf-8")
    md = ["# " + cfg["h1"], "", "> " + cfg["beschr"], "", L["quelle"] + ": " + url, "", cfg["md_intro"], ""]
    for href, tage, karte in karten:
        m = re.search(r'<span class="meta">([^<]*)</span><strong>([^<]*)</strong><span class="kurz">([^<]*)', karte)
        extra = f" {L['strand']}: {cfg['spalte'][_slug(href)]}." if cfg["spalte"] and _slug(href) in cfg["spalte"] else ""
        md.append(f"- [{m.group(2)}]({DOMAIN}{href}): {m.group(1).replace(' · ', ', ')}. {m.group(3) if m else ''}{extra}")
    md += ["", L["alle"] + ": " + DOMAIN + L["basis"], L["anfrage"] + ": " + DOMAIN + L["anfrage_url"], ""]
    (ziel.parent / "index.md").write_text("\n".join(md), encoding="utf-8")


def _sammelseiten(out):
    for cfg in SAMMELSEITEN:
        _sammelseite(out, cfg)
    try:
        import hervorheben
        hervorheben._nachweise(out)
    except Exception as fehler:
        print("Bildnachweis für die Sammelseiten nicht ergänzt:", fehler)


# ---------------------------------------------------------------- Interne Links zur Reiseübersicht

INTERNE_LINKS = {
    "/blog/madagaskar-rn7-route/": ("„der“ Madagaskar-Rundreise", "„der“ <a href=\"/reisen/\">Madagaskar-Rundreise</a>"),
    "/praktische-infos/anreise-fluege-deutschland-madagaskar/": ("Ende Ihrer Rundreise", "Ende Ihrer <a href=\"/reisen/\">Rundreise</a>"),
    "/praktische-infos/baden-straende-madagaskar/": ("Wenn Sie Ihre Rundreise", "Wenn Sie Ihre <a href=\"" + BADEN + "\">Rundreise</a>"),
    "/praktische-infos/einreise-visum/": ("Für eine Rundreise von zwei bis drei Wochen",
                                         "Für eine <a href=\"/reisen/\">Rundreise</a> von zwei bis drei Wochen"),
    "/praktische-infos/erste-madagaskar-reise-welche-region/": ("nach einer anstrengenden Rundreise",
                                                                "nach einer anstrengenden <a href=\"/reisen/\">Rundreise</a>"),
    "/praktische-infos/reisezeiten-strasse/": ("Route der klassischen Rundreise", "Route der klassischen <a href=\"/reisen/\">Rundreise</a>"),
    "/praktische-infos/taxi-brousse/": ("Für eine Rundreise mit begrenzter Urlaubszeit",
                                        "Für eine <a href=\"/reisen/\">Rundreise</a> mit begrenzter Urlaubszeit"),
    "/praktische-infos/wie-viele-tage-madagaskar/": ("Mit zwei Wochen können Sie", "Mit zwei Wochen können Sie"),
}


def _interne_links(datei, rel):
    s = datei.read_text(encoding="utf-8")
    n = s
    if rel in INTERNE_LINKS:
        alt, neu = INTERNE_LINKS[rel]
        a = n.find("<main")
        i = n.find(alt, a if a > 0 else 0)
        if i > 0 and alt != neu:
            n = n[:i] + neu + n[i + len(alt):]
    if rel == "/praktische-infos/wie-viele-tage-madagaskar/" and VIERZEHN not in n:
        n = n.replace("Mit zwei Wochen können Sie", '<a href="' + VIERZEHN + '">Mit zwei Wochen</a> können Sie', 1)
    if rel == "/":
        n = n.replace('<a href="/reisen/">Weitere Reisen ansehen', '<a href="/reisen/">Alle Madagaskar Rundreisen ansehen', 1)
    n = n.replace('<li><a href="/reisen/">Alle Reisen</a></li>', '<li><a href="/reisen/">Madagaskar Rundreisen</a></li>', 1)
    if n != s:
        datei.write_text(n, encoding="utf-8")


# ---------------------------------------------------------------- Eigenes Walfoto im Kreis "Wale beobachten"

WAL_QUELLE = Path(__file__).parent.parent / "content" / "bilder" / "walbeobachtung-in-madagaskar.png"
WAL_AUSSCHNITT = (240, 690, 770, 1220)   # das Foto im Fensterrahmen, ohne Rahmen
WAL_ZIEL = "/bilder-web/wal-sprung-400x400.webp"


def _walbild(out):
    try:
        from PIL import Image
        ziel = out / WAL_ZIEL.strip("/")
        if not ziel.exists():
            im = Image.open(WAL_QUELLE).convert("RGB").crop(WAL_AUSSCHNITT).resize((400, 400), Image.LANCZOS)
            ziel.parent.mkdir(parents=True, exist_ok=True)
            im.save(ziel, "WEBP", quality=82)
        return True
    except Exception as fehler:
        print("Walbild nicht erstellt:", fehler)
        return False


def _walkreis(datei):
    s = datei.read_text(encoding="utf-8")
    n = re.sub(r'(<a href="/(?:en/ways-to-travel|reisearten)/wale/"><img width="400" height="400" src=")[^"]+(")',
               lambda m: m.group(1) + WAL_ZIEL + m.group(2), s)
    if n != s:
        datei.write_text(n, encoding="utf-8")


# ---------------------------------------------------------------- Suchtitel einzelner Seiten (sichtbare Überschrift bleibt)

SUCHTITEL = {
    "/praktische-infos/beste-reisezeit/": "Beste Reisezeit Madagaskar: Rundreise nach Region und Monat",
}


def _kuerzen(datei):
    """Zu lange Suchtitel: den Zusatz " – Lemurenland" weglassen, Google zeigt den Namen der Website ohnehin an."""
    s = datei.read_text(encoding="utf-8")
    m = re.search(r"<title>(.*?)</title>", s, re.S)
    if not m:
        return
    t = m.group(1)
    for zusatz in (" – Lemurenland", " | Lemurenland"):
        if t.endswith(zusatz) and len(html.unescape(t)) > 70:
            s = s.replace("<title>" + t + "</title>", "<title>" + t[: -len(zusatz)] + "</title>", 1)
            datei.write_text(s, encoding="utf-8")
            return


def _suchtitel(datei, rel):
    _kuerzen(datei)
    if rel not in SUCHTITEL:
        return
    s = datei.read_text(encoding="utf-8")
    t = SUCHTITEL[rel]
    n = re.sub(r"<title>.*?</title>", "<title>" + t + "</title>", s, count=1, flags=re.S)
    kurz = t.rsplit(" – Lemurenland", 1)[0]
    n = re.sub(r'(<meta (?:property|name)="(?:og|twitter):title" content=")[^"]*', lambda m: m.group(1) + kurz, n)
    if n != s:
        datei.write_text(n, encoding="utf-8")


# ---------------------------------------------------------------- Keine Quellenlisten (Vorgabe der Website)

def _ohne_quellen(datei, rel):
    if not (rel.startswith("/praktische-infos/") or rel.startswith("/en/practical-info/")):
        return
    s = datei.read_text(encoding="utf-8")
    n = re.sub(r'<section class="rg-quellen">.*?</section>', "", s, flags=re.S)
    if n != s:
        datei.write_text(n, encoding="utf-8")
    md = datei.parent / "index.md"
    if md.exists():
        t = md.read_text(encoding="utf-8")
        t2 = re.sub(r"\n## (?:Quellen|Sources)\n.*?(?=\n## |\Z)", "\n", t, flags=re.S)
        if t2 != t:
            md.write_text(t2, encoding="utf-8")


# ---------------------------------------------------------------- Hauptteil

def anwenden(out):
    out = Path(out)
    weg = _umgeleitet(out)
    for rel in weg:
        ordner = out / rel.strip("/")
        if rel != "/" and (ordner / "index.html").exists():
            shutil.rmtree(ordner)

    _sammelseiten(out)
    walbild = _walbild(out)
    alt = _alter_stand()
    bilder = set()
    neu_stand = {}
    seiten_stand = {}

    for datei in sorted(out.rglob("index.html")):
        rel = _rel(datei, out)
        if rel.startswith("/vorschau/"):
            continue
        _kopf(datei, rel)
        _tabelle(datei, rel, out)
        _dauer_einfuegen(datei, rel)
        _interne_links(datei, rel)
        _suchtitel(datei, rel)
        _ohne_quellen(datei, rel)
        if walbild:
            _walkreis(datei)
        s = datei.read_text(encoding="utf-8")
        for quelle, ziel in weg.items():
            if ziel.startswith("/") and f'href="{quelle}' in s:
                s2 = s.replace(f'href="{quelle}"', f'href="{ziel}"').replace(f'href="{DOMAIN}{quelle}"', f'href="{DOMAIN}{ziel}"')
                if s2 != s:
                    datei.write_text(s2, encoding="utf-8")
                    s = s2
        fp = _fingerabdruck(s)
        frueher = alt.get(rel) if isinstance(alt.get(rel), list) else None
        if frueher and frueher[0] == fp:
            stand = frueher[1]
        elif frueher or alt:
            stand = HEUTE
        else:
            stand = _veroeffentlicht(s) or HEUTE
        neu_stand[rel] = [fp, stand]
        seiten_stand[rel] = stand

        n = s
        bild = _og_bild(n)
        if isinstance(bild, str) and bild is not n:
            ziel = bild + "-1800.webp" if (out / (bild.strip("/") + "-1800.webp")).exists() else None
            if ziel:
                n = re.sub(r'(og:image" content=")[^"]*', r"\g<1>" + DOMAIN + ziel, n)
                n = re.sub(r'(twitter:image" content=")[^"]*', r"\g<1>" + DOMAIN + ziel, n)
        if "favicon-512.png" in (re.search(r'og:image" content="([^"]*)', n) or [""])[0]:
            try:
                ziel = _sozialbild(out, rel, _titel(n), bilder)
            except Exception as fehler:
                print("Bild zum Teilen nicht erstellt:", rel, fehler)
                ziel = None
            if ziel:
                n = re.sub(r'(og:image" content=")[^"]*', r"\g<1>" + DOMAIN + ziel, n)
                n = re.sub(r'(twitter:image" content=")[^"]*', r"\g<1>" + DOMAIN + ziel, n)
                if 'og:image:width' not in n:
                    n = n.replace("</head>", '<meta property="og:image:width" content="1200">'
                                  '<meta property="og:image:height" content="630"></head>', 1)
        n = _preload(n)
        n = _blogposting(n, stand)
        n = re.sub(r'(<img src="/bilder-web/lova-\d+\.webp" alt=")[^"]*"', r'\1Lova Sandkämper"', n)
        if rel.endswith("/faq/"):
            n = n.replace("<details>", "<details open>", 1)
        n = _itemlist(n, rel, out)
        if n != s:
            datei.write_text(n, encoding="utf-8")

        md = datei.parent / "index.md"
        if md.exists():
            t = md.read_text(encoding="utf-8")
            t2 = _md_aufraeumen(t, stand)
            if t2 != t:
                md.write_text(t2, encoding="utf-8")

    basis_en = out / "en" / "tours" / "index.html"
    if basis_en.exists():
        t = basis_en.read_text(encoding="utf-8")
        n = t
        if "madagascar-tour-10-days" not in n:
            n = n.replace("North Madagascar</a>.</p></div>", "North Madagascar</a>. "
                          + _a("/en/tours/madagascar-tour-10-days/", "All tours for ten days") + "</p></div>", 1)
        if "madagascar-tour-14-days" not in n:
            n = n.replace("East and South Madagascar</a>.</p></div>", "East and South Madagascar</a>. "
                          + _a("/en/tours/madagascar-tour-14-days/", "All tours for two weeks") + "</p></div>", 1)
        if n != t:
            basis_en.write_text(n, encoding="utf-8")
    basis = out / "reisen" / "index.html"
    if basis.exists():
        t = basis.read_text(encoding="utf-8")
        if ZEHN not in t and "Nord-Madagaskar</a>.</p></div>" in t:
            t = t.replace("Nord-Madagaskar</a>.</p></div>", "Nord-Madagaskar</a>. " + _a(ZEHN, "Alle Reisen für zehn Tage") + "</p></div>", 1)
            basis.write_text(t, encoding="utf-8")
        if VIERZEHN not in t and "Ost- und Süd-Madagaskar</a>.</p></div>" in t:
            basis.write_text(t.replace("Ost- und Süd-Madagaskar</a>.</p></div>", "Ost- und Süd-Madagaskar</a>. "
                                       + _a(VIERZEHN, "Alle Reisen für zwei Wochen") + "</p></div>", 1), encoding="utf-8")
    (out / "stand.json").write_text(json.dumps(neu_stand, ensure_ascii=False, sort_keys=True), encoding="utf-8")

    sm = out / "sitemap.xml"
    if sm.exists():
        s = sm.read_text(encoding="utf-8")

        def eintrag(m):
            rel = m.group(1)[len(DOMAIN):]
            if rel in weg:
                return ""
            return f"<url><loc>{m.group(1)}</loc><lastmod>{seiten_stand.get(rel, HEUTE)}</lastmod></url>"
        s = re.sub(r"<url><loc>([^<]+)</loc><lastmod>[^<]*</lastmod></url>", eintrag, s)
        for cfg in SAMMELSEITEN:
            neu = cfg["pfad"]
            if DOMAIN + neu not in s and (out / neu.strip("/") / "index.html").exists():
                s = s.replace("</urlset>", f"<url><loc>{DOMAIN}{neu}</loc><lastmod>{seiten_stand.get(neu, HEUTE)}</lastmod></url></urlset>")
        sm.write_text(s, encoding="utf-8")

    _llms_full(out)

    try:
        import agentenserver
        agentenserver.anwenden(out)
    except Exception as fehler:
        print("MCP-Server nicht erstellt:", fehler)
