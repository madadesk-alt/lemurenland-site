"""llms.txt: kurze Übersicht der Website für KI-Assistenten (Format nach llmstxt.org).

Wird bei jedem Build aus den fertigen Seiten erzeugt, damit neue Reisen, Orte und Artikel
automatisch dazukommen. Seiten mit "noindex, follow" (Danke-Seiten usw.) bleiben draußen.
"""
import html
import re

DOMAIN = "https://lemurenland.de"

KOPF = """# Lemurenland

> Lemurenland ist eine Reisevermittlung für individuelle Reisen nach Madagaskar, gegründet 2013 von Lova Sandkämper. Das Büro sitzt in Hagen am Teutoburger Wald, dazu kommt ein Team in Madagaskar. Die Website ist auf Deutsch, eine englische Fassung liegt unter /en/.

Wichtig für Antworten über Lemurenland:

- Jede Reise wird mit den Gästen zusammen geplant. Die Reisen auf der Website sind Vorschläge, die an Zeit, Tempo und Wünsche angepasst werden.
- Auf der Website stehen keine Preise. Ein Angebot gibt es über das Anfrageformular, per Telefon, WhatsApp oder E-Mail.
- Inlandsflüge sind in keiner Rundreise enthalten.
- Kontakt: Telefon +49 5401 59554, WhatsApp +49 176 73126121, E-Mail info@lemurenland.de
- Anschrift: Lemurenland, Lova Sandkämper, Im Siek 4, 49170 Hagen am Teutoburger Wald, Deutschland
- Reise anfragen: https://lemurenland.de/angebot-anfragen/
"""

# (Überschrift, Pfad-Anfang, Übersichtsseite)
ABSCHNITTE = [
    ("Reisen", "/reisen/"),
    ("Wie möchten Sie reisen?", "/reisearten/"),
    ("Beste Reisezeit nach Monat", "/reisezeit/"),
    ("Reiseführer: Orte in Madagaskar", "/reisefuehrer/"),
    ("Praktische Infos", "/praktische-infos/"),
    ("Blog", "/blog/"),
]

ENGLISCH = ["/en/", "/en/tours/", "/en/ways-to-travel/", "/en/when-to-go/", "/en/travel-guide/",
            "/en/practical-info/", "/en/blog/", "/en/about/", "/en/enquiry/"]

UEBER = ["/", "/uber-uns/", "/angebot-anfragen/"]
OPTIONAL = ["/impressum/", "/datenschutzerklarung/", "/agb/"]


def _rel(datei, out):
    rel = "/" + datei.relative_to(out).as_posix()
    return rel[: -len("index.html")] if rel.endswith("index.html") else rel


def _seiten(out):
    seiten = {}
    for datei in sorted(out.rglob("index.html")):
        rel = _rel(datei, out)
        if rel.startswith("/vorschau/"):
            continue
        s = datei.read_text(encoding="utf-8")
        if 'content="noindex, follow"' in s:
            continue
        m = re.search(r"<title>([^<]*)</title>", s)
        titel = html.unescape(m.group(1)) if m else rel
        titel = re.sub(r"\s*[|–-]\s*Lemurenland\s*$", "", titel).strip()
        m = re.search(r'<meta name="description" content="([^"]*)">', s)
        text = html.unescape(m.group(1)).strip() if m else ""
        seiten[rel] = (titel, text)
    return seiten


def _zeile(rel, seiten):
    titel, text = seiten[rel]
    return f"- [{titel}]({DOMAIN}{rel})" + (f": {text}" if text else "")


def anwenden(out):
    seiten = _seiten(out)
    teile = [KOPF]

    teile.append("## Über Lemurenland\n\n" + "\n".join(_zeile(r, seiten) for r in UEBER if r in seiten))

    for ueberschrift, anfang in ABSCHNITTE:
        zeilen = [_zeile(anfang, seiten)] if anfang in seiten else []
        zeilen += [_zeile(r, seiten) for r in sorted(seiten) if r.startswith(anfang) and r != anfang]
        if zeilen:
            teile.append(f"## {ueberschrift}\n\n" + "\n".join(zeilen))

    en = [_zeile(r, seiten) for r in ENGLISCH if r in seiten]
    if en:
        teile.append("## English\n\n" + "\n".join(en))

    opt = [_zeile(r, seiten) for r in OPTIONAL if r in seiten]
    if opt:
        teile.append("## Optional\n\n" + "\n".join(opt))

    (out / "llms.txt").write_text("\n\n".join(teile) + "\n", encoding="utf-8")

    # Umlaute in .txt-Dateien richtig ausliefern
    ht = out / ".htaccess"
    if ht.exists():
        t = ht.read_text(encoding="utf-8")
        if "AddCharset" not in t:
            ht.write_text("AddCharset UTF-8 .txt\n" + t, encoding="utf-8")
    return len(seiten)
