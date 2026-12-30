"""Reiseführer (eine Seite pro Ort) und Reisezeit (eine Seite pro Monat), auf Deutsch und Englisch.

Texte: content/reisefuehrer/orte-de.json, orte-en.json, monate.json; Klimawerte aus content/reisezeit.json.
Wird aus ratgeber.seiten() aufgerufen; verlinken() läuft am Ende von feinschliff.anwenden().
"""
import html
import json
import re

ORT = "/reisefuehrer/"
MONAT = "/reisezeit/"
EN = [(ORT, "/en/travel-guide/"), (MONAT, "/en/when-to-go/")]
REGIONEN = {"de": ["Hochland", "Osten", "Westen", "Süden", "Norden"],
            "en": ["Highlands", "East", "West", "South", "North"]}

T = {
    "de": dict(fuehrer="Reiseführer", reisezeit="Reisezeit", lead_idx="Die Orte, die wir auf unseren Reisen besuchen, mit dem, was Sie dort erleben, wie lange Sie bleiben sollten und wann die beste Zeit ist.",
               titel_idx="Reiseführer Madagaskar: Orte, Nationalparks und Regionen",
               desc_idx="Reiseführer Madagaskar: Andasibe, Isalo, Morondava, Tsingy, Nosy Be und weitere Orte. Was Sie erleben, wie lange Sie bleiben und wann Sie reisen.",
               h1_idx="Reiseführer Madagaskar", reisen_hier="Reisen, die hierher führen", weitere="Weitere Orte",
               mehr="Mehr lesen", foto="Foto", via="über Wikimedia Commons",
               cta_t="Diesen Ort in Ihre Reise einbauen?", cta="Erzählen Sie uns, was Sie sehen möchten. Wir planen die Route mit Ihnen.", cta_b="Reise anfragen",
               monat_h1_idx="Reisezeit Madagaskar: jeder Monat im Überblick",
               monat_desc_idx="Reisezeit Madagaskar Monat für Monat: Wetter, Regen, Wale, Lemuren und welche Regionen sich wann lohnen.",
               monat_lead_idx="Madagaskar ist groß, und das Wetter unterscheidet sich stark zwischen Hochland, Ostküste, Westen und Süden. Hier finden Sie für jeden Monat, was Sie erwartet und wohin es sich lohnt.",
               wetter="Das Wetter im", wohin="Wohin im", besonders="Was den {m} besonders macht", passend="Reisen, die im {m} gut passen",
               klima="Mittelwerte", tag="Tag", nacht="Nacht", regen="Regen im Monat", ort="Ort",
               wertung={"g": "gut", "e": "mit Einschränkungen", "s": "schwierig"}, region="Region", einschaetzung="Unsere Einschätzung",
               empfehlung="Gut geeignet für", alle_monate="Alle Monate", zum_fuehrer="Zum Reiseführer", zur_reisezeit="Reisezeit Monat für Monat",
               orte_reise="Orte auf dieser Reise", cta_monat="Sie möchten im {m} reisen?", monate_link="Jeden Monat im Detail ansehen"),
    "en": dict(fuehrer="Travel guide", reisezeit="When to go", lead_idx="The places we visit on our tours: what you experience there, how long to stay and the best time to go.",
               titel_idx="Madagascar travel guide: places, national parks and regions",
               desc_idx="Madagascar travel guide: Andasibe, Isalo, Morondava, the Tsingy, Nosy Be and more. What to experience, how long to stay and when to go.",
               h1_idx="Madagascar travel guide", reisen_hier="Tours that come here", weitere="More places",
               mehr="Read more", foto="Photo", via="via Wikimedia Commons",
               cta_t="Want this place in your trip?", cta="Tell us what you would like to see. We plan the route with you.", cta_b="Plan your trip",
               monat_h1_idx="When to go to Madagascar: month by month",
               monat_desc_idx="When to visit Madagascar, month by month: weather, rain, whales, lemurs and which regions are worth it when.",
               monat_lead_idx="Madagascar is big, and the weather differs a lot between the highlands, the east coast, the west and the south. For every month you will find what to expect and where it is worth going.",
               wetter="The weather in", wohin="Where to go in", besonders="What makes {m} special", passend="Tours that suit {m}",
               klima="Averages", tag="Day", nacht="Night", regen="Rain in the month", ort="Place",
               wertung={"g": "good", "e": "with limits", "s": "difficult"}, region="Region", einschaetzung="Our assessment",
               empfehlung="Well suited for", alle_monate="All months", zum_fuehrer="Travel guide", zur_reisezeit="When to go, month by month",
               orte_reise="Places on this tour", cta_monat="Travelling in {m}?", monate_link="See every month in detail"),
}

