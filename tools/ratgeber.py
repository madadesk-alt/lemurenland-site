"""Praktische Infos (Ratgeber): 20 Ratgeber auf Deutsch (content/ratgeber) und Englisch (content/en/ratgeber)."""
import html
import re

PFAD = "/praktische-infos/"
STAND = {"de": "Stand: Dezember 2026", "en": "Updated December 2026"}

TEXT = {
    "de": dict(titel="Praktische Infos", lesen="Ratgeber lesen", weitere="Weitere Ratgeber", quellen="Quellen",
               intro="Antworten auf die Fragen, die uns Reisende vor einer Madagaskar-Reise am häufigsten stellen: "
                     "Visum, Gesundheit, Geld, Straßen, Sicherheit und der Umgang mit den Menschen vor Ort. "
                     "Wir haben jede Zahl bei mindestens zwei Quellen geprüft.",
               cta_t="Noch Fragen?", cta="Schreiben Sie uns, was Sie vorhaben. Wir antworten persönlich und planen Ihre Reise mit Ihnen.",
               cta_b="Reise anfragen",
               reihenfolge=["Vor der Reise", "Gesundheit und Sicherheit", "Geld und Kosten", "Unterwegs", "Vor Ort"]),
    "en": dict(titel="Practical info", lesen="Read the guide", weitere="More practical guides", quellen="Sources",
               intro="Answers to the questions travellers ask us most often before a trip to Madagascar: "
                     "visas, health, money, roads, safety and how to get on with people on the ground. "
                     "We checked every figure against at least two sources.",
               cta_t="Any questions?", cta="Tell us what you have in mind. We reply personally and plan your trip with you.",
               cta_b="Plan your trip",
               reihenfolge=["Before you go", "Health and safety", "Money and costs", "Getting around", "On the ground"]),
}

CSS = """<style>
.rg-intro{max-width:46em;font-size:18px;color:#3E4C59;margin:0 0 10px}
.rg-gruppe{margin:46px 0 0}
.rg-gruppe>h2{font-size:24px;margin:0 0 18px;padding-bottom:8px;border-bottom:2px solid #E47B02;display:inline-block}
.rg-liste{list-style:none;margin:0;padding:0;display:grid;grid-template-columns:repeat(auto-fill,minmax(280px,1fr));gap:20px}
.rg-liste a{display:flex;flex-direction:column;gap:8px;height:100%;padding:22px 22px 20px;border:1px solid #E4E7EB;border-radius:3px;background:#fff;color:#1F2933;text-decoration:none;transition:border-color .15s,box-shadow .15s}
.rg-liste a:hover{border-color:#E47B02;box-shadow:0 6px 18px rgba(31,41,51,.08)}
.rg-liste b{font-size:19px;line-height:1.3}
.rg-liste span{color:#52606D;font-size:15px;line-height:1.5}
.rg-liste em{margin-top:auto;font-style:normal;font-weight:700;color:#E47B02;font-size:14px}
.rg-lead{font-size:19px;line-height:1.6;color:#1F2933;margin:0 0 28px}
.rg-quellen{margin-top:44px;padding-top:18px;border-top:1px solid #E4E7EB;font-size:14px;color:#52606D}
.rg-quellen h2{font-size:16px;margin:0 0 10px}
.rg-quellen ul{padding-left:18px;margin:0}.rg-quellen li{margin:4px 0}
.rg-quellen a{color:#52606D}
.rg-cta{margin:46px 0 40px;padding:26px 28px;background:#1F2933;color:#F3F4F7;border-radius:3px;display:flex;flex-wrap:wrap;gap:18px;align-items:center;justify-content:space-between}
.rg-cta h2{margin:0 0 6px;color:#fff;font-size:22px}.rg-cta p{margin:0;max-width:34em}
.rg-cta a{background:#E47B02;color:#1F2933;padding:14px 24px;border-radius:3px;text-decoration:none;font-weight:700;text-transform:uppercase;letter-spacing:.08em;font-size:14px}
.rg-weitere{margin:40px 0 72px}.rg-weitere h2{font-size:22px}
main.w>h1:first-child{margin-top:56px}
.rg-pillen{display:flex;flex-wrap:wrap;gap:8px;margin:26px 0 8px;padding:4px 0 10px}
@media(max-width:700px){.rg-pillen{flex-wrap:nowrap;overflow-x:auto;scrollbar-width:thin;-webkit-overflow-scrolling:touch;margin-right:-20px;padding-right:20px}}
.rg-pillen a{flex:0 0 auto;padding:8px 14px;border:1px solid #CBD2D9;border-radius:999px;background:#fff;color:#1F2933;text-decoration:none;font-weight:600;font-size:15px;white-space:nowrap;transition:border-color .15s,color .15s,background .15s}
.rg-pillen a:hover{border-color:#E47B02;color:#E47B02}
.rg-pillen a.aktiv{background:#1F2933;border-color:#1F2933;color:#fff}
.rg-pillen a.extra{border-style:dashed}
.rg-gruppe{scroll-margin-top:24px}
</style>
"""


def _laden(content, front_matter, en):
    ordner = content / "en" / "ratgeber" if en else content / "ratgeber"
    artikel = []
    for f in sorted(ordner.glob("*.md")):
        meta, text = front_matter(f)
        meta["_text"] = text
        artikel.append(meta)
    return sorted(artikel, key=lambda a: a.get("order", 99))


