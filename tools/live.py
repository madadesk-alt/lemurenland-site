"""Einstellungen für den Betrieb unter https://lemurenland.de.

Aktiv, sobald die Datei site/LIVE existiert. Vorher bleibt die Website für Suchmaschinen gesperrt.
"""
import re
from datetime import date
from pathlib import Path

DOMAIN = "https://lemurenland.de"
TOOLS = Path(__file__).resolve().parent


def ist_live(root):
    return (root / "site" / "LIVE").exists()


def seite_pfad(datei, out):
    rel = "/" + datei.relative_to(out).as_posix()
    return rel[: -len("index.html")] if rel.endswith("index.html") else rel


def live_umstellen(out, en_pfad, de_pfad):
    """noindex entfernen, canonical und hreflang setzen, Sitemap, robots.txt und .htaccess schreiben."""
    seiten = []
    for datei in sorted(out.rglob("*.html")):
        rel = seite_pfad(datei, out)
        if rel.startswith("/vorschau/"):
            continue
        text = datei.read_text(encoding="utf-8")
        text = re.sub(r'<meta name="robots" content="[^"]*">\s*', "", text)
        text = re.sub(r" – (Reiseseite|Reisevorschlag)</title>", " – Lemurenland</title>", text)
        if rel != "/404.html":
            if rel not in ("/anfrage-danke/", "/en/thank-you/"):
                seiten.append(rel)
            kopf = f'<link rel="canonical" href="{DOMAIN}{rel}">'
            if rel.startswith("/en/"):
                de, en = de_pfad(rel), rel
            else:
                de, en = rel, en_pfad(rel)
            if de and en and de != en and (out / de.strip("/") / "index.html").exists() and (out / en.strip("/") / "index.html").exists():
                kopf += (f'<link rel="alternate" hreflang="de" href="{DOMAIN}{de}">'
                         f'<link rel="alternate" hreflang="en" href="{DOMAIN}{en}">'
                         f'<link rel="alternate" hreflang="x-default" href="{DOMAIN}{de}">')
            text = text.replace("</head>", kopf + "</head>", 1)
        datei.write_text(text, encoding="utf-8")

    heute = date.today().isoformat()
    eintraege = "".join(f"<url><loc>{DOMAIN}{r}</loc><lastmod>{heute}</lastmod></url>" for r in seiten)
    (out / "sitemap.xml").write_text(
        '<?xml version="1.0" encoding="UTF-8"?>\n<urlset xmlns="http://www.sitemaps.org/schemas/sitemap/0.9">'
        + eintraege + "</urlset>\n", encoding="utf-8")
    (out / "robots.txt").write_text(f"User-agent: *\nAllow: /\n\nSitemap: {DOMAIN}/sitemap.xml\n", encoding="utf-8")

    datei = TOOLS / "weiterleitungen.htaccess"
    regeln = datei.read_text(encoding="utf-8") if datei.exists() else ""
    regeln = regeln.replace("<IfModule mod_rewrite.c>\nRewriteEngine On\n", "").replace("</IfModule>", "")
    (out / ".htaccess").write_text(
        "Options -Indexes\nErrorDocument 404 /404.html\n"
        "<IfModule mod_rewrite.c>\nRewriteEngine On\n"
        "# www. und neu. auf lemurenland.de umleiten (HTTPS erzwingt Hostinger)\n"
        "RewriteCond %{HTTP_HOST} ^(www|neu)\\.lemurenland\\.de$ [NC]\n"
        "RewriteRule ^(.*)$ https://lemurenland.de/$1 [R=301,L,NE]\n"
        "# Alte WordPress-Adressen gibt es nicht mehr (410)\n"
        "RewriteRule ^(wp-admin|wp-login\\.php|wp-includes|wp-json|xmlrpc\\.php)(/.*)?$ - [G,L]\n"
        + regeln + "</IfModule>\n"
        "<IfModule mod_headers.c>\n"
        "<FilesMatch \"\\.(webp|jpg|jpeg|png|woff2|css|svg|mp4)$\">\nHeader set Cache-Control \"public, max-age=2592000\"\n</FilesMatch>\n"
        "</IfModule>\n", encoding="utf-8")
    # Der alte Ordner von neu.lemurenland.de leitet auf die Hauptadresse um
    (out / "neu").mkdir(exist_ok=True)
    (out / "neu" / ".htaccess").write_text(
        "RewriteEngine On\nRewriteRule ^(.*)$ https://lemurenland.de/$1 [R=301,L,NE]\n", encoding="utf-8")
    return len(seiten)