CSS = """<style>
.rf-lead{font-size:19px;line-height:1.6;color:#1F2933;margin:0 0 28px}
.rf-fakten{list-style:none;margin:34px 0 0;padding:20px 22px;background:#F3F4F7;border-left:3px solid #E47B02;display:grid;gap:10px}
.rf-fakten li{display:flex;flex-wrap:wrap;gap:4px 14px}.rf-fakten span{min-width:9em;color:#52606D;font-size:15px}.rf-fakten b{font-weight:600}
.rf-nachweis{font-size:13px;color:#52606D;margin-top:30px}
.rf-raster{list-style:none;margin:0;padding:0;display:grid;grid-template-columns:repeat(auto-fill,minmax(250px,1fr));gap:22px}
.rf-raster a{display:flex;flex-direction:column;height:100%;background:#fff;border:1px solid #E4E7EB;border-radius:3px;overflow:hidden;color:#1F2933;text-decoration:none;transition:border-color .15s,box-shadow .15s}
.rf-raster a:hover{border-color:#E47B02;box-shadow:0 6px 18px rgba(31,41,51,.08)}
.rf-raster img{width:100%;aspect-ratio:3/2;object-fit:cover;display:block}
.rf-raster b{display:block;font-size:19px;line-height:1.3;padding:16px 18px 6px}
.rf-raster span{display:block;color:#52606D;font-size:15px;line-height:1.5;padding:0 18px 18px}
.rf-raster small{display:block;padding:16px 18px 0;color:#E47B02;font-weight:700;font-size:13px;letter-spacing:.06em;text-transform:uppercase}
.rf-raster small+b{padding-top:6px}
.rf-gruppe{margin:44px 0 0}.rf-gruppe>h2{font-size:24px;margin:0 0 18px;padding-bottom:8px;border-bottom:2px solid #E47B02;display:inline-block}
.rf-intro{max-width:46em;font-size:18px;color:#3E4C59;margin:0 0 10px}
.rf-tabelle{width:100%;border-collapse:collapse;margin:8px 0 6px;font-size:16px}
.rf-tabelle th,.rf-tabelle td{text-align:left;padding:10px 12px;border-bottom:1px solid #E4E7EB}
.rf-tabelle th{font-size:14px;color:#52606D;font-weight:600}
.rf-w{display:inline-block;padding:3px 10px;border-radius:999px;font-size:14px;font-weight:600}
.rf-w-g{background:#E3F1E6;color:#1E5B2B}.rf-w-e{background:#FDF0DC;color:#7A4A00}.rf-w-s{background:#F6E1DE;color:#7B2318}
.rf-klein{font-size:13px;color:#52606D;margin:4px 0 0}
.rf-nav{display:flex;flex-wrap:wrap;gap:12px 24px;justify-content:space-between;margin:44px 0 0;padding-top:18px;border-top:1px solid #E4E7EB}
.rf-nav a{color:#1F2933;font-weight:700;text-decoration:none}.rf-nav a:hover{color:#E47B02}
.rf-cta{margin:46px 0 60px;padding:26px 28px;background:#1F2933;color:#F3F4F7;border-radius:3px;display:flex;flex-wrap:wrap;gap:18px;align-items:center;justify-content:space-between}
.rf-cta h2{margin:0 0 6px;color:#fff;font-size:22px}.rf-cta p{margin:0;max-width:34em}
.rf-cta a{background:#E47B02;color:#1F2933;padding:14px 24px;border-radius:3px;text-decoration:none;font-weight:700;text-transform:uppercase;letter-spacing:.08em;font-size:14px}
.rf-weitere{margin:46px 0 0}.rf-weitere h2{font-size:22px}
.rf-orte{padding:34px 0 40px;background:#F3F4F7}.rf-orte h2{font-size:22px;margin:0 0 14px}
.rf-orte ul{list-style:none;margin:0;padding:0;display:flex;flex-wrap:wrap;gap:10px}
.rf-orte a{display:inline-block;padding:8px 14px;background:#fff;border:1px solid #E4E7EB;border-radius:999px;color:#1F2933;text-decoration:none;font-weight:600}
.rf-orte a:hover{border-color:#E47B02;color:#E47B02}
.rf-pillen{display:flex;flex-wrap:wrap;gap:8px;margin:26px 0 8px;padding:4px 0 10px}
@media(max-width:700px){.rf-pillen{flex-wrap:nowrap;overflow-x:auto;scrollbar-width:thin;-webkit-overflow-scrolling:touch;margin-right:-20px;padding-right:20px}}
.rf-pillen a{flex:0 0 auto;padding:8px 14px;border:1px solid #CBD2D9;border-radius:999px;background:#fff;color:#1F2933;text-decoration:none;font-weight:600;font-size:15px;white-space:nowrap;transition:border-color .15s,color .15s,background .15s}
.rf-pillen a:hover{border-color:#E47B02;color:#E47B02}.rf-pillen a.aktiv{background:#1F2933;border-color:#1F2933;color:#fff}.rf-pillen a.extra{border-style:dashed}
.rf-gruppe{scroll-margin-top:24px}
.rz-mehr{margin:18px 0 0}.rz-mehr a{font-weight:700;color:#E47B02}
main.w>h1:first-child{margin-top:56px}
</style>
"""