PIN = {"de": "Angeheftet", "en": "Pinned"}
PIN_CSS = ("<style>@font-face{font-family:'Inter';font-weight:400;font-display:swap;src:url(/assets/fonts/inter-latin-400-normal.woff2) format('woff2')}"
           "@font-face{font-family:'Inter';font-weight:700;font-display:swap;src:url(/assets/fonts/inter-latin-700-normal.woff2) format('woff2')}"
           ".rg-pin>h2{border-bottom-color:#C8102E}.rg-pin .rg-liste a{border:2px solid #C8102E;"
           "font-family:'Inter',system-ui,-apple-system,'Segoe UI',sans-serif}"
           ".rg-pin .rg-liste a:hover{border-color:#9B0D23}.rg-pin .rg-liste em{color:#C8102E}</style>")


def _karte(a):
    return (f'<li><a href="{PFAD}{a["slug"]}/"><b>{html.escape(a["title"])}</b>'
            f'<span>{html.escape(a.get("summary", ""))}</span><em>{{lesen}}</em></a></li>')


def _anker(k):
    k = k.lower().replace("ä", "ae").replace("ö", "oe").replace("ü", "ue").replace("ß", "ss")
    return re.sub(r"[^a-z0-9]+", "-", k).strip("-")


EXTRA = {"de": [("FAQ", PFAD + "faq/"), ("Reiseführer", "/reisefuehrer/"), ("Reisezeit", "/reisezeit/")],
         "en": [("FAQ", PFAD + "faq/"), ("Travel guide", "/reisefuehrer/"), ("When to go", "/reisezeit/")]}


def _pillen(t, sp, aktiv=None, auf_index=False):
    teile = []
    for k in t["reihenfolge"]:
        ziel = f"#{_anker(k)}" if auf_index else f"{PFAD}#{_anker(k)}"
        teile.append(f'<a href="{ziel}"{" class=\"aktiv\"" if k == aktiv else ""}>{html.escape(k)}</a>')
    for name, ziel in EXTRA[sp]:
        teile.append(f'<a class="extra" href="{ziel}">{html.escape(name)}</a>')
    return f'<nav class="rg-pillen" aria-label="{t["titel"]}">{"".join(teile)}</nav>'


def seiten(content, seite, md, front_matter, en=False):
    sp = "en" if en else "de"
    t = TEXT[sp]
    artikel = _laden(content, front_matter, en)
    if not artikel:
        return {}
    out = {}
    karte = lambda a: _karte(a).replace("{lesen}", t["lesen"])
    cta = (f'<aside class="rg-cta"><div><h2>{t["cta_t"]}</h2><p>{t["cta"]}</p></div>'
           f'<a href="/angebot-anfragen/">{t["cta_b"]}</a></aside>')

    for a in artikel:
        text = a["_text"]
        if "## Quellen" in text or "## Sources" in text:
            haupt, quellen = re.split(r"^## (?:Quellen|Sources)\s*$", text, maxsplit=1, flags=re.M)
        else:
            haupt, quellen = text, ""
        punkte = [re.sub(r"\[([^\]]+)\]\([^)]*\)", r"\1", z.strip()[2:].strip()) for z in quellen.splitlines() if z.strip().startswith(("- ", "* "))][:3]
        quellen_html = (f'<section class="rg-quellen"><h2>{t["quellen"]}</h2><ul>{"".join("<li>%s</li>" % html.escape(x) for x in punkte)}</ul></section>' if punkte else "")
        gleiche = [x for x in artikel if x is not a and x.get("kategorie") == a.get("kategorie")]
        andere = [x for x in artikel if x is not a and x not in gleiche]
        weitere = (gleiche + andere)[:3]
        vor = (f'<section class="artikel-hero ohne"><div class="w"><p><a href="{PFAD}">{t["titel"]}</a> · '
               f'{html.escape(a.get("kategorie", ""))} · {STAND[sp]}</p><h1>{html.escape(a["title"])}</h1></div></section>')
        inhalt = (CSS + _pillen(t, sp, a.get("kategorie")) + f'<article class="artikel text"><p class="rg-lead">{html.escape(a.get("summary", ""))}</p>'
                  f'{md(haupt)}{quellen_html}</article>{cta}'
                  f'<section class="rg-weitere"><h2>{t["weitere"]}</h2><ul class="rg-liste">{"".join(karte(x) for x in weitere)}</ul></section>')
        s = seite(a["title"], inhalt, vor=vor)
        beschreibung = html.escape(a.get("description", ""), quote=True)
        s = s.replace("</title>", f'</title>\n<meta name="description" content="{beschreibung}">', 1)
        out[f"{PFAD}{a['slug']}/"] = s

    gruppen = ""
    angeheftet = [a for a in artikel if a.get("pin")]
    if angeheftet:
        gruppen += (f'<section class="rg-gruppe rg-pin"><h2>{PIN[sp]}</h2><ul class="rg-liste">'
                    f'{"".join(karte(a) for a in angeheftet)}</ul></section>')
    for k in t["reihenfolge"]:
        teil = [a for a in artikel if a.get("kategorie") == k and not a.get("pin")]
        if teil:
            gruppen += f'<section class="rg-gruppe" id="{_anker(k)}"><h2>{html.escape(k)}</h2><ul class="rg-liste">{"".join(karte(a) for a in teil)}</ul></section>'
    s = seite(t["titel"], CSS + PIN_CSS + f'<h1 style="margin-top:56px">{t["titel"]}</h1><p class="rg-intro">{t["intro"]}</p>{_pillen(t, sp, auf_index=True)}{gruppen}{cta}')
    s = s.replace("</title>", f'</title>\n<meta name="description" content="{html.escape(t["intro"][:150], quote=True)}">', 1)
    out[PFAD] = s
    import faq
    out[PFAD + "faq/"] = faq.seite_html(seite, en)
    import reisefuehrer
    out.update(reisefuehrer.seiten(content, seite, en))
    return out
