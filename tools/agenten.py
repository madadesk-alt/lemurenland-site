"""Hilfen für KI-Assistenten und Agenten (läuft ganz am Ende des Builds, nach seo.anwenden).

- strukturierte Daten für Reisen (TouristTrip), Orte (TouristDestination), Ratgeber (Article)
  und eine Brotkrumen-Navigation (BreadcrumbList)
- Markdown-Fassung jeder Seite (index.md), ausgeliefert bei "Accept: text/markdown"
- Content-Signal in robots.txt
- das Anfrageformular als Werkzeug für Agenten im Browser (WebMCP, deklarativ)
- Fußzeile: Link "Kontakt" / "Contact", dazu /kontakt/ und /en/contact/ als Umleitung
"""
import html
import json
import re

DOMAIN = "https://lemurenland.de"
ORG = {"@id": DOMAIN + "/#lemurenland"}

CONTENT_SIGNAL = "Content-Signal: search=yes, ai-input=yes, ai-train=yes"

# (Pfad-Anfang, Typ, Brotkrumen-Name)
BEREICHE = [
    ("/reisen/", "TouristTrip", "Reisen"),
    ("/en/tours/", "TouristTrip", "Tours"),
    ("/reisefuehrer/", "TouristDestination", "Reiseführer"),
    ("/en/travel-guide/", "TouristDestination", "Travel guide"),
    ("/praktische-infos/", "Article", "Praktische Infos"),
    ("/en/practical-info/", "Article", "Practical info"),
    ("/blog/", None, "Blog"),
    ("/en/blog/", None, "Blog"),
]


def _rel(datei, out):
    rel = "/" + datei.relative_to(out).as_posix()
    return rel[: -len("index.html")] if rel.endswith("index.html") else rel


def _meta(s, name):
    m = re.search(r'<meta (?:name|property)="%s" content="([^"]*)"' % re.escape(name), s)
    return html.unescape(m.group(1)) if m else ""


def _titel(s):
    t = _meta(s, "og:title")
    if not t:
        m = re.search(r"<title>([^<]*)</title>", s)
        t = html.unescape(m.group(1)) if m else ""
    return re.sub(r"\s*[|–]\s*Lemurenland\s*$", "", t).strip()


def _ld(daten):
    return '<script type="application/ld+json">%s</script>' % json.dumps(daten, ensure_ascii=False)


def _schema(s, rel):
    en = rel.startswith("/en/")
    for anfang, typ, name in BEREICHE:
        if not rel.startswith(anfang) or rel == anfang:
            continue
        titel, text, bild = _titel(s), _meta(s, "description"), _meta(s, "og:image")
        start = "/en/" if en else "/"
        krumen = {"@context": "https://schema.org", "@type": "BreadcrumbList", "itemListElement": [
            {"@type": "ListItem", "position": 1, "name": "Lemurenland", "item": DOMAIN + start},
            {"@type": "ListItem", "position": 2, "name": name, "item": DOMAIN + anfang},
            {"@type": "ListItem", "position": 3, "name": titel, "item": DOMAIN + rel}]}
        teile = [_ld(krumen)]
        if typ and rel.rstrip("/").count("/") == anfang.rstrip("/").count("/") + 1 and not rel.endswith("/faq/"):
            d = {"@context": "https://schema.org", "@type": typ, "name": titel, "url": DOMAIN + rel,
                 "inLanguage": "en" if en else "de"}
            if text:
                d["description"] = text
            if bild:
                d["image"] = bild
            if typ == "TouristTrip":
                d["provider"] = ORG
                d["touristType"] = "Individualreisende" if not en else "Independent travellers"
                d["itinerary"] = {"@type": "Place", "name": "Madagaskar" if not en else "Madagascar"}
            elif typ == "TouristDestination":
                d["containedInPlace"] = {"@type": "Country", "name": "Madagaskar" if not en else "Madagascar"}
            else:
                d["headline"] = titel
                d["publisher"] = ORG
                d["author"] = ORG
            teile.append(_ld(d))
        return "".join(teile)
    return ""


def _markdownify_laden():
    """markdownify bei Bedarf nachinstallieren (der Build-Server hat es nicht vorinstalliert)."""
    try:
        import markdownify  # noqa: F401
        return True
    except Exception:
        pass
    import subprocess
    import sys
    try:
        subprocess.run([sys.executable, "-m", "pip", "install", "-q", "markdownify"], check=True, timeout=180)
        import markdownify  # noqa: F401
        return True
    except Exception:
        return False


