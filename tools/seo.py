"""Suchmaschinen und Teilen: Titel, Meta-Beschreibung, Open Graph, strukturierte Daten, Bildgrößen."""
import html
import json
import re

DOMAIN = "https://lemurenland.de"

TITEL = {
    "/": "Madagaskar-Reisen individuell geplant seit 2013 | Lemurenland",
    "/en/": "Madagascar tours, individually planned since 2013 | Lemurenland",
    "/uber-uns/": "Über uns: Lova Sandkämper und das Team von Lemurenland",
    "/en/about/": "About us: Lova Sandkämper and the Lemurenland team",
    "/reisen/": "Madagaskar Rundreise 2027: individuell und privat | Lemurenland",
    "/en/tours/": "Madagascar tours 2027: private and tailor-made | Lemurenland",
    "/reisearten/": "Reisearten: wie möchten Sie Madagaskar erleben? | Lemurenland",
    "/en/ways-to-travel/": "Ways to travel: how would you like to see Madagascar? | Lemurenland",
    "/angebot-anfragen/": "Madagaskar-Reise anfragen: persönliches Angebot | Lemurenland",
    "/en/enquiry/": "Plan your Madagascar trip: personal quote | Lemurenland",
    "/blog/": "Madagaskar-Blog: Regionen, Natur und Kultur | Lemurenland",
    "/en/blog/": "Madagascar blog: regions, nature and culture | Lemurenland",
    "/praktische-infos/": "Praktische Infos für Ihre Madagaskar-Reise | Lemurenland",
    "/en/practical-info/": "Practical info for your Madagascar trip | Lemurenland",
}

BESCHREIBUNG = {
    "/": "Lemurenland plant seit 2013 individuelle Rundreisen durch Madagaskar, mit eigenem Team vor Ort. Erzählen Sie uns von Ihrer Reise, wir planen sie mit Ihnen.",
    "/en/": "Since 2013 Lemurenland has planned individual tours of Madagascar with its own team on the island. Tell us about your trip and we will plan it with you.",
    "/uber-uns/": "Lova Sandkämper gründete Lemurenland 2013. Wer hinter der Reisevermittlung aus Hagen a. T. W. steht und wie wir Ihre Madagaskar-Reise planen.",
    "/en/about/": "Lova Sandkämper founded Lemurenland in 2013. Meet the people behind the agency and see how we plan your trip to Madagascar.",
    "/reisen/": "Madagaskar Rundreise von 4 bis 21 Tagen: Süden, Norden, Westen, Osten und Inseln. Mit privatem Fahrer, individuell an Ihre Zeit und Wünsche angepasst.",
    "/en/tours/": "Madagascar tours of 4 to 21 days: the south, north, west, east and the islands. With a private driver, tailored to your time and wishes.",
    "/reisearten/": "Zu zweit, mit Kindern, wandernd oder mit dem Zug: finden Sie die Art von Madagaskar-Reise, die zu Ihnen passt, und die Reisen dazu.",
    "/en/ways-to-travel/": "As a couple, with children, on foot or by train: find the kind of Madagascar trip that suits you and the itineraries that go with it.",
    "/angebot-anfragen/": "Beschreiben Sie Ihre Wunschreise nach Madagaskar. Wir melden uns persönlich mit einem Vorschlag. Telefon +49 5401 59554, auch per WhatsApp.",
    "/en/enquiry/": "Describe the Madagascar trip you have in mind and we will reply personally with a proposal. Phone +49 5401 59554, WhatsApp too.",
    "/blog/": "Berichte aus Madagaskar: Nationalparks, Regionen, Feste und Alltag, geschrieben von Menschen, die das Land seit Jahren bereisen.",
    "/en/blog/": "Stories from Madagascar: national parks, regions, festivals and daily life, written by people who have travelled the island for years.",
    "/impressum/": "Impressum der Reisevermittlung Lemurenland, Lova Sandkämper, Im Siek 4, 49170 Hagen a. T. W.",
}

KEIN_INDEX = ("/anfrage-danke/", "/en/thank-you/", "/404.html")

ORGANISATION = {
    "@context": "https://schema.org",
    "@type": "TravelAgency",
    "@id": DOMAIN + "/#lemurenland",
    "name": "Lemurenland",
    "url": DOMAIN + "/",
    "logo": DOMAIN + "/assets/favicon-512.png",
    "image": DOMAIN + "/assets/favicon-512.png",
    "telephone": "+49 5401 59554",
    "email": "info@lemurenland.de",
    "foundingDate": "2013",
    "founder": {"@type": "Person", "name": "Lova Sandkämper"},
    "address": {"@type": "PostalAddress", "streetAddress": "Im Siek 4", "postalCode": "49170",
                "addressLocality": "Hagen am Teutoburger Wald", "addressCountry": "DE"},
    "areaServed": {"@type": "Country", "name": "Madagaskar"},
    "sameAs": ["https://www.facebook.com/lemurenland.Madagaskar", "https://www.instagram.com/lemurenlandreise/"],
}