def _b():
    import __main__
    return __main__


def pfade_registrieren():
    b = _b()
    pfade = getattr(b, "EN_PFADE", None)
    if pfade is None:
        return
    for p in EN:
        if p not in pfade:
            pfade.insert(0, p)


def _laden(content):
    ordner = content / "reisefuehrer"
    if not ordner.exists():
        return None
    lies = lambda n: json.loads((ordner / n).read_text(encoding="utf-8"))
    orte, orte_en = lies("orte-de.json"), lies("orte-en.json")
    # Weitere Orte in orte-de-2.json, orte-de-3.json ... (eine Datei pro Paket, damit keine zu groß wird)
    # Ein Eintrag mit bekanntem Slug ersetzt den bisherigen (Überarbeitung), neue Slugs kommen dazu.
    for datei in sorted(ordner.glob("orte-de-*.json")):
        for o in json.loads(datei.read_text(encoding="utf-8")):
            stelle = next((i for i, x in enumerate(orte) if x["slug"] == o["slug"]), None)
            if stelle is None:
                orte.append(o)
            else:
                orte[stelle] = o
    for datei in sorted(ordner.glob("orte-en-*.json")):
        orte_en.update(json.loads(datei.read_text(encoding="utf-8")))
    return dict(orte=orte, orte_en=orte_en, monate=lies("monate.json"),
                klima=json.loads((content / "reisezeit.json").read_text(encoding="utf-8")))


def _e(x):
    return html.escape(x, quote=True)


def _karten(slugs):
    b = _b()
    karten = [b.reise_karte(s) for s in slugs if s in getattr(b, "REISE_INFO", {})]
    return "".join(karten)


def _nachweis(bild, sp):
    name = bild.rsplit("/", 1)[-1]
    if not name.startswith("frei-"):
        return ""
    try:
        import daten
        titel, autor, lizenz = daten.FREIE_BILDER[name]
    except Exception:
        return ""
    return f'<p class="rf-nachweis">{T[sp]["foto"]}: {_e(autor)} ({_e(lizenz)}), {T[sp]["via"]}.</p>'


def _cta(sp, titel=None):
    t = T[sp]
    return (f'<aside class="rf-cta"><div><h2>{titel or t["cta_t"]}</h2><p>{t["cta"]}</p></div>'
            f'<a href="/angebot-anfragen/">{t["cta_b"]}</a></aside>')


def _mit_beschreibung(s, text):
    return s.replace("</title>", f'</title>\n<meta name="description" content="{_e(text)}">', 1)


def _ort_text(o, daten, sp):
    if sp == "de":
        return o
    x = dict(o)
    x.update(daten["orte_en"][o["slug"]])
    return x


EXTRA = {"de": [("Praktische Infos", "/praktische-infos/"), ("FAQ", "/praktische-infos/faq/")],
         "en": [("Practical info", "/praktische-infos/"), ("FAQ", "/praktische-infos/faq/")]}


