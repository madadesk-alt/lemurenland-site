"""Eigener Stil für einzelne wichtige Seiten (läuft ganz am Ende des Builds).

Die Seite zur Deutschen Botschaft bekommt Rot statt Orange, die Schrift Inter und einen Rahmen
um den Text, damit sie sich klar von den übrigen Ratgeberseiten abhebt.
"""
import re
import urllib.request

SEITEN = ["praktische-infos/deutsche-botschaft-antananarivo/",
          "en/practical-info/deutsche-botschaft-antananarivo/"]

ROT = {"#E47B02": "#C8102E", "#A85A00": "#9B0D23", "#A35400": "#9B0D23", "#B85F00": "#9B0D23",
       "#F5A142": "#E8475A", "rgb(228, 123, 2)": "rgb(200, 16, 46)", "rgba(228,123,2": "rgba(200,16,46"}

INTER = ["inter-latin-400-normal.woff2", "inter-latin-600-normal.woff2", "inter-latin-700-normal.woff2"]

CSS = """<style>
@font-face{font-family:'Inter';font-style:normal;font-weight:400;font-display:swap;src:url(/assets/fonts/inter-latin-400-normal.woff2) format('woff2')}
@font-face{font-family:'Inter';font-style:normal;font-weight:600;font-display:swap;src:url(/assets/fonts/inter-latin-600-normal.woff2) format('woff2')}
@font-face{font-family:'Inter';font-style:normal;font-weight:700;font-display:swap;src:url(/assets/fonts/inter-latin-700-normal.woff2) format('woff2')}
.artikel-hero h1,.artikel-hero p,.rg-pillen a,.artikel.text,.artikel.text h2,.artikel.text p,.artikel.text li,.rg-cta,.rg-cta h2,.rg-weitere,.rg-weitere h2{font-family:'Inter',system-ui,-apple-system,'Segoe UI',sans-serif;letter-spacing:0}
.artikel.text{border:2px solid #C8102E;border-radius:6px;padding:28px 32px;background:#fff;margin-top:24px}
.artikel.text h2{color:#C8102E}
.artikel.text strong{color:#C8102E}
@media (max-width:600px){.artikel.text{padding:20px 18px}}
</style>"""


def _rot(text):
    for alt, neu in ROT.items():
        text = re.sub(re.escape(alt), neu, text, flags=re.I)
    return text


def anwenden(out):
    css = out / "assets" / "seite.css"
    if css.exists():
        (out / "assets" / "seite-rot.css").write_text(_rot(css.read_text(encoding="utf-8")), encoding="utf-8")
    schriften = out / "assets" / "fonts"
    schriften.mkdir(parents=True, exist_ok=True)
    for datei in INTER:
        ziel = schriften / datei
        if ziel.exists():
            continue
        try:
            daten = urllib.request.urlopen(f"https://cdn.jsdelivr.net/npm/@fontsource/inter/files/{datei}", timeout=60).read()
            if daten[:4] == b"wOF2":
                ziel.write_bytes(daten)
        except Exception:
            pass
    for rel in SEITEN:
        datei = out / rel / "index.html"
        if not datei.exists():
            continue
        s = _rot(datei.read_text(encoding="utf-8"))
        s = re.sub(r'(/assets/)seite\.css', r'\1seite-rot.css', s)
        s = s.replace("</head>", CSS + "</head>", 1)
        datei.write_text(s, encoding="utf-8")