def _rel(datei, out):
    rel = "/" + datei.relative_to(out).as_posix()
    return rel[: -len("index.html")] if rel.endswith("index.html") else rel


def _text(fragment):
    t = re.sub(r"<[^>]+>", " ", fragment)
    return re.sub(r"\s+", " ", html.unescape(t)).strip()


def _kuerzen(t, n=155):
    if len(t) <= n:
        return t
    t = t[: n - 1]
    return t[: t.rfind(" ")].rstrip(",;:–-") + "…"


def _auto_beschreibung(s):
    m = re.search(r"<main[^>]*>(.*?)</main>", s, re.S)
    bereich = m.group(1) if m else s
    bereich = re.sub(r"<(style|script|nav|aside|figure)[^>]*>.*?</\1>", " ", bereich, flags=re.S)
    for p in re.findall(r"<p[^>]*>(.*?)</p>", bereich, re.S):
        t = _text(p)
        if len(t) >= 70:
            return _kuerzen(t)
    vor = re.search(r'<section class="[^"]*hero[^"]*".*?</section>', s, re.S)
    if vor:
        t = _text(re.sub(r"<h1.*?</h1>|<small.*?</small>|<p class=\"autor.*?</p>|<div class=\"autor.*?</div>", " ", vor.group(0), flags=re.S))
        if len(t) >= 40:
            return _kuerzen(t)
    return ""


def _attr(wert):
    return html.escape(wert, quote=True)


def _bildgroesse(out, src, cache):
    if src in cache:
        return cache[src]
    groesse = None
    if src.startswith("/") and not src.endswith(".svg"):
        pfad = out / src.split("?")[0].lstrip("/")
        if pfad.exists():
            try:
                from PIL import Image
                with Image.open(pfad) as im:
                    groesse = im.size
            except Exception:
                groesse = None
    cache[src] = groesse
    return groesse


def _bilder(s, out, cache):
    erstes = [True]

    def ersetzen(m):
        tag = m.group(0)
        src = re.search(r'\ssrc="([^"]+)"', tag)
        if src and " width=" not in tag and " height=" not in tag:
            g = _bildgroesse(out, src.group(1), cache)
            if g:
                tag = tag.replace("<img", f'<img width="{g[0]}" height="{g[1]}"', 1)
        if erstes[0] and "loading=" not in tag:
            erstes[0] = False
            if "fetchpriority" not in tag:
                tag = tag.replace("<img", '<img fetchpriority="high"', 1)
        return tag

    return re.sub(r"<img\b[^>]*>", ersetzen, s)


def _bild_fuer_teilen(s):
    for src in re.findall(r'<img\b[^>]*\ssrc="([^"]+)"', s):
        if src.startswith("/") and re.search(r"\.(webp|jpe?g|png)$", src) and "favicon" not in src:
            return DOMAIN + src
    return DOMAIN + "/assets/favicon-512.png"