def _anker(k):
    k = k.lower().replace("ä", "ae").replace("ö", "oe").replace("ü", "ue").replace("ß", "ss")
    return re.sub(r"[^a-z0-9]+", "-", k).strip("-")


def _pillen(eintraege, sp, label, extras=None):
    teile = [f'<a href="{z}"{" class=\"aktiv\"" if akt else ""}>{_e(n)}</a>' for n, z, akt in eintraege]
    teile += [f'<a class="extra" href="{z}">{_e(n)}</a>' for n, z in (EXTRA[sp] if extras is None else extras)]
    return f'<nav class="rf-pillen" aria-label="{_e(label)}">{"".join(teile)}</nav>'


def _region_pillen(daten, sp, aktiv=None, auf_index=False):
    vorhanden = {o["region"] for o in daten["orte"]}
    e = [(r, (f"#{_anker(r)}" if auf_index else f"{ORT}#{_anker(r)}"), r_de == aktiv)
         for r_de, r in zip(REGIONEN["de"], REGIONEN[sp]) if r_de in vorhanden]
    e.append((T[sp]["reisezeit"], MONAT, False))
    return _pillen(e, sp, T[sp]["fuehrer"])


def _monat_pillen(daten, sp, aktiv=None):
    m = daten["monate"]
    namen = [k["name"] for k in daten["klima"]["monate"]] if sp == "de" else m["name_en"]
    e = [(n[:3] if sp == "en" else k["kurz"], f'{MONAT}{slug}/', i == aktiv)
         for i, (n, slug, k) in enumerate(zip(namen, m["slugs"], daten["klima"]["monate"]))]
    e.append((T[sp]["fuehrer"], ORT, False))
    return _pillen(e, sp, T[sp]["reisezeit"], EXTRA[sp][:1])


def _ort_karte(o, sp):
    b = _b()
    return (f'<li><a href="{ORT}{o["slug"]}/"><img src="{b.web_bild(o["bild"], 600, 400)}" alt="{_e(o["bild_alt"])}" loading="lazy">'
            f'<b>{_e(o["name"])}</b><span>{_e(o["kurz"])}</span></a></li>')


def _ort_seiten(seite, daten, sp):
    b = _b()
    t = T[sp]
    out = {}
    orte = [_ort_text(o, daten, sp) for o in daten["orte"]]
    for o in orte:
        abschnitte = "".join(f"<h2>{_e(h)}</h2>" + "".join(f"<p>{_e(p)}</p>" for p in tx.split("\n\n")) for h, tx in o["abschnitte"])
        fakten = "".join(f"<li><span>{_e(k)}</span><b>{_e(v)}</b></li>" for k, v in o["fakten"])
        reisen = _karten(o["reisen"])
        passend = f'<aside class="passend"><h2>{t["reisen_hier"]}</h2><div>{reisen}</div></aside>' if reisen else ""
        gleiche = [x for x in orte if x is not o and x["region"] == o["region"]]
        andere = [x for x in orte if x is not o and x not in gleiche]
        weitere = "".join(_ort_karte(x, sp) for x in (gleiche + andere)[:3])
        vor = (CSS + f'<section class="artikel-hero"><img src="{b.web_bild(o["bild"], 1800)}" alt="{_e(o["bild_alt"])}">'
               f'<div class="w"><p><a href="{ORT}">{t["fuehrer"]}</a> · {_e(o["region"])}</p><h1>{_e(o["titel"])}</h1></div></section>')
        roh = next(x for x in daten["orte"] if x["slug"] == o["slug"])
        inhalt = (_region_pillen(daten, sp, roh["region"]) + f'<article class="artikel text"><p class="rf-lead">{_e(o["lead"])}</p>{abschnitte}'
                  f'<ul class="rf-fakten">{fakten}</ul>{_nachweis(o["bild"], sp)}</article>{passend}'
                  f'<section class="rf-weitere"><h2>{t["weitere"]}</h2><ul class="rf-raster">{weitere}</ul></section>'
                  f'<p class="rz-mehr"><a href="{MONAT}">{t["zur_reisezeit"]}</a></p>{_cta(sp)}')
        out[f'{ORT}{o["slug"]}/'] = _mit_beschreibung(seite(o["titel"], inhalt, vor=vor), o["description"])

    gruppen = ""
    for de_region, region in zip(REGIONEN["de"], REGIONEN[sp]):
        teil = [x for x, roh in zip(orte, daten["orte"]) if roh["region"] == de_region]
        if teil:
            gruppen += (f'<section class="rf-gruppe" id="{_anker(region)}"><h2>{_e(region)}</h2>'
                        f'<ul class="rf-raster">{"".join(_ort_karte(x, sp) for x in teil)}</ul></section>')
    inhalt = (CSS + f'<h1 style="margin-top:56px">{t["h1_idx"]}</h1><p class="rf-intro">{t["lead_idx"]}</p>{_region_pillen(daten, sp, auf_index=True)}{gruppen}'
              f'<p class="rz-mehr"><a href="{MONAT}">{t["zur_reisezeit"]}</a></p>{_cta(sp)}')
    out[ORT] = _mit_beschreibung(seite(t["titel_idx"], inhalt), t["desc_idx"])
    return out


