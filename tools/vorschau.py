"""Versteckte Testseite /vorschau/ (nicht verlinkt, nicht indexiert)."""
import shutil


def schreiben(root, out):
    quelle = root / "site" / "vorschau" / "index.html"
    if not quelle.exists():
        return
    ziel = out / "vorschau"
    ziel.mkdir(exist_ok=True)
    shutil.copy(quelle, ziel / "index.html")
    (ziel / ".htaccess").write_text('Header set X-Robots-Tag "noindex, nofollow"\n', encoding="utf-8")
