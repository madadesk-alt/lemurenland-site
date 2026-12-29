"""Google Analytics 4 mit Einwilligung: Hinweisfenster, Laden erst nach Zustimmung, Link zum Ändern."""
import re

MESS_ID = "G-ZKTWLYPE41"

TEXTE = {
    "de": dict(
        titel="Darf Google Analytics mitzählen?",
        text="Mit Ihrer Erlaubnis nutzen wir Google Analytics, um zu sehen, welche Seiten gelesen werden. "
             "Dabei setzt Google Cookies. Ohne Zustimmung bleibt alles aus. Mehr dazu in der "
             '<a href="/datenschutzerklarung/#k6">Datenschutzerklärung</a>.',
        ja="Akzeptieren", nein="Ablehnen", link="Cookie-Einstellungen"),
    "en": dict(
        titel="May Google Analytics count your visit?",
        text="With your permission we use Google Analytics to see which pages are read. "
             "Google sets cookies for this. Without your consent nothing is loaded. Details in our "
             '<a href="/datenschutzerklarung/#k6">privacy policy</a> (German).',
        ja="Accept", nein="Decline", link="Cookie settings"),
}

CSS = """<style>
.ll-zust{position:fixed;left:16px;right:16px;bottom:16px;z-index:9999;max-width:520px;margin:0 auto;background:#FFFFFF;color:#1F2933;border:1px solid #E4E7EB;border-top:4px solid #E47B02;
padding:18px 20px;border-radius:10px;box-shadow:0 8px 30px rgba(31,41,51,.18);font-family:'Josefin Sans',system-ui,sans-serif;font-size:15px;line-height:1.5}
.ll-zust[hidden]{display:none}
.ll-zust strong{display:block;font-size:17px;margin-bottom:6px;color:#1F2933}
.ll-zust p{margin:0 0 14px}
.ll-zust a{color:#A35400}
.ll-zust .knoepfe{display:flex;gap:10px;flex-wrap:wrap}
.ll-zust button{flex:1 1 140px;padding:11px 14px;border-radius:6px;font:inherit;font-weight:700;cursor:pointer;border:2px solid #E47B02}
.ll-zust .ja{background:#E47B02;color:#1F2933}
.ll-zust .nein{background:#fff;color:#1F2933}
.ll-zust button:focus-visible{outline:3px solid #1F2933;outline-offset:2px}
</style>"""

JS = """<script>
(function(){
var K='ll-einwilligung',ID='%s',box=document.getElementById('ll-zust');
function lesen(){try{return localStorage.getItem(K)}catch(e){return null}}
function schreiben(w){try{localStorage.setItem(K,w)}catch(e){}}
function laden(){if(window.__llga)return;window.__llga=1;
var s=document.createElement('script');s.async=true;s.src='https://www.googletagmanager.com/gtag/js?id='+ID;document.head.appendChild(s);
window.dataLayer=window.dataLayer||[];window.gtag=function(){dataLayer.push(arguments)};gtag('js',new Date());gtag('config',ID);}
function kekseWeg(){document.cookie.split(';').forEach(function(c){var n=c.split('=')[0].trim();
if(/^_ga/.test(n)){['',location.hostname,'.'+location.hostname.replace(/^www\\./,'')].forEach(function(d){
document.cookie=n+'=; expires=Thu, 01 Jan 1970 00:00:00 GMT; path=/'+(d?'; domain='+d:'');});}});}
function zeigen(){box.hidden=false;var b=box.querySelector('.ja');if(b)b.focus({preventScroll:true});}
var w=lesen();if(w==='ja'){laden()}else if(w!=='nein'){zeigen()}
box.querySelector('.ja').addEventListener('click',function(){schreiben('ja');box.hidden=true;laden();});
box.querySelector('.nein').addEventListener('click',function(){var vorher=lesen();schreiben('nein');box.hidden=true;kekseWeg();if(vorher==='ja'&&window.__llga)location.reload();});
document.querySelectorAll('[data-ll-zust]').forEach(function(a){a.addEventListener('click',function(e){e.preventDefault();zeigen();});});
})();
</script>""" % MESS_ID


def _box(t):
    return (f'<div class="ll-zust" id="ll-zust" role="dialog" aria-live="polite" aria-label="{t["titel"]}" hidden>'
            f'<strong>{t["titel"]}</strong><p>{t["text"]}</p><div class="knoepfe">'
            f'<button type="button" class="ja">{t["ja"]}</button><button type="button" class="nein">{t["nein"]}</button>'
            f'</div></div>')


def anwenden(out):
    for datei in out.rglob("*.html"):
        s = datei.read_text(encoding="utf-8")
        if "</body>" not in s or 'id="ll-zust"' in s or datei.name.startswith("google"):
            continue
        sprache = "en" if re.search(r'<html[^>]*lang="en', s) else "de"
        t = TEXTE[sprache]
        # Link im Fußbereich neben Impressum und Datenschutz
        s = re.sub(r'(<nav><a href="/impressum/">.*?)(</nav>)',
                   lambda m: m.group(1) + f'<a href="#" data-ll-zust>{t["link"]}</a>' + m.group(2), s, count=1, flags=re.S)
        s = s.replace("</head>", CSS + "</head>", 1)
        s = s.replace("</body>", _box(t) + JS + "</body>", 1)
        datei.write_text(s, encoding="utf-8")