ORTE_WETTER = [("Antananarivo", -18.91, 47.54), ("Toamasina", -18.15, 49.40), ("Morondava", -20.28, 44.28),
               ("Nosy Be", -13.33, 48.26), ("Tuléar", -23.35, 43.67), ("Diego Suarez", -12.28, 49.29)]
WETTER_T = {
    "de": dict(titel="Aktuelles Wetter in Madagaskar", zeit="Ortszeit", laden="Aktuelle Werte werden geladen …",
               fehler="Die aktuellen Werte konnten gerade nicht geladen werden.", quelle="Aktuelle Werte, alle 15 Minuten neu. Wetterdaten: Open-Meteo.com (CC BY 4.0)",
               codes=["Klar", "Überwiegend klar", "Teilweise bewölkt", "Bewölkt", "Nebel", "Nieselregen", "Regen", "Regenschauer", "Gewitter"]),
    "en": dict(titel="Current weather in Madagascar", zeit="Local time", laden="Loading current conditions …",
               fehler="Current conditions could not be loaded right now.", quelle="Current values, refreshed every 15 minutes. Weather data: Open-Meteo.com (CC BY 4.0)",
               codes=["Clear", "Mostly clear", "Partly cloudy", "Cloudy", "Fog", "Drizzle", "Rain", "Showers", "Thunderstorm"]),
}
WETTER_CSS = """<style>
.rf-wetter{margin:30px 0 10px;padding:22px 24px;background:#1F2933;color:#F3F4F7;border-radius:3px}
.rf-wetter-kopf{display:flex;flex-wrap:wrap;justify-content:space-between;align-items:baseline;gap:6px 18px;margin:0 0 16px}
.rf-wetter h2{margin:0;color:#fff;font-size:22px}.rf-wetter-zeit{color:#CBD2D9;font-size:15px}
.rf-wetter ul{list-style:none;margin:0;padding:0;display:grid;grid-template-columns:repeat(6,1fr);gap:12px}
@media(max-width:900px){.rf-wetter ul{grid-template-columns:repeat(3,1fr)}}
@media(max-width:560px){.rf-wetter ul{grid-template-columns:repeat(2,1fr)}}
.rf-wetter li{background:rgba(255,255,255,.06);border-radius:3px;padding:12px 14px}
.rf-wetter b{display:block;font-size:15px;font-weight:600;color:#CBD2D9}
.rf-wetter strong{display:block;font-size:30px;line-height:1.2;color:#fff;font-weight:700}
.rf-wetter span{font-size:14px;color:#CBD2D9}
.rf-wetter small{display:block;margin-top:12px;font-size:12px;color:#9AA5B1}
.rf-wetter li{display:grid;grid-template-columns:auto 1fr;grid-template-areas:'o o' 'i t' 's s';column-gap:8px;align-items:center}
.rf-wetter li b{grid-area:o;white-space:nowrap}.rf-wetter li strong{grid-area:t;white-space:nowrap;font-size:26px}.rf-wetter li span{grid-area:s}
.rf-wetter li svg{grid-area:i;width:40px;height:40px;margin-top:6px}
@media(max-width:560px){.rf-wetter li strong{font-size:24px}.rf-wetter li svg{width:36px;height:36px}}
</style>"""