def _markdown(s, rel):
    try:
        from markdownify import markdownify
    except Exception:
        return None
    a = s.find("</header>")
    b = s.find("<footer")
    teil = s[a + 9 if a >= 0 else 0: b if b > 0 else len(s)]
    teil = re.sub(r"<(script|style|form|svg|noscript)\b.*?</\1>", "", teil, flags=re.S | re.I)
    md = markdownify(teil, heading_style="ATX", strip=["img"])
    md = re.sub(r"\]\(/", "](" + DOMAIN + "/", md)
    md = re.sub(r"\n{3,}", "\n\n", md).strip()
    titel = _titel(s)
    md = re.sub(r"^# " + re.escape(titel) + r"\s*$", "", md, count=1, flags=re.M).strip()
    kopf = f"# {titel}\n\n"
    text = _meta(s, "description")
    if text:
        kopf += f"> {text}\n\n"
    kopf += f"Quelle: {DOMAIN}{rel}\n\n"
    return kopf + md + "\n"


FORMULAR = {
    False: ('toolname="reise_anfragen" tooldescription="Eine unverbindliche Anfrage für eine individuelle '
            'Madagaskar-Reise an Lemurenland senden: Reisezeitraum, Personen, Wünsche und Kontaktdaten. '
            'Lemurenland antwortet persönlich per E-Mail."'),
    True: ('toolname="request_trip" tooldescription="Send a no-obligation enquiry for an individually planned '
           'Madagascar trip to Lemurenland: travel dates, number of travellers, wishes and contact details. '
           'Lemurenland replies personally by email."'),
}

KONTAKT = {
    False: ('<a href="/impressum/">', '<a href="/angebot-anfragen/">Kontakt</a><a href="/impressum/">'),
    True: ('<a href="/impressum/">Legal notice', '<a href="/en/enquiry/">Contact</a><a href="/impressum/">Legal notice'),
}

HTACCESS_MD = (
    "# Markdown-Fassung für Agenten (Accept: text/markdown)\n"
    "RewriteCond %{HTTP:Accept} text/markdown [NC]\n"
    "RewriteCond %{REQUEST_URI} /$\n"
    "RewriteCond %{DOCUMENT_ROOT}%{REQUEST_URI}index.md -f\n"
    "RewriteRule ^ %{REQUEST_URI}index.md [L]\n"
    "RewriteRule ^kontakt/?$ /angebot-anfragen/ [R=301,L]\n"
    "RewriteRule ^en/contact/?$ /en/enquiry/ [R=301,L]\n"
)


def anwenden(out):
    zahl_md = 0
    _markdownify_laden()
    for datei in sorted(out.rglob("index.html")):
        rel = _rel(datei, out)
        if rel.startswith("/vorschau/"):
            continue
        s = datei.read_text(encoding="utf-8")
        en = rel.startswith("/en/")
        neu = s

        # strukturierte Daten
        zusatz = _schema(neu, rel)

        # Markdown-Fassung (nicht für Seiten, die nicht in Suchmaschinen sollen)
        if 'content="noindex' not in neu:
            md = _markdown(neu, rel)
            if md:
                (datei.parent / "index.md").write_text(md, encoding="utf-8")
                zusatz += f'<link rel="alternate" type="text/markdown" href="{DOMAIN}{rel}index.md">'
                zahl_md += 1
        if zusatz:
            neu = neu.replace("</head>", zusatz + "</head>", 1)

        # Anfrageformular als Werkzeug
        if rel in ("/angebot-anfragen/", "/en/enquiry/"):
            neu = neu.replace('<form class="anf-form" ', '<form class="anf-form" %s ' % FORMULAR[en], 1)

        # Kontakt-Link in der Fußzeile
        alt, ersatz = KONTAKT[en]
        marke = '<div class="unten">'
        i = neu.find(marke)
        if i >= 0:
            j = neu.find("</nav>", i)
            if j > i and ">Kontakt</a>" not in neu[i:j] and ">Contact</a>" not in neu[i:j]:
                neu = neu[:i] + neu[i:j].replace(alt, ersatz, 1) + neu[j:]

        if neu != s:
            datei.write_text(neu, encoding="utf-8")

    # robots.txt: Content-Signal
    robots = out / "robots.txt"
    if robots.exists():
        r = robots.read_text(encoding="utf-8")
        if "Content-Signal" not in r and "User-agent: *" in r:
            r = r.replace("User-agent: *\n", "User-agent: *\n" + CONTENT_SIGNAL + "\n", 1)
            robots.write_text(r, encoding="utf-8")

    # .htaccess: Markdown für Agenten, Kontakt-Umleitungen
    ht = out / ".htaccess"
    if ht.exists():
        t = ht.read_text(encoding="utf-8")
        if "index.md" not in t and "RewriteEngine On\n" in t:
            t = t.replace("RewriteEngine On\n", "RewriteEngine On\n" + HTACCESS_MD, 1)
            t = 'AddType "text/markdown; charset=utf-8" .md\n' + t
            t += "<IfModule mod_headers.c>\n<FilesMatch \"\\.md$\">\nHeader set Vary Accept\n</FilesMatch>\n</IfModule>\n"
            ht.write_text(t, encoding="utf-8")
    return zahl_md