def anwenden(out):
    cache = {}
    import reisetitel
    TITEL.update(reisetitel.titel())
    for datei in sorted(out.rglob("*.html")):
        rel = _rel(datei, out)
        if rel.startswith("/vorschau/"):
            continue
        s = reisetitel.alt_texte(datei.read_text(encoding="utf-8"))
        en = rel.startswith("/en/")
        kopf = []

        if rel in TITEL:
            s = re.sub(r"<title>[^<]*</title>", "<title>%s</title>" % html.escape(TITEL[rel]), s, count=1)
        titel = html.unescape(re.search(r"<title>([^<]*)</title>", s).group(1)) if "<title>" in s else "Lemurenland"

        m = re.search(r'<meta name="description" content="([^"]*)">', s)
        if m:
            beschreibung = html.unescape(m.group(1))
        else:
            beschreibung = BESCHREIBUNG.get(rel) or _auto_beschreibung(s)
            if beschreibung:
                kopf.append(f'<meta name="description" content="{_attr(beschreibung)}">')

        if rel in KEIN_INDEX:
            kopf.append('<meta name="robots" content="noindex, follow">')
        else:
            artikel = re.match(r"^/(en/)?(blog|praktische-infos|practical-info)/.+/$", rel)
            werte = [
                ("og:type", "article" if artikel else "website"),
                ("og:site_name", "Lemurenland"),
                ("og:locale", "en_GB" if en else "de_DE"),
                ("og:title", titel.split(" | ")[0].replace(" – Lemurenland", "")),
                ("og:description", beschreibung),
                ("og:url", DOMAIN + rel),
                ("og:image", _bild_fuer_teilen(s)),
            ]
            kopf += [f'<meta property="{k}" content="{_attr(v)}">' for k, v in werte if v]
            d = re.search(r'Blog</a> · (\d\d)\.(\d\d)\.(\d{4})', s)
            if d and artikel:
                iso = f"{d.group(3)}-{d.group(2)}-{d.group(1)}"
                kopf.append(f'<meta property="article:published_time" content="{iso}">')
                kopf.append('<script type="application/ld+json">%s</script>' % json.dumps({
                    "@context": "https://schema.org", "@type": "BlogPosting", "headline": titel.replace(" – Lemurenland", ""),
                    "datePublished": iso, "url": DOMAIN + rel, "image": _bild_fuer_teilen(s), "inLanguage": "en" if en else "de",
                    "publisher": {"@id": DOMAIN + "/#lemurenland"}}, ensure_ascii=False))
            kopf.append('<meta name="twitter:card" content="summary_large_image">')

        if rel in ("/", "/en/", "/impressum/"):
            kopf.append('<script type="application/ld+json">%s</script>' % json.dumps(ORGANISATION, ensure_ascii=False))
        if rel in ("/uber-uns/", "/en/about/"):
            daten = {"@context": "https://schema.org", "@type": "AboutPage", "url": DOMAIN + rel,
                     "name": titel, "inLanguage": "en" if en else "de",
                     "about": {k: v for k, v in ORGANISATION.items() if k != "@context"},
                     "mainEntity": {"@type": "Person", "name": "Lova Sandkämper",
                                    "jobTitle": "Founder" if en else "Gründerin",
                                    "image": DOMAIN + "/bilder-web/lova-900.webp",
                                    "worksFor": {"@id": DOMAIN + "/#lemurenland"}}}
            kopf.append('<script type="application/ld+json">%s</script>' % json.dumps(daten, ensure_ascii=False))

        kopf.append("<style>:where(img[width][height]){height:auto}</style>")
        s = _bilder(s, out, cache)
        s = s.replace("</head>", "".join(kopf) + "</head>", 1)
        datei.write_text(s, encoding="utf-8")


# Bestätigungsdatei für die Google Search Console (nach allen anderen Schritten, damit sie unverändert bleibt)
GOOGLE_DATEI = "google3c62939ce5443dee.html"
_anwenden_ohne_google = anwenden


def anwenden(out):
    _anwenden_ohne_google(out)
    import analytik
    analytik.anwenden(out)
    (out / GOOGLE_DATEI).write_text(f"google-site-verification: {GOOGLE_DATEI}", encoding="utf-8")


# llms.txt (Übersicht für KI-Assistenten), ganz am Ende aus den fertigen Seiten erzeugt
_anwenden_ohne_llms = anwenden


def anwenden(out):
    _anwenden_ohne_llms(out)
    import llms
    llms.anwenden(out)


# Angaben zur Agentur vervollständigen (für Suchmaschinen und KI-Assistenten)
ORGANISATION.update({
    "description": "Lemurenland plant seit 2013 individuelle Rundreisen durch Madagaskar, mit eigenem Team vor Ort.",
    "knowsLanguage": ["de", "en"],
    "knowsAbout": ["Madagaskar", "Rundreisen", "Lemuren", "Nationalparks in Madagaskar"],
    "contactPoint": {"@type": "ContactPoint", "contactType": "customer service", "telephone": "+49 5401 59554",
                     "email": "info@lemurenland.de", "availableLanguage": ["German", "English"],
                     "url": DOMAIN + "/angebot-anfragen/"},
})

# Hilfen für KI-Agenten (strukturierte Daten, Markdown, Content-Signal, Formular-Werkzeug)
_anwenden_ohne_agenten = anwenden


def anwenden(out):
    _anwenden_ohne_agenten(out)
    import agenten
    agenten.anwenden(out)


# Eigener Stil für einzelne wichtige Seiten (Botschaft: Rot, Inter, Rahmen)
_anwenden_ohne_hervorheben = anwenden


def anwenden(out):
    _anwenden_ohne_hervorheben(out)
    import hervorheben
    hervorheben.anwenden(out)


# Letzter Durchgang: Sitemap-Stand, Bilder zum Teilen, Autorin, Preload, llms-full.txt
_anwenden_ohne_pruefung = anwenden


def anwenden(out):
    _anwenden_ohne_pruefung(out)
    import pruefung
    pruefung.anwenden(out)