def _wetter(sp):
    w = WETTER_T[sp]
    orte = json.dumps([o[0] for o in ORTE_WETTER], ensure_ascii=False)
    lat = ",".join(str(o[1]) for o in ORTE_WETTER)
    lon = ",".join(str(o[2]) for o in ORTE_WETTER)
    url = ("https://api.open-meteo.com/v1/forecast?latitude=" + lat + "&longitude=" + lon
           + "&current=temperature_2m,weather_code,is_day&timezone=Indian%2FAntananarivo")
    codes = json.dumps(w["codes"], ensure_ascii=False)
    loc = "de-DE" if sp == "de" else "en-GB"
    return (WETTER_CSS + f'<section class="rf-wetter" aria-live="polite"><div class="rf-wetter-kopf"><h2>{w["titel"]}</h2>'
            f'<span class="rf-wetter-zeit"></span></div><ul><li><span>{w["laden"]}</span></li></ul><small>{w["quelle"]}</small></section>'
            "<script>(function(){var box=document.querySelector('.rf-wetter');if(!box)return;"
            f"var orte={orte},codes={codes};"
            "var SO='<circle cx=\\'24\\' cy=\\'24\\' r=\\'9\\' fill=\\'#F7B500\\'/><g stroke=\\'#F7B500\\' stroke-width=\\'3\\' stroke-linecap=\\'round\\'><path d=\\'M24 6v5M24 37v5M6 24h5M37 24h5M11.3 11.3l3.5 3.5M33.2 33.2l3.5 3.5M11.3 36.7l3.5-3.5M33.2 14.8l3.5-3.5\\'/></g>',"
"MO='<path d=\\'M30 8a14 14 0 1 0 10 24A16 16 0 0 1 30 8z\\' fill=\\'#E4E7EB\\'/>',"
"WO='<path d=\\'M15 38h20a8 8 0 0 0 0-16 11 11 0 0 0-21-2 9 9 0 0 0 1 18z\\' fill=\\'#CBD2D9\\'/>',"
"WD='<path d=\\'M15 38h20a8 8 0 0 0 0-16 11 11 0 0 0-21-2 9 9 0 0 0 1 18z\\' fill=\\'#9AA5B1\\'/>',"
"KL='<g transform=\\'translate(10 -4) scale(.7)\\'>';"
"function regen(n){var r='',x=[16,24,32];for(var i=0;i<n;i++)r+='<path d=\\'M'+x[i]+' 41l-3 6\\' stroke=\\'#4FA3E0\\' stroke-width=\\'3\\' stroke-linecap=\\'round\\'/>';return r;}"
"function icon(c,tag){var s=tag?SO:MO,g;"
"if(c===0)g=s;else if(c===1||c===2)g=KL+s+'</g>'+'<g transform=\\'translate(0 4)\\'>'+WO+'</g>';"
"else if(c===3)g=WO;else if(c===45||c===48)g=WO+'<path d=\\'M10 42h28M14 47h20\\' stroke=\\'#9AA5B1\\' stroke-width=\\'3\\' stroke-linecap=\\'round\\'/>';"
"else if(c>=51&&c<=57)g='<g transform=\\'translate(0 -4)\\'>'+WO+'</g>'+regen(2);"
"else if(c>=95)g='<g transform=\\'translate(0 -4)\\'>'+WD+'</g><path d=\\'M25 34l-5 8h5l-3 8 9-11h-6l3-5z\\' fill=\\'#F7B500\\'/>';"
"else if(c>=61)g='<g transform=\\'translate(0 -4)\\'>'+WD+'</g>'+regen(3);else g=WO;"
"return '<svg viewBox=\\'0 0 48 52\\' aria-hidden=\\'true\\'>'+g+'</svg>';}"
"function art(c){if(c===0)return codes[0];if(c===1)return codes[1];if(c===2)return codes[2];if(c===3)return codes[3];"
            "if(c===45||c===48)return codes[4];if(c>=51&&c<=57)return codes[5];if(c>=61&&c<=67)return codes[6];"
            "if(c>=80&&c<=82)return codes[7];if(c>=95)return codes[8];return codes[3];}"
            "function uhr(){try{box.querySelector('.rf-wetter-zeit').textContent="
            f"'{w['zeit']}: '+new Date().toLocaleTimeString('{loc}',{{timeZone:'Indian/Antananarivo',hour:'2-digit',minute:'2-digit'}});}}catch(e){{}}}}"
            "uhr();setInterval(uhr,30000);"
            f"fetch('{url}').then(function(r){{if(!r.ok)throw 0;return r.json();}}).then(function(d){{"
            "if(!Array.isArray(d))d=[d];var h='';d.forEach(function(x,i){var c=x.current||{};"
            "h+='<li><b>'+orte[i]+'</b><strong>'+Math.round(c.temperature_2m)+' °C</strong><span>'+art(c.weather_code)+'</span>'+icon(c.weather_code,c.is_day!==0)+'</li>';});"
            "box.querySelector('ul').innerHTML=h;})"
            f".catch(function(){{box.querySelector('ul').innerHTML='<li><span>{w['fehler']}</span></li>';}});}})();</script>")


