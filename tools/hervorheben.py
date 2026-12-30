"""Schrift Inter für die angeheftete Karte in den Praktischen Infos (läuft am Ende des Builds).

Die Seiten selbst behalten den normalen Stil der Website. Nur die angeheftete Karte
(Rahmen, Rot, Inter) wird in ratgeber.py gestaltet; hier wird die Schrift dafür bereitgestellt.
"""
import urllib.request

INTER = ["inter-latin-400-normal.woff2", "inter-latin-700-normal.woff2"]


def anwenden(out):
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


# Bildnachweise ergänzen: Jede Seite, die ein freies Foto zeigt, nennt Urheber und Lizenz.
# (Startseite, Reisearten und Karten in Listen hatten bisher keinen Nachweis.)
import html as _html
import re as _re
import urllib.parse as _up


def _nachweise(out):
    from daten import FREIE_BILDER
    for datei in out.rglob("index.html"):
        s = datei.read_text(encoding="utf-8")
        namen = sorted(set(m + ".jpg" for m in _re.findall(r"(frei-[a-z0-9-]+?)(?:-gross|-klein|-pola\d+|-\d+(?:x\d+)?)?\.(?:jpg|webp)", s)))
        fehlen = []
        for n in namen:
            if n not in FREIE_BILDER:
                continue
            titel, autor, lizenz = FREIE_BILDER[n]
            if f"{_html.escape(autor)} ({lizenz})" in s or f"{autor} ({lizenz})" in s:
                continue
            link = "https://commons.wikimedia.org/wiki/File:" + _up.quote(titel.replace(" ", "_"))
            eintrag = f'<a href="{link}" rel="noopener">{_html.escape(autor)}</a> ({lizenz})'
            if eintrag not in fehlen:
                fehlen.append(eintrag)
        if not fehlen or "<footer" not in s:
            continue
        en = "/en/" in "/" + datei.relative_to(out).as_posix()
        schon = "Wikimedia Commons" in s
        wort = ("More photos" if schon else "Photos") if en else ("Weitere Fotos" if schon else "Fotos")
        ueber = "via" if en else "über"
        zeile = (f'<p class="foto-nachweis" style="max-width:1120px;margin:0 auto;padding:18px 32px;font-size:13px;color:#52606D">'
                 f'{wort}: {", ".join(fehlen)}, {ueber} Wikimedia Commons.</p>')
        datei.write_text(s.replace("<footer", zeile + "<footer", 1), encoding="utf-8")


_anwenden_schrift = anwenden


def anwenden(out):
    _anwenden_schrift(out)
    _nachweise(out)
