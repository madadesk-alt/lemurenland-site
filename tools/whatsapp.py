"""WhatsApp-Nummer überall neben die Telefonnummer setzen."""
import re

NR = "+49 176 73126121"
LINK = "https://wa.me/4917673126121"
TEL = '<a href="tel:+49540159554">+49 5401 59554</a>'
ICON = ('<svg width="38" height="38" viewBox="0 0 32 32" aria-hidden="true"><circle cx="16" cy="16" r="16" fill="#25D366"/>'
        '<path fill="none" stroke="#fff" stroke-width="1.8" stroke-linejoin="round" d="M10.6 22.4l.9-3.1a7 7 0 1 1 2.6 2.4z"/>'
        '<path fill="#fff" d="M13.4 12.6c.3-.3.7-.3.9 0l.8 1.4c.1.3 0 .6-.2.8l-.4.4c.4 1 1.2 1.8 2.2 2.2l.4-.4c.2-.2.5-.3.8-.2l1.4.8c.3.2.3.6 0 .9-.6.7-1.5.9-2.3.5-1.8-.8-3.1-2.1-3.9-3.9-.4-.8-.2-1.7.3-2.5z"/></svg>')
KLEIN = ICON.replace('width="38" height="38"', 'width="20" height="20" style="vertical-align:-5px;margin-right:6px"')
HOERER = ('<svg width="18" height="18" viewBox="0 0 24 24" aria-hidden="true" style="transform:rotate(90deg);flex:none;margin-right:-1px"><path fill="#E47B02" d="M6.6 10.8a15.1 15.1 0 0 0 6.6 6.6l2.2-2.2c.3-.3.7-.4 1-.2 1.1.4 2.3.6 3.6.6.6 0 1 .4 1 1V20c0 .6-.4 1-1 1A17 17 0 0 1 3 4c0-.6.4-1 1-1h3.5c.6 0 1 .4 1 1 0 1.3.2 2.5.6 3.6.1.3 0 .7-.2 1z"/></svg>')


def einbauen(html, en):
    titel = "WhatsApp: " + NR
    kopf = (f'<a class="sozial" href="{LINK}" target="_blank" rel="noopener" aria-label="{titel}" '
            f'title="{titel}" style="display:inline-flex">{ICON}</a>')
    html = html.replace('<a class="sozial" href="https://www.facebook.com', kopf + '<a class="sozial" href="https://www.facebook.com', 1)
    html = re.sub(r'(<a class="kopf-tel"[^>]*?style=")([^"]*">)', r'\1display:inline-flex;align-items:center;gap:0;\2' + HOERER, html, count=1)
    wa = f'<a href="{LINK}" target="_blank" rel="noopener" style="white-space:nowrap">{KLEIN}{NR}</a>'
    html = html.replace(TEL + '</p></aside>', TEL + "<br>WhatsApp: " + wa + '</p></aside>')
    html = re.sub(r'(<a class="ue-tel" href="tel:\+49540159554">[^<]*</a>)',
                  r'\1' + f'<a class="ue-tel" href="{LINK}" target="_blank" rel="noopener">{KLEIN}{NR}</a>', html)
    html = html.replace(TEL + '<a href="mailto:', TEL + wa + '<a href="mailto:')
    return html


def alle_seiten(out):
    for datei in out.rglob("*.html"):
        alt = datei.read_text(encoding="utf-8")
        rel = datei.relative_to(out).as_posix()
        neu = einbauen(alt, rel.startswith("en/"))
        if neu != alt:
            datei.write_text(neu, encoding="utf-8")