def _monat_seiten(seite, daten, sp):
    t = T[sp]
    m = daten["monate"]
    klima = daten["klima"]
    out = {}
    namen = [k["name"] for k in klima["monate"]] if sp == "de" else m["name_en"]
    for i, (slug, extra, k) in enumerate(zip(m["slugs"], m["monate"], klima["monate"])):
        x = extra[sp]
        name = namen[i]
        saison = k["saison"] if sp == "de" else m["saison_en"].get(k["saison"], k["saison"])
        text = k["text"] if sp == "de" else x["text"]
        gut = k["gut"] if sp == "de" else x["gut"]
        zeilen = "".join(f'<tr><td>{_e(o)}</td><td>{w[0]} °C</td><td>{w[1]} °C</td><td>{w[2]} mm</td></tr>'
                         for o, w in zip(klima["orte_klein"], k["werte"]))
        tabelle = (f'<table class="rf-tabelle"><thead><tr><th>{t["ort"]}</th><th>{t["tag"]}</th><th>{t["nacht"]}</th>'
                   f'<th>{t["regen"]}</th></tr></thead><tbody>{zeilen}</tbody></table>'
                   f'<p class="rf-klein">{t["klima"]} 1991–2020</p>')
        wertung = "".join(f'<tr><td>{_e(r)}</td><td><span class="rf-w rf-w-{c}">{t["wertung"][c]}</span></td></tr>'
                          for r, c in zip(m["regionen"][sp], extra["wertung"]))
        reisen = _karten(extra["reisen"])
        passend = f'<aside class="passend"><h2>{t["passend"].format(m=name)}</h2><div>{reisen}</div></aside>' if reisen else ""
        vorher, nachher = (i - 1) % 12, (i + 1) % 12
        nav = (f'<nav class="rf-nav"><a href="{MONAT}{m["slugs"][vorher]}/">← {namen[vorher]}</a>'
               f'<a href="{MONAT}">{t["alle_monate"]}</a><a href="{ORT}">{t["zum_fuehrer"]}</a>'
               f'<a href="{MONAT}{m["slugs"][nachher]}/">{namen[nachher]} →</a></nav>')
        vor = (CSS + f'<section class="artikel-hero ohne"><div class="w"><p><a href="{MONAT}">{t["reisezeit"]}</a> · {_e(saison)}</p>'
               f'<h1>{_e(x["titel"])}</h1></div></section>')
        inhalt = (f'<article class="artikel text"><p class="rf-lead">{_e(text[0])}</p>'
                  f'<h2>{t["wetter"]} {_e(name)}</h2><p>{_e(text[1])}</p>{tabelle}'
                  f'<h2>{t["wohin"]} {_e(name)}?</h2><table class="rf-tabelle"><thead><tr><th>{t["region"]}</th><th>{t["einschaetzung"]}</th></tr></thead>'
                  f'<tbody>{wertung}</tbody></table>'
                  f'<h2>{_e(t["besonders"].format(m=name))}</h2><p>{_e(x["besonders"])}</p>'
                  f'<ul class="rf-fakten"><li><span>{t["empfehlung"]}</span><b>{_e(gut)}</b></li></ul></article>'
                  f'{passend}{nav}{_cta(sp, t["cta_monat"].format(m=name))}')
        out[f"{MONAT}{slug}/"] = _mit_beschreibung(seite(x["titel"], inhalt, vor=vor), x["description"])

    karten = "".join(
        f'<li><a href="{MONAT}{slug}/"><small>{_e(k["saison"] if sp == "de" else m["saison_en"].get(k["saison"], k["saison"]))}</small>'
        f'<b>{_e(namen[i])}</b><span>{_e(k["gut"] if sp == "de" else extra["en"]["gut"])}</span></a></li>'
        for i, (slug, k, extra) in enumerate(zip(m["slugs"], klima["monate"], m["monate"])))
    inhalt = (CSS + f'<h1 style="margin-top:56px">{t["monat_h1_idx"]}</h1><p class="rf-intro">{t["monat_lead_idx"]}</p>{_wetter(sp)}'
              f'<ul class="rf-raster" style="margin-top:34px">{karten}</ul>'
              f'<p class="rz-mehr"><a href="{ORT}">{t["zum_fuehrer"]}</a></p>{_cta(sp)}')
    out[MONAT] = _mit_beschreibung(seite(t["monat_h1_idx"], inhalt), t["monat_desc_idx"])
    return out


