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