def seiten(content, seite, en=False):
    pfade_registrieren()
    daten = _laden(content)
    if not daten:
        return {}
    sp = "en" if en else "de"
    out = _ort_seiten(seite, daten, sp)
    out.update(_monat_seiten(seite, daten, sp))
    return out


def verlinken(out):
    """Orte auf den Reiseseiten verlinken, Reisezeit-Link auf der Startseite und im Menü."""
    content = out.parent / "content"
    daten = _laden(content)
    if not daten:
        return
    namen_en = daten["orte_en"]
    pro_reise = {}
    for o in daten["orte"]:
        for r in o["reisen"]:
            pro_reise.setdefault(r, []).append(o)
    for sp, tours, ort, monat, start in (("de", "/reisen/", ORT, MONAT, "/"),
                                         ("en", "/en/tours/", EN[0][1], EN[1][1], "/en/")):
        t = T[sp]
        for slug, orte in pro_reise.items():
            datei = out / tours.strip("/") / slug / "index.html"
            if not datei.exists():
                continue
            s = datei.read_text(encoding="utf-8")
            if "rf-orte" in s:
                continue
            links = "".join(f'<li><a href="{ort}{o["slug"]}/">{_e(o["name"] if sp == "de" else namen_en[o["slug"]]["name"])}</a></li>' for o in orte)
            block = f'<section class="rf-orte"><div class="w"><h2>{t["orte_reise"]}</h2><ul>{links}</ul></div></section>'
            s = s.replace("<footer", block + "<footer", 1).replace("</head>", CSS + "</head>", 1)
            datei.write_text(s, encoding="utf-8")
        datei = out / start.strip("/") / "index.html" if start != "/" else out / "index.html"
        if datei.exists():
            s = datei.read_text(encoding="utf-8")
            if "rz-mehr" not in s:
                s2 = re.sub(r'(<section id="reisezeit"[^>]*>\s*<h2[^>]*>.*?</h2>)',
                            lambda m_: m_.group(1) + f'<p class="rz-mehr"><a href="{monat}">{t["monate_link"]}</a></p>', s, count=1, flags=re.S)
                if s2 != s:
                    datei.write_text(s2.replace("</head>", CSS + "</head>", 1), encoding="utf-8")
    # Menüpunkt Reisezeit auf die eigene Seite zeigen lassen
    for datei in out.rglob("*.html"):
        s = datei.read_text(encoding="utf-8")
        neu = s.replace('href="/#reisezeit"', f'href="{MONAT}"').replace('href="/en/#reisezeit"', f'href="{EN[1][1]}"')
        # Im Kopfmenü steht der Reiseführer statt der Reisezeit
        weiss = ' style="color:#FFFFFF;text-decoration:none"'
        for a, b in ((f'<a href="{MONAT}">Reisezeit</a><a href="/uber-uns/">', f'<a href="{ORT}">Reiseführer</a><a href="/uber-uns/">'),
                     (f'<a href="#reisezeit"{weiss}>Reisezeit</a>', f'<a href="{ORT}"{weiss}>Reiseführer</a>'),
                     (f'<a href="{EN[1][1]}">When to go</a><a href="/en/about/">', f'<a href="{EN[0][1]}">Travel guide</a><a href="/en/about/">'),
                     (f'<a href="#reisezeit"{weiss}>When to go</a>', f'<a href="{EN[0][1]}"{weiss}>Travel guide</a>')):
            neu = neu.replace(a, b)
        if neu != s:
            datei.write_text(neu, encoding="utf-8")
