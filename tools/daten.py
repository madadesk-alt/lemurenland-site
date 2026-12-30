"""Feste Texte, Styles und Daten für build.py."""
EMPFAENGER = "info@lemurenland.de"

CSS = """@font-face{font-family:'Josefin Sans';font-weight:400;font-display:swap;src:url(/assets/fonts/josefin-sans-latin-400-normal.woff2) format('woff2')}
@font-face{font-family:'Josefin Sans';font-weight:600;font-display:swap;src:url(/assets/fonts/josefin-sans-latin-600-normal.woff2) format('woff2')}
@font-face{font-family:'Josefin Sans';font-weight:700;font-display:swap;src:url(/assets/fonts/josefin-sans-latin-700-normal.woff2) format('woff2')}
@font-face{font-family:'League Gothic';font-weight:400;font-display:swap;src:url(/assets/fonts/league-gothic-latin-400-normal.woff2) format('woff2')}
:root{--or:#E47B02;--dk:#1F2933;--sl:#3E4C59;--mu:#52606D;--bg:#F9F9FB}
*{box-sizing:border-box}
body{margin:0;font:18px/1.65 'Josefin Sans',system-ui,sans-serif;color:var(--dk);background:#fff}
.w{max-width:1120px;margin:0 auto;padding:0 32px}
a{color:#A85A00}
.kopf{background:var(--dk);color:#fff}
.kopf .w{display:flex;flex-wrap:wrap;gap:16px;align-items:center;justify-content:space-between;padding-top:16px;padding-bottom:16px}
.logo{font-family:'League Gothic',sans-serif;font-size:34px;letter-spacing:.04em;text-transform:uppercase;color:#fff;text-decoration:none}
.kopf nav{display:flex;flex-wrap:wrap;gap:13px;align-items:center;font-size:14px;text-transform:uppercase;letter-spacing:.06em}
.kopf nav a{color:#fff;text-decoration:none}
.btn{background:var(--or);color:var(--dk)!important;padding:11px 20px;border-radius:3px;font-weight:700}
main{padding-top:56px;padding-bottom:80px}
h1{font-family:'League Gothic',sans-serif;font-weight:400;font-size:clamp(48px,7vw,84px);line-height:.95;text-transform:uppercase;letter-spacing:.02em;margin:0 0 24px}
h2,h3,h4,h5,h6{font-weight:700;line-height:1.25;margin:1.6em 0 .5em}
h2{font-size:30px}h3{font-size:24px}h4,h5,h6{font-size:19px}
.text{max-width:46em}
.text img{max-width:100%;height:auto;border-radius:4px;margin:12px 0}
.meta{color:var(--mu);font-size:15px;margin:0 0 28px}
.titelbild{width:100%;max-height:520px;object-fit:cover;border-radius:4px;margin:0 0 36px}
.liste{display:grid;grid-template-columns:repeat(auto-fill,minmax(300px,1fr));gap:32px;padding:0;list-style:none}
.liste a{text-decoration:none;color:var(--dk);display:block}
.liste img{width:100%;aspect-ratio:4/3;object-fit:cover;border-radius:4px;background:#E4E7EB}
.liste h2{font-size:22px}
.liste p{margin:0;color:var(--sl);font-size:16px}
.tags{display:flex;flex-wrap:wrap;gap:8px;padding:0;list-style:none;margin-top:40px}
.tags li{background:#F3F4F7;padding:4px 10px;border-radius:3px;font-size:14px;color:var(--sl)}
.fuss{border-top:1px solid #E4E7EB;color:var(--sl);font-size:15px}
.fuss .w{display:flex;flex-wrap:wrap;gap:20px;justify-content:space-between;padding-top:28px;padding-bottom:28px}
.fuss nav{display:flex;gap:22px}.fuss a{color:var(--sl)}
.artikel-hero{position:relative;min-height:62vh;display:flex;align-items:flex-end;color:#fff;background:var(--dk);overflow:hidden}
.artikel-hero img{position:absolute;inset:0;width:100%;height:100%;object-fit:cover}
.artikel-hero::after{content:"";position:absolute;inset:0;background:linear-gradient(to bottom,rgba(31,41,51,.15) 30%,rgba(31,41,51,.85))}
.artikel-hero .w{position:relative;z-index:1;width:100%;padding-bottom:48px}
.artikel-hero.ohne{min-height:0;padding-top:64px}
.artikel-hero p{margin:0 0 10px;font-size:15px;text-transform:uppercase;letter-spacing:.08em}
.artikel-hero p a{color:#fff}
.artikel-hero h1{margin:0;max-width:16em;color:#fff}
.artikel{max-width:42em;font-size:19px;line-height:1.75;margin-top:48px}
.artikel p{margin:0 0 1.1em}
.artikel h2,.artikel h3,.artikel h4,.artikel h5,.artikel h6{font-size:24px}
.artikel strong{font-weight:700}
.passend{max-width:42em;margin:48px 0 0;padding:28px;background:#F3F4F7;border-radius:4px}
.passend h2{margin:0 0 16px;font-size:22px}
.passend>div{display:grid;grid-template-columns:repeat(auto-fit,minmax(220px,1fr));gap:16px}
.reise-karte{display:block;text-decoration:none;color:var(--dk);background:#fff;border-radius:4px;overflow:hidden}
.reise-karte img{display:block;width:100%;aspect-ratio:3/2;object-fit:cover}
.reise-karte span{display:block;padding:12px 14px;color:#A85A00;font-weight:700;font-size:15px}
.reise-karte small{display:block;color:var(--mu);font-weight:400}
.reise-karte b{display:block;color:var(--dk);font-size:19px;margin:2px 0 6px}
.weitere{margin-top:72px}
.weitere>h2{font-size:30px;margin:0 0 20px}
.intro-blog{color:var(--sl);margin:-8px 0 32px}
.liste small{display:block;color:var(--mu);font-size:14px;margin-top:12px}
.liste h2{margin:4px 0 6px}
.reisen-h2{font-family:'League Gothic',sans-serif;font-weight:400;text-transform:uppercase;font-size:clamp(30px,8vw,44px);overflow-wrap:break-word;letter-spacing:.02em;margin:56px 0 12px}
.reisen-liste{display:grid;grid-template-columns:repeat(auto-fill,minmax(250px,1fr));gap:20px;list-style:none;padding:0;margin:0}
.reisen-liste .reise-karte{height:100%;background:#F3F4F7}
.ohne-bild{display:block;aspect-ratio:4/3;background:#E4E7EB;border-radius:4px}
.artikel-hero.anf-hero{min-height:56vh;align-items:flex-start}.artikel-hero.anf-hero .w{padding-top:44px}.artikel-hero.anf-hero img{object-position:center 86%}
.anf-lead{font-size:20px!important;text-transform:none!important;letter-spacing:0!important;max-width:34em;margin:18px 0 0!important;line-height:1.5}
.anf-raster{margin:56px 0 72px;display:grid;grid-template-columns:minmax(0,1fr) 340px;gap:48px;align-items:start}
.anf-form fieldset{border:0;padding:0;margin:0 0 40px}
.anf-form legend{font-family:'League Gothic',sans-serif;font-size:40px;text-transform:uppercase;letter-spacing:.02em;padding:0;margin:0 0 20px}
.feld{display:block;margin:0 0 22px;font-weight:700;font-size:16px}
.feld .lbl{display:block}
.hilfe{display:block;font-weight:400;color:var(--mu);font-size:15px;margin:2px 0 0}
.anf-form input:not([type=checkbox]):not([type=radio]),.anf-form select,.anf-form textarea{display:block;width:100%;margin-top:8px;font:inherit;font-weight:400;font-size:17px;padding:12px 14px;border:1px solid #CBD2D9;border-radius:3px;background:#fff;color:var(--dk)}
.anf-form textarea{resize:vertical}
.anf-form :focus-visible{outline:3px solid var(--or);outline-offset:2px}
.zwei{display:grid;grid-template-columns:1fr 1fr;gap:16px}
.zwei.eng{gap:10px}.zwei.eng select{margin-top:8px}
.wahl-raster{display:grid;grid-template-columns:repeat(auto-fill,minmax(150px,1fr));gap:8px;margin-top:12px}
.wahl,.chip{position:relative;cursor:pointer;font-weight:400}
.wahl input,.chip input{position:absolute;opacity:0;width:1px;height:1px}
.wahl span{display:block;height:100%;padding:9px 12px;border:1px solid #CBD2D9;border-radius:3px;background:#fff}
.wahl b{display:block;font-size:15px;line-height:1.25}.wahl small{display:block;color:var(--mu);font-size:12.5px;line-height:1.3;margin-top:2px}
.chips{display:flex;flex-wrap:wrap;gap:10px;margin-top:12px}
.chip span{display:inline-block;padding:9px 16px;border:1px solid #CBD2D9;border-radius:40px;background:#fff;font-size:16px}
.wahl input:checked+span,.chip input:checked+span{border-color:var(--dk);background:var(--dk);color:#fff}
.wahl input:checked+span small{color:#CBD2D9}
.wahl input:focus-visible+span,.chip input:focus-visible+span{outline:3px solid var(--or);outline-offset:2px}
.ck{display:flex;gap:12px;align-items:flex-start;font-size:16px;font-weight:400;margin:6px 0 0}
.ck input{margin-top:5px;width:18px;height:18px;flex:none;accent-color:var(--dk)}
.ck.klein{font-size:15px;margin-top:10px}
.anf-senden{border:0;font:inherit;font-weight:700;font-size:18px;padding:16px 34px;cursor:pointer}
.anf-fehler{background:#FDECEA;border-left:4px solid #B3261E;padding:14px 18px;margin:0 0 28px}
.hp{position:absolute;left:-9999px;width:1px;height:1px;overflow:hidden}
.anf-seite{position:sticky;top:24px;display:grid;gap:16px}
.anf-box{background:var(--dk);color:#fff;padding:24px 26px;border-radius:4px}
.anf-box h2{margin:0 0 10px;font-size:21px}
.anf-box p{margin:0 0 10px;font-size:16px}
.anf-kontakt a{display:block;color:#fff;font-weight:700;font-size:19px;text-decoration:none;margin-top:6px}
.anf-kontakt a:first-child{color:var(--or);font-size:24px}
.anf-schritte{margin:0;padding-left:20px;font-size:16px}
.anf-schritte li{margin:0 0 12px;padding-left:4px}
.anf-hell{background:#F3F4F7;color:var(--dk)}
@media (max-width:900px){.anf-raster{grid-template-columns:1fr}.anf-seite{position:static}}
@media (max-width:560px){.zwei{grid-template-columns:1fr}.anf-form legend{font-size:34px}}
@media (max-width:640px){.w{padding:0 20px}body{font-size:17px}.artikel{font-size:18px}.artikel-hero{min-height:48vh}}
"""


GALERIE_CSS = """<style>
.galerie{padding:80px 0 96px;background:#F1ECE4;overflow:hidden}
.galerie h2{font-family:'League Gothic','Arial Narrow',sans-serif;font-weight:400;text-transform:uppercase;font-size:48px;letter-spacing:.02em;margin:0 0 36px;color:#1F2933}
.galerie-raster{display:flex;flex-wrap:wrap;justify-content:center;padding:10px 0}
.galerie figure{--r:-3deg;--y:0px;position:relative;z-index:1;width:330px;margin:14px -10px;background:#fff;padding:12px 12px 18px;min-height:0;box-shadow:0 8px 20px rgba(31,41,51,.18),0 1px 3px rgba(31,41,51,.12);transform:translateY(var(--y)) rotate(var(--r));transition:transform .35s cubic-bezier(.2,.8,.2,1),box-shadow .35s}
.galerie figure:nth-child(6n+2){--r:4deg;--y:14px}
.galerie figure:nth-child(6n+3){--r:-1.5deg;--y:-8px}
.galerie figure:nth-child(6n+4){--r:5deg;--y:10px}
.galerie figure:nth-child(6n+5){--r:-5deg;--y:-4px}
.galerie figure:nth-child(6n+6){--r:2deg;--y:16px}
.galerie figure:hover,.galerie figure:focus-within{z-index:10;transform:translateY(-6px) rotate(0deg) scale(1.1);box-shadow:0 18px 40px rgba(31,41,51,.28)}
.galerie figure button{display:block;width:100%;padding:0;border:0;background:none;cursor:zoom-in}
.galerie figure img{display:block;width:100%;height:auto;aspect-ratio:4/3;object-fit:cover}
.galerie figure button:focus-visible{outline:3px solid #E47B02;outline-offset:3px}
.galerie figcaption{font-size:15px;line-height:1.4;color:#3E4C59;margin-top:10px;min-height:2.8em;text-align:center;display:-webkit-box;-webkit-line-clamp:2;-webkit-box-orient:vertical;overflow:hidden}
.galerie-gross{border:0;padding:0;background:transparent;max-width:min(1100px,94vw)}
.galerie-gross::backdrop{background:rgba(17,24,31,.88)}
.galerie-gross img{display:block;max-width:100%;max-height:80vh;margin:0 auto;border-radius:4px}
.galerie-gross p{color:#F3F4F7;font-size:16px;line-height:1.5;margin:12px 0 0;max-width:60em}
.galerie-gross .zu{position:absolute;top:6px;right:10px;font-size:34px;line-height:1;color:#fff;background:rgba(0,0,0,.35);border:0;border-radius:50%;width:44px;height:44px;cursor:pointer}
@media (max-width:640px){.galerie figure{width:84vw;margin:12px auto}.galerie figure:nth-child(odd){--r:-2.5deg}.galerie figure:nth-child(even){--r:2.5deg}.galerie figure:hover,.galerie figure:focus-within{transform:rotate(0deg) scale(1.03)}}
@media (prefers-reduced-motion:reduce){.galerie figure{transition:none}}
</style>
"""


GALERIE_JS = """<script>
(function(){var d=document.querySelector('.galerie-gross');if(!d||!d.showModal)return;var i=d.querySelector('img'),p=d.querySelector('p');
document.querySelectorAll('.galerie figure button').forEach(function(b){b.addEventListener('click',function(){i.src=b.dataset.gross;i.alt=b.dataset.text||'';p.textContent=b.dataset.text||'';d.showModal();});});
d.querySelector('.zu').addEventListener('click',function(){d.close();});d.addEventListener('click',function(e){if(e.target===d)d.close();});})();
</script>
"""


ANFRAGE_PHP = r"""<?php
// Reiseanfrage per E-Mail weiterleiten
date_default_timezone_set('Europe/Berlin');
$ziel = 'EMPFAENGER';
function feld($n) { $v = $_POST[$n] ?? ''; if (is_array($v)) $v = implode(', ', $v); return trim(str_replace(["\r", "\0"], '', (string)$v)); }
function zurueck($url) { header('Location: ' . $url, true, 303); exit; }
if ($_SERVER['REQUEST_METHOD'] !== 'POST') zurueck('/angebot-anfragen/');
$ref = $_SERVER['HTTP_REFERER'] ?? '';
$formular = (strpos($ref, '/reisen/') !== false || strpos($ref, '/en/tours/') !== false) ? $ref : (feld('sprache') === 'en' ? '/en/enquiry/' : '/angebot-anfragen/');
// Spamschutz: verstecktes Feld muss leer sein, Formular nicht schneller als 3 Sekunden ausgefuellt
$danke = feld('sprache') === 'en' ? '/en/thank-you/' : '/anfrage-danke/';
if (feld('website') !== '') zurueck($danke);
$t = (int)feld('t'); if ($t > 0 && (microtime(true) * 1000 - $t) < 3000) zurueck($danke);
$name = feld('name') !== '' ? feld('name') : trim(feld('vorname') . ' ' . feld('nachname'));
$name = str_replace("\n", ' ', $name);
$email = str_replace("\n", '', feld('email'));
if ($name === '' || !filter_var($email, FILTER_VALIDATE_EMAIL) || feld('datenschutz') !== 'ja' || mb_strlen(feld('nachricht')) > 5000) {
  zurueck(strtok($formular, '?#') . '?fehler=1#anfrage');
}
$felder = ['reise' => 'Reise', 'regionen' => 'Regionen', 'monat' => 'Monat', 'jahr' => 'Jahr', 'flexibel' => 'Zeitlich flexibel',
  'zeitraum_personen' => 'Zeitraum und Personen', 'dauer' => 'Reisedauer', 'erwachsene' => 'Erwachsene', 'kinder' => 'Kinder', 'mitreisende' => 'Wer reist mit',
  'budget' => 'Budget pro Person', 'interessen' => 'Wichtig', 'unterkunft' => 'Unterkunft', 'nachricht' => 'Nachricht',
  'telefon' => 'Telefon', 'kontaktweg' => 'Kontakt gewünscht per', 'quelle' => 'Aufmerksam geworden durch', 'sprache' => 'Sprache der Website'];
$text = "Neue Reiseanfrage über die Website\n\nName: $name\nE-Mail: $email\n";
foreach ($felder as $k => $label) { $v = feld($k); if ($v !== '') $text .= "$label: $v\n"; }
$text .= "\nEinwilligung Datenschutz: ja\nGesendet: " . date('d.m.Y H:i') . "\n";
$betreff = 'Reiseanfrage von ' . mb_substr($name, 0, 60) . (feld('reise') !== '' ? ' – ' . mb_substr(feld('reise'), 0, 60) : '');
$kopf = "From: Lemurenland Website <website@lemurenland.de>\r\nReply-To: $email\r\nContent-Type: text/plain; charset=UTF-8\r\n";
$ok = mail($ziel, '=?UTF-8?B?' . base64_encode($betreff) . '?=', $text, $kopf);
zurueck($ok ? $danke : strtok($formular, '?#') . '?fehler=1#anfrage');
""".replace("EMPFAENGER", EMPFAENGER)


import time as _zeit
import urllib.error as _ue
import urllib.request as _ur

_urlopen_original = _ur.urlopen


# Weitere Reisearten für "Was möchten Sie erleben?" und das Anfrageformular.
# Die Listen stehen in build.py; sie werden hier ergänzt, sobald der Build läuft
# (beim ersten Abruf, also vor der Startseite). Texte: content/reisearten.json
NEUE_REISEARTEN_WAS = [
    ("voegel", "Vögel beobachten", "Erdracken, Vangas und Kuas", "vogelreise"),
    ("schnorcheln", "Schnorcheln und Tauchen", "Nosy Tanikely, Ifaty, Anakao", "_schnorcheln"),
    ("solidarisch", "Solidarisch reisen", "Gemeindereservate, Dörfer, Handwerk", "zafimaniry"),
    ("chamaeleons", "Chamäleons und Reptilien", "Riesen, Winzlinge und Geckos", "chamaeleon-reise"),
]
NEUE_INTERESSEN = [("voegel", "Vogelbeobachtung"), ("schnorcheln", "Schnorcheln & Tauchen"),
                   ("solidarisch", "Solidarisch reisen"), ("chamaeleons", "Chamäleons & Reptilien")]
_reisearten_ergaenzt = False


def _reisearten_ergaenzen():
    global _reisearten_ergaenzt
    if _reisearten_ergaenzt:
        return
    import sys
    haupt = sys.modules.get("__main__")
    was = getattr(haupt, "REISEARTEN_WAS", None)
    interessen = getattr(haupt, "INTERESSEN", None)
    if was is None or interessen is None:
        return
    _reisearten_ergaenzt = True
    # eigene Bilder für Reisearten (Kreis auf der Startseite und Kopfbild der Seite)
    bilder = getattr(haupt, "REISE_BILD", None)
    if bilder is not None:
        bilder.setdefault("_schnorcheln", "/bilder/frei-karettschildkroete-tanikely.jpg")
    da = {x[0] for x in was}
    was.extend(x for x in NEUE_REISEARTEN_WAS if x[0] not in da)
    da = {x[0] for x in interessen}
    stelle = next((i for i, x in enumerate(interessen) if x[0] == "foto"), len(interessen))
    interessen[stelle:stelle] = [x for x in NEUE_INTERESSEN if x[0] not in da]


def _urlopen_mit_pause(*args, **kwargs):
    """Wikimedia antwortet bei vielen Abrufen mit 429. Dann kurz warten und es erneut versuchen."""
    _reisearten_ergaenzen()
    for versuch in range(5):
        try:
            return _urlopen_original(*args, **kwargs)
        except _ue.HTTPError as fehler:
            if fehler.code not in (302, 429, 503) or versuch == 4:
                raise
            _zeit.sleep(6 * (versuch + 1))


if getattr(_ur.urlopen, "__name__", "") != "_urlopen_mit_pause":
    _ur.urlopen = _urlopen_mit_pause

FREIE_BILDER = {
    "frei-tropikvogel-nosy-ve.jpg": ("Red-tailed tropicbird (Phaethon rubricauda rubricauda) nesting.jpg", "Charles J. Sharp", "CC BY-SA 4.0"),
    "frei-langschwanz-erdracke.jpg": ("Long-tailed Ground-roller, Mangily, Madagascar 3.jpg", "Frank Vassen", "CC BY 2.0"),
    "frei-stelzenrallen-ifaty.jpg": ("Subdesert Mesites (30824239726).jpg", "Gerry Zambonini", "CC BY-SA 2.0"),
    "frei-blaukopf-erdracke.jpg": ("Atelornis pittoides, Ranomafana NP, Madagascar 1.jpg", "Frank Vassen", "CC BY 2.0"),
    "frei-blauseidenkuckuck.jpg": ("Coua caerulea (22025246665).jpg", "Donald Hobern", "CC BY 2.0"),
    "frei-verreaux-seidenkuckuck.jpg": ("Verreaux's coua (Coua verreauxi).jpg", "Nigel Voaden", "CC BY 4.0"),
    "frei-oeonia-andasibe.jpg": ("Orchids (Oeonia oncidiflora) (7620903452).jpg", "Bernard Dupont", "CC BY-SA 2.0"),
    "frei-kometen-orchidee.jpg": ("Darwin's Orchid (Angraecum sesquipedale) (44311302864).jpg", "Bernard Dupont", "CC BY-SA 2.0"),
    "frei-gastrorchis.jpg": ("Orchid (Gastrorchis pulchra) (7621153084).jpg", "Bernard Dupont", "CC BY-SA 2.0"),
    "frei-aerangis-perinet.jpg": ("Aerangis spec. in situ (Perinet Special Reserve, Madagascar).jpg", "Leonora Enking", "CC BY-SA 2.0"),
    "frei-aerangis-ellisii.jpg": ("Aerangis ellisii - Thibaud Aronson - 120275659.jpeg", "Thibaud Aronson", "CC BY-SA 4.0"),
    "frei-cynorkis-gibbosa.jpg": ("Cynorkis gibbosa by Romer Rabarijaona.jpg", "Romer Rabarijaona", "CC0"),
    "frei-pachypodium-brevicaule.jpg": ("Pachypodium brevicaule 107837142.jpg", "Maria Vorontsova", "CC0"),
    "frei-palmarium-kannenpflanze.jpg": ("Nepenthes Madagascarensis in Palmarium Reserve, Manambato, Madagascar.jpg", "Sitraka Andrinivo", "CC BY-SA 4.0"),
    "frei-palmarium-orchidee.jpg": ("Orchid buds in the Palmarium Manambato reserve, Madagascar. Bright colors.jpg", "Sitraka Andrinivo", "CC BY-SA 4.0"),
    "frei-pantherchamaeleon.jpg": ("Panther chameleon (Furcifer pardalis) male Nosy Be.jpg", "Charles J. Sharp", "CC BY-SA 4.0"),
    "frei-parson-chamaeleon.jpg": ("Parson's chameleon (Calumma parsonii cristifer) female Andasibe.jpg", "Charles J. Sharp", "CC BY-SA 4.0"),
    "frei-calumma-nasutum.jpg": ("Nose-horned chameleon (Calumma nasutum) female Andasibe.jpg", "Charles J. Sharp", "CC BY-SA 4.0"),
    "frei-brookesia-tuberculata.jpg": ("Montagne d'Ambre leaf chameleon (Brookesia tuberculata) on finger.jpg", "Charles J. Sharp", "CC BY-SA 4.0"),
    "frei-brookesia-minima.jpg": ("Minute leaf chameleon (Brookesia minima) Lokobe.jpg", "Charles J. Sharp", "CC BY-SA 4.0"),
    "frei-henkel-gecko.jpg": ("Geco de cola plana de Henkel (Uroplatus henkeli), Parque Nacional de Lokobe, Nosy Be, Madagascar, 2025-09-21, DD 52.jpg", "Diego Delso", "CC BY-SA 4.0"),
    "frei-goldfroeschchen.jpg": ("Golden Mantella (Mantella aurantiaca), Torotorofotsy wetlands, Madagascar (11352840145).jpg", "Frank Vassen", "CC BY 2.0"),
    "frei-ankarana-tsingy.jpg": ("Tsingy de l' Ankarana.jpg", "Chirocca77", "CC0"),
    "frei-indri-baum.jpg": ("Indri (Indri indri).jpg", "Charles J. Sharp", "CC BY-SA 4.0"),
    "frei-indri-ruf.jpg": ("Female Indri calling, Andasibe, Madagascar (3897169125).jpg", "Frank Vassen", "CC BY 2.0"),
    "frei-indri-andasibe.jpg": ("Indiri Andasibe (15719567170).jpg", "Brian Gratwicke", "CC BY 2.0"),
    "frei-diademsifaka.jpg": ("Diademed sifaka (Propithecus diadema).jpg", "Charles J. Sharp", "CC BY-SA 4.0"),
    "frei-diademsifaka-mantadia.jpg": ("Diademed Sifaka, Mantadia, Madagascar (4308919853).jpg", "Frank Vassen", "CC BY 2.0"),
    "frei-bambuslemur.jpg": ("Golden bamboo lemur (Hapalemur aureus).jpg", "Charles J. Sharp", "CC BY-SA 4.0"),
    "frei-anja-felsen.jpg": ("Anja Community Reserve (25452236544).jpg", "krishna naudin", "CC BY-SA 2.0"),
    "frei-fossa-kirindy.jpg": ("Fossa, Kirindy Forest, Madagascar (23715903529).jpg", "Rod Waddington", "CC BY-SA 2.0"),
    "frei-fossa-kirindy-2.jpg": ("Fossa, Kirindy, Madagascar (21082532846).jpg", "Rod Waddington", "CC BY-SA 2.0"),
    "frei-coquerel-sifaka.jpg": ("Coquerel's Sifaka, Ankarafantsika, Madagascar.jpg", "Frank Vassen", "CC BY 2.0"),
    "frei-mohrenmaki-m.jpg": ("Black lemur (Eulemur macaco) male.jpg", "Charles J. Sharp", "CC BY-SA 4.0"),
    "frei-mohrenmaki-w.jpg": ("Black lemur (Eulemur macaco) female 3.jpg", "Charles J. Sharp", "CC BY-SA 4.0"),
    "frei-kronenmaki-w.jpg": ("Crowned lemur (Eulemur coronatus) female 3.jpg", "Charles J. Sharp", "CC BY-SA 4.0"),
    "frei-kronenmaki.jpg": ("Crowned Lemur (32938119920).jpg", "Mathias Appel", "CC0"),
    "frei-fingertier.jpg": ("Aye-aye at night in the wild in Madagascar.jpg", "Frank Vassen", "CC BY 2.0"),
    "frei-isalo-canyon-makis.jpg": ("Canyon des Makis & Canyon des Rats - Isalo-Gebirge.jpg", "Andrea Schieber", "CC BY 2.0"),
    "frei-antsirabe-pousse.jpg": ("AntsirabeRikscha.jpg", "Torbenbrinker", "CC BY-SA 4.0"),
    "frei-antsirabe-thermes.jpg": ("Hôtel des Thermes Antsirabe II.jpg", "Smiley.toerist", "CC BY-SA 3.0"),
    "frei-antsirabe-markt.jpg": ("Antsirabe market.jpg", "Smiley.toerist", "CC BY-SA 3.0"),
    "frei-ambositra-reisfelder.jpg": ("Ambositra rizières.JPG", "HoneyGaLe", "CC BY-SA 3.0"),
    "frei-ambositra-schnitzer.jpg": ("Wood Carving, Ambositra (4041895103).jpg", "Antony Stanley", "CC BY-SA 2.0"),
    "frei-fianarantsoa-oberstadt.jpg": ("Antanan'ambony Fianarantsoa.jpg", "Louisalphonse28", "CC BY-SA 4.0"),
    "frei-fianarantsoa-gasse.jpg": ("Centre historique de Fianarantsoa.jpg", "Privatemajory", "CC BY-SA 4.0"),
    "frei-fianarantsoa-blick.jpg": ("Fianarantsoa vue de l'église.jpg", "HoneyGaLe", "CC BY-SA 3.0"),
    "frei-ambalavao-strasse.jpg": ("AmbalavaoMarkt1.jpg", "Torbenbrinker", "CC BY-SA 4.0"),
    "frei-antaimoro-papier.jpg": ("Antaimoro-papier, Ambalavao 01.JPG", "Heinonlein", "CC BY-SA 4.0"),
    "frei-antaimoro-blueten.jpg": ("Papier Antemoro.jpg", "Managnandro", "CC0"),
    "frei-isalo-piscine.jpg": ("Isalo - Namaza - piscine naturelle.jpg", "Hardscarf", "CC BY-SA 3.0"),
    "frei-isalo-massiv.jpg": ("Isalo - Massif.jpg", "Andrea Schieber", "CC BY 2.0"),
    "frei-isalo-fenster.jpg": ("\" Isalo Window \" (9590120678).jpg", "Bernard DUPONT", "CC BY-SA 2.0"),
    "frei-ilakaka.jpg": ("Entrée de la ville d'Ilakaka, RN7.jpg", "Anai171", "CC BY-SA 4.0"),
    "frei-ranomafana-nebel.jpg": ("Mist over Ranomafana National Park (15719448688).jpg", "Brian Gratwicke", "CC BY 2.0"),
    "frei-baobabs-abend.jpg": ("After Sunset on Avenue of the Baobabs.jpg", "Gavinevans", "CC BY-SA 3.0"),
    "frei-baobabs-allee.jpg": ("\" Avenue of the Baobabs \" (Adansonia grandidieri) (9576865450).jpg", "Bernard DUPONT", "CC BY-SA 2.0"),
    "frei-baobabs-riesen.jpg": ("Allee des Baobabs (29626882514).jpg", "Rod Waddington", "CC BY-SA 2.0"),
    "frei-baobabs-huetten.jpg": ("Allee des Baobabs 03.JPG", "Heinonlein", "CC BY-SA 4.0"),
    "frei-baobabs-piste.jpg": ("Allee des Baobabs 13.JPG", "Heinonlein", "CC BY-SA 4.0"),
    "frei-baobab-grandidier.jpg": ("Adansonia grandidieri Morondava - 08.jpg", "Olivier Lejade", "CC BY-SA 2.0"),
    "frei-baobabs-licht.jpg": ("Allée des baobabs Madagascar.jpg", "Aeroceanaute", "CC BY-SA 4.0"),
    "frei-baobabs-unterwegs.jpg": ("Allée de baobab Morondava, Madagasikara.jpg", "Valimbavaka Rahary", "CC0"),
    "frei-baobabs-amoureux.jpg": ("Amoureux Baobab Morondava Madagascar - panoramio.jpg", "Hiroki Ogawa", "CC BY 3.0"),
    "frei-baobabs-amoureux-2.jpg": ("Allee des Baobabs 18.JPG", "Heinonlein", "CC BY-SA 4.0"),
    "frei-tsingy-bruecke.jpg": ("Tsingy de Behamara, Madagascar (26031551476).jpg", "krishna naudin", "CC BY-SA 2.0"),
    "frei-ambohimanga.jpg": ("Ambohimanga 14.jpg", "Olivier Lejade", "CC BY-SA 2.0"),
    "frei-ampefy-see.jpg": ("Le Lac d' Ampefy, Madagascar.jpg", "Dalbergiaada", "CC BY 4.0"),
    "frei-lily-wasserfall.jpg": ("Chute de la Lili.jpg", "dada bob", "CC BY 2.0"),
    "frei-berenty-kattas.jpg": ("Ringtailed Lemurs in Berenty.jpg", "David Dennis", "CC BY-SA 2.0"),
    "frei-berenty-sifaka.jpg": ("Verreaux's sifaka - Berenty Reserve 2012-09-27.jpg", "Swingmatism", "CC BY-SA 4.0"),
    "frei-ankarafantsika.jpg": ("Lake Ravelobe, Ankarafantsika National Park, Madagascar (4466571985).jpg", "Frank Vassen", "CC BY 2.0"),
    "frei-cirque-rouge.jpg": ("Le fabuleux Cirque Rouge de Mahajanga.jpg", "Koloina2006", "CC0"),
    "frei-mahajanga.jpg": ("Mahajanga Corniche.jpg", "Da flow", "CC BY-SA 3.0"),
    "frei-ankarokaroka.jpg": ("Canyon d'ankarokaroka.jpg", "Papango401", "CC BY-SA 4.0"),
    "frei-tsiribihina.jpg": ("Tsiribihina River.jpg", "Bernard Gagnon", "CC BY-SA 3.0"),
    "frei-belo-sur-mer.jpg": ("Pêche Belo sur mer, Madagascar.jpg", "Cactus0625", "CC BY-SA 4.0"),
    "frei-nosy-iranja.jpg": ("Nosy Iranja, Madagascar, 2025-09-17, DD 12.jpg", "Diego Delso", "CC BY-SA 4.0"),
    "frei-nosy-iranja-strand.jpg": ("Nosy Iranja, Madagascar, 2025-09-17, DD 18.jpg", "Diego Delso", "CC BY-SA 4.0"),
    "frei-dornenwald-ifaty.jpg": ("Spiny forest 1, Ifaty, Madagascar.jpg", "MeegsC", "CC BY-SA 3.0"),
    "frei-andringitra.jpg": ("Andringitra, Madagascar by Effervescing Elephant-11.jpg", "Chris (Effervescing Elephant)", "CC BY-SA 2.0"),
    "frei-andringitra-plateau.jpg": ("Andringitra, Madagascar by Effervescing Elephant-05.jpg", "Chris (Effervescing Elephant)", "CC BY-SA 2.0"),
    "frei-montagne-d-ambre.jpg": ("Waterfall Montagne d Ambre MS5563.jpg", "Marco Schmidt", "CC BY-SA 3.0"),
    "frei-masoala-strand.jpg": ("Plage de Masoala village en couchée de soleil.jpg", "Mendel264", "CC BY-SA 4.0"),
    "frei-mausmaki-mangabe.jpg": ("Brown Mouse Lemur, Nosy Mangabe, Madagascar.jpg", "Frank Vassen", "CC BY 2.0"),
    "frei-chamaeleon-mangabe.jpg": ("Antongil Leaf Chameleon, Nosy Mangabe, Madagascar (3899499361) (2).jpg", "Frank Vassen", "CC BY 2.0"),
    "frei-manakara-bahnhof.jpg": ("Manakara - train station.jpg", "Hardscarf", "CC BY-SA 3.0"),
    "frei-manakara-be.jpg": ("Manakara Be - north.jpg", "Hardscarf", "CC BY-SA 3.0"),
    "frei-manakara-fluss.jpg": ("Manakara river (cropped).jpg", "Hardscarf", "CC BY-SA 3.0"),
    "frei-zafimaniry-reis.jpg": ("Plantation du riz en pays Zafimanary.JPG", "Olivdediego", "CC BY-SA 4.0"),
    "frei-anakao.jpg": ("L'altra facia de la luna, Anakao, Madagascar (25990787371).jpg", "krishna naudin", "CC BY-SA 2.0"),
    "frei-anakao-dorf.jpg": ("Anakao Beach - 8604185680.jpg", "sussexbirder", "CC BY 2.0"),
    "frei-cap-sainte-marie.jpg": ("Falco peregrinus radama, Réserve du cap Sainte Marie, Madagascar.jpg", "Poulidori", "CC BY-SA 3.0"),
    "frei-tsaranoro.jpg": ("Tsaranoro reserve 2013 08.jpg", "Smiley.toerist", "CC BY-SA 4.0"),
    "frei-tsaranoro-2.jpg": ("Tsaranoro reserve 2013 07.jpg", "Smiley.toerist", "CC BY-SA 4.0"),
    "frei-tsaranoro-3.jpg": ("Tsaranoro reserve 2013 14.jpg", "Smiley.toerist", "CC BY-SA 4.0"),
    "frei-ranomafana-gecko.jpg": ("Satanic leaf-tailed gecko (Uroplatus phantasticus) Ranomafana 4.jpg", "Charles J. Sharp", "CC BY-SA 4.0"),
    "frei-mantadia.jpg": ("Mantadia 01.JPG", "Heinonlein", "CC BY-SA 4.0"),
    "frei-bemaraha.jpg": ("Parc Tsingy de Bemaraha, Madagascar.jpg", "Cactus0625", "CC BY-SA 4.0"),
    "frei-bemaraha-nadeln.jpg": ("Tsingy de Bemaraha 156.jpg", "Olivier Lejade", "CC BY-SA 2.0"),
    "frei-tsarabanjina.jpg": ("Nosy Tsarabanjina Mitsio (49058006).jpeg", "Eric Drakar", "CC BY-SA 3.0"),
    "frei-tsarabanjina-felsen.jpg": ("Two of the Four Brothers.jpg", "VisitingMadagascar", "CC BY-SA 2.0"),
    "frei-ambositra.jpg": ("Ambositra skyline.JPG", "Lemurbaby", "CC BY-SA 3.0"),
    "frei-karettschildkroete-tanikely.jpg": ("Tortuga carey (Eretmochelys imbricata), Nosy Tanikely, Madagascar, 2025-09-19, DD 90.jpg", "Diego Delso", "CC BY-SA 4.0"),
    "frei-ile-aux-nattes.jpg": ('Ile aux nattes, Madagascar (26067878865).jpg', 'krishna naudin', 'CC BY-SA 2.0'),
    "frei-ifaty-pirogen.jpg": ('Canoes Ifaty with sail 2.jpg', 'Smiley.toerist', 'CC BY-SA 3.0'),
    "frei-nosy-hara.jpg": ('Nosy hara 04.jpg', 'Ariarymadachoix', 'CC0'),
    "frei-pirogue-nosy-be.jpg": ('Pirogue a balancier - Nosy Be - Dzamandzar.jpg', 'Jiròni B.', 'CC BY-SA 4.0'),
    "frei-pirogenbau.jpg": ('Fabrication Pirogue madagascar.JPG', 'Lebelot', 'CC BY-SA 3.0'),
    "frei-antoetra.jpg": ('Antoetra 03.jpg', 'Bernard Gagnon', 'CC BY-SA 3.0'),
    "frei-lokobe-mausmaki.jpg": ('Lémur ratón gris (Microcebus murinus), Parque Nacional de Lokobe, Nosy Be, Madagascar, 2025-09-21, DD 37.jpg', 'Diego Delso', 'CC BY-SA 4.0'),
    "frei-sakay.jpg": ('2009 11 25 Madagascar Ankadinondry-Sakay.jpg', 'Rougailsaucix', 'CC BY-SA 4.0'),
    "frei-pain-de-sucre.jpg": ('Le pain de sucre dans la baie de Diego Suarez, Madagascar.JPG', 'AngeN', 'CC BY-SA 4.0'),
    "frei-ankaratra-faratsiho.jpg": ('ANKARARANA - panoramio.jpg', 'RANDRIAMAMPIONONA Fanomezantsoa', 'CC BY 3.0'),
    "frei-evatraha.jpg": ('Evatra walk I.jpg', 'Smiley.toerist', 'CC BY-SA 3.0'),
    "frei-baobabs-morombe.jpg": ('Three Brothers Baobab Andombiry Morombe Madagascar - panoramio.jpg', 'Hiroki Ogawa', 'CC BY 3.0'),
    "frei-palmarium-vari.jpg": ('Black-and-white ruffed lemur (Varecia variegata) in the Palmarium Manambato reserve, Madagascar.jpg', 'Andrinivo', 'CC BY-SA 4.0'),
    "frei-brookesia-nofy.jpg": ('Brookesia nofy - Réserve de Palmarium, Madagascar.jpg', 'Anai171', 'CC BY-SA 4.0'),
    "frei-brookesia-nofy-2.jpg": ('Brookesia nofy 03.jpg', 'Thomas Fuhrmann', 'CC BY-SA 4.0'),
    "frei-brookesia-nana.jpg": ('Brookesia nana male holotype1.jpg', 'Frank Glaw et al.', 'CC BY 4.0'),
    "frei-brookesia-micra.jpg": ('Brookesia micra on a match head.jpg', 'Frank Glaw et al.', 'CC BY 2.5'),
    "frei-brookesia-stumpffi.jpg": ('Camaleón (Brookesia stumpffi), Parque Nacional de Lokobe, Nosy Be, Madagascar, 2025-09-21, DD 56.jpg', 'Diego Delso', 'CC BY-SA 4.0'),
    "frei-brookesia-thieli.jpg": ("Domergue's leaf chameleon (Brookesia thieli) Andasibe.jpg", 'Charles J. Sharp', 'CC BY-SA 4.0'),
    "frei-tsarasaotra.jpg": ('Parc Tsarasaotra.jpg', 'Mathieu Berthelot', 'CC BY-SA 4.0'),
    "frei-bandro-alaotra.jpg": ('Hapalemur alaotrensis 252512550.jpg', 'Tony King', 'CC BY 4.0'),
    "frei-montagne-des-francais.jpg": ('Montagne des Francais Antsiranana Madagascar - panoramio.jpg', 'Hiroki Ogawa', 'CC BY 3.0'),
    "frei-tsimanampetsotsa.jpg": ('Lake Tsimanampetsotsa, south-western Madagascar (4315971898).jpg', 'Frank Vassen', 'CC BY 2.0'),
    "frei-ambanja-markt.jpg": ('Bazary Be Ambanja.jpg', 'Chirocca77', 'CC BY 4.0'),
    "frei-zombitse-baobab.jpg": ('Zombitse National Park Madagascar baobab.jpg', 'NH53', 'CC BY 2.0'),
    "frei-tsiribihina-piroge.jpg": ('Tsiribihina Pirog.jpg', 'Gloumouth1', 'CC BY-SA 3.0'),
    "frei-pangalanes.jpg": ('Canal de pangalane, Manambato Madagascar.jpg', 'NP023', 'CC BY-SA 4.0'),
    "frei-toamasina.jpg": ('Boulevard Labourdonnais Toamasina.jpg', 'Privatemajory', 'CC BY-SA 4.0'),
    "frei-nosy-komba-maki.jpg": ('Lémur negro (Eulemur macaco), Nosy Komba, Madagascar, 2025-09-12, DD 13.jpg', 'Diego Delso', 'CC BY-SA 4.0'),
}


DE_KORREKTUR = {
    "Lemurenland – Entwurf Startseite": "Lemurenland – Madagaskar-Reisen",
    "Entwurf der Startseite eines Reisevermittlers für individuelle Madagaskar-Rundreisen. Großes Titelbild mit Baobab-Allee, Reisekarten zum seitlichen Blättern, Reisezeit nach Monat wählbar, Vorstellung des Teams und Anfrage. Orange und Schiefergrau, schmale Großbuchstaben-Überschrift im Stil eines Reisemagazins.":
        "Lemurenland plant individuelle Rundreisen durch Madagaskar, mit einem Team in Deutschland und in Madagaskar.",
    "Entwurf einer Reiseseite für die dreizehntägige Rundreise Süd-Madagaskar entlang der Nationalstraße 7 von Antananarivo bis Ifaty. Tagesprogramm zum Anklicken neben einer Karte mit der Route, Leistungen und Anfrage. Orange und Schiefergrau, schmale Großbuchstaben-Überschrift.":
        "Dreizehntägige Rundreise durch Süd-Madagaskar entlang der Nationalstraße 7 von Antananarivo bis Ifaty.",
    "Entwurf einer Reiseseite für eine fünftägige Inselreise auf Nosy Be in Madagaskar mit Ausflügen nach Nosy Komba, Nosy Tanikely und Nosy Iranja. Tagesprogramm zum Anklicken neben einer Karte, Leistungen und Anfrage. Orange und Schiefergrau, schmale Großbuchstaben-Überschrift.":
        "Fünftägige Inselreise auf Nosy Be mit Ausflügen nach Nosy Komba, Nosy Tanikely und Nosy Iranja.",
    "Entwurf einer Reiseseite für eine zwölftägige Rundreise durch Nord-Madagaskar von Diego Suarez bis Nosy Be. Tagesprogramm zum Anklicken neben einer Karte mit der Route, Leistungen und Anfrage. Orange und Schiefergrau, schmale Großbuchstaben-Überschrift im Stil eines Reisemagazins.":
        "Zwölftägige Rundreise durch Nord-Madagaskar von Diego Suarez bis Nosy Be.",
}


SPRACH_CSS = """<style>.sozial{transition:transform .15s}.sozial:hover,.sozial:focus-visible{transform:translateY(-2px)}.sozial+.sozial{margin-left:-14px}
.sprachen{display:inline-flex;gap:10px;align-items:center;margin-left:4px}
.flagge{position:relative;display:block;width:30px;height:30px;border-radius:50%;overflow:hidden;flex:none;
box-shadow:0 3px 6px rgba(0,0,0,.45),0 1px 2px rgba(0,0,0,.35),inset 0 0 0 1px rgba(255,255,255,.25);transition:transform .2s,box-shadow .2s}
.flagge svg{display:block;width:100%;height:100%}
.flagge::after{content:"";position:absolute;inset:0;border-radius:50%;pointer-events:none;
background:radial-gradient(circle at 32% 26%,rgba(255,255,255,.75) 0,rgba(255,255,255,.18) 28%,rgba(255,255,255,0) 52%),radial-gradient(circle at 50% 120%,rgba(0,0,0,.45) 0,rgba(0,0,0,0) 60%)}
.flagge:hover{transform:translateY(-2px) scale(1.06);box-shadow:0 6px 12px rgba(0,0,0,.45),0 2px 3px rgba(0,0,0,.35)}
.flagge[aria-current="true"]{outline:2px solid #E47B02;outline-offset:2px}
.flagge:focus-visible{outline:3px solid #E47B02;outline-offset:3px}
@media (prefers-reduced-motion:reduce){.flagge{transition:none}}
</style>"""


START_CSS = """<style>
.reisen-raster{display:grid;grid-template-columns:repeat(4,minmax(0,1fr));gap:20px}
.reisen-raster a{position:relative;height:420px;display:flex;flex-direction:column;justify-content:flex-end;text-decoration:none;color:#fff;overflow:hidden;border-radius:4px}
.reisen-raster img{position:absolute;inset:0;width:100%;height:100%;object-fit:cover}
.reisen-raster .schleier{position:absolute;inset:0;background:linear-gradient(to top,rgba(31,41,51,.92) 0%,rgba(31,41,51,.5) 45%,rgba(31,41,51,0) 75%)}
.reisen-raster .txt{position:relative;padding:22px;display:flex;flex-direction:column;gap:8px}
.reisen-raster .meta{font-size:15px;font-weight:700;color:#fff;margin:0}
.reisen-raster strong{font-family:'League Gothic','Arial Narrow',sans-serif;font-weight:400;text-transform:uppercase;font-size:34px;line-height:1;letter-spacing:.02em}
.reisen-raster .kurz{font-size:16px;line-height:1.45;color:#F3F4F7;display:-webkit-box;-webkit-line-clamp:3;-webkit-box-orient:vertical;overflow:hidden}
.reisen-raster .mehr{margin-top:6px;font-size:15px;font-weight:700;border-bottom:2px solid #E47B02;align-self:flex-start}
.reisen-alle{display:flex;justify-content:flex-end;margin-top:4px}
.reisen-alle a{display:inline-flex;align-items:center;gap:12px;font-weight:700;font-size:18px;color:#1F2933;text-decoration:none;border-bottom:2px solid #E47B02;padding-bottom:4px}
.reisen-alle a span{font-size:24px;line-height:1;transition:transform .25s}
.reisen-alle a:hover span{transform:translateX(6px)}
@media (max-width:1000px){.reisen-raster{grid-template-columns:repeat(2,minmax(0,1fr))}.reisen-raster a{height:380px}}
@media (max-width:520px){.reisen-raster{grid-template-columns:1fr}.reisen-raster a{height:340px}.reisen-alle{justify-content:flex-start}}
@media (prefers-reduced-motion:reduce){.reisen-alle a span{transition:none}}
</style>"""


ARTEN_CSS = """<style>.arten{background:#fff;padding:96px 0 104px}.arten .in{max-width:1280px;margin:0 auto;padding:0 40px;box-sizing:border-box}
.arten h2{font:400 clamp(40px,6vw,64px)/.95 'League Gothic','Arial Narrow',sans-serif;text-transform:uppercase;letter-spacing:.02em;margin:0 0 14px;color:#1F2933}
.arten .lead{max-width:34em;font-size:19px;color:#3E4C59;margin:0 0 56px}
.arten h3{font:700 15px/1.2 'Josefin Sans',sans-serif;text-transform:uppercase;letter-spacing:.08em;color:#A85A00;margin:0 0 22px;padding-top:18px;border-top:1px solid #D5DAE0}
.arten .wer{display:grid;grid-template-columns:repeat(4,minmax(0,1fr));gap:28px;margin-bottom:64px}
.arten .wer a{text-decoration:none;color:#1F2933;display:block}
.arten .wer .bild{aspect-ratio:2/3;overflow:hidden;border-radius:3px;margin-bottom:16px}
.arten .wer img{width:100%;height:100%;object-fit:cover;display:block;transition:transform .5s}.arten .wer a:hover img{transform:scale(1.04)}
.arten .wer b{font:400 30px/1 'League Gothic','Arial Narrow',sans-serif;text-transform:uppercase;letter-spacing:.03em;display:block;margin-bottom:8px}
.arten .wer p{margin:0;font-size:16px;line-height:1.5;color:#52606D}
.arten .was{display:grid;grid-template-columns:repeat(4,minmax(0,1fr));gap:32px 28px;margin-bottom:56px}
.arten .was a{display:flex;flex-direction:column;gap:14px;align-items:flex-start;text-decoration:none;color:#1F2933;padding:12px;border-radius:8px;transition:background .2s}
.arten .was a:hover{background:#F3F4F7}
.arten .was img{width:100%;max-width:200px;height:auto;aspect-ratio:1;border-radius:50%;object-fit:cover;flex:none;box-shadow:0 0 0 3px #fff,0 0 0 4px #E47B02}
.arten .was b{display:block;font-size:19px;line-height:1.2;margin-bottom:4px}.arten .was span span{font-size:14px;color:#52606D}
.arten .fuss{display:flex;gap:24px;align-items:center;flex-wrap:wrap}
.arten .fuss .btn{background:#E47B02;border:0;color:#1F2933;padding:16px 28px;border-radius:3px;text-decoration:none;font-weight:700;text-transform:uppercase;letter-spacing:.08em;font-size:15px}
.arten .fuss span{color:#3E4C59}
.arten a:focus-visible{outline:3px solid #E47B02;outline-offset:3px}
@media (prefers-reduced-motion:reduce){.arten .wer img{transition:none}}
@media(max-width:1000px){.arten .wer,.arten .was{grid-template-columns:repeat(2,minmax(0,1fr))}}
@media(max-width:560px){.arten{padding:64px 0 72px}.arten .in{padding:0 20px}.arten .wer{grid-template-columns:repeat(2,minmax(0,1fr));gap:24px 12px}.arten .wer b{font-size:24px}.arten .wer p{font-size:14px}.arten .was{grid-template-columns:repeat(2,minmax(0,1fr));gap:20px 12px}.arten .was a{padding:4px}.arten .was b{font-size:17px}}
</style>"""


RECHT_CSS = """<style>
.recht-kopf{background:#F3F4F7;border-bottom:1px solid #D5DAE0}
.recht-kopf .w{padding-top:72px;padding-bottom:0}
.recht-kopf .ueber{display:block;font-size:14px;font-weight:700;letter-spacing:.08em;text-transform:uppercase;color:#A85A00;margin-bottom:10px}
.recht-kopf h1{hyphens:auto;overflow-wrap:anywhere;font:400 clamp(34px,8.5vw,76px)/.95 'League Gothic','Arial Narrow',sans-serif;text-transform:uppercase;letter-spacing:.02em;margin:0 0 36px;color:#1F2933}
.recht-reiter{display:flex;gap:6px;flex-wrap:wrap}
.recht-reiter a{padding:12px 18px 14px;text-decoration:none;color:#3E4C59;font-weight:600;border-bottom:3px solid transparent}
.recht-reiter a:hover{color:#1F2933;border-bottom-color:#D5DAE0}
.recht-reiter a[aria-current]{color:#1F2933;border-bottom-color:#E47B02;background:#fff}
.recht{padding:64px 0 96px}
.recht.mit-verz{display:grid;grid-template-columns:240px minmax(0,1fr);gap:64px;align-items:start}
.recht-verz{position:sticky;top:24px;font-size:15px}
.recht-verz span{display:block;font-weight:700;font-size:13px;letter-spacing:.08em;text-transform:uppercase;color:#52606D;margin-bottom:10px}
.recht-verz ol{list-style:none;margin:0;padding:0;border-left:2px solid #D5DAE0}
.recht-verz a{display:block;padding:6px 0 6px 14px;margin-left:-2px;border-left:2px solid transparent;color:#3E4C59;text-decoration:none;line-height:1.35}
.recht-verz a:hover{color:#1F2933;border-left-color:#E47B02}
.recht-text{max-width:44em;font-size:17px;line-height:1.65;color:#1F2933}
.recht-text h2{display:flex;overflow-wrap:anywhere;hyphens:auto;gap:14px;align-items:baseline;font:400 30px/1.1 'League Gothic','Arial Narrow',sans-serif;text-transform:uppercase;letter-spacing:.03em;margin:48px 0 14px;scroll-margin-top:24px}
.recht-text h2:first-child{margin-top:0}
.recht-text h2 .nr{color:#E47B02;min-width:1.1em}
.recht-text p{margin:0 0 14px}
.recht-text .klausel{padding-left:52px;position:relative}
.recht-text .klausel strong{position:absolute;left:0;color:#A85A00;font-weight:700}
.recht-text ul{margin:0 0 14px;padding-left:22px}.recht-text li{margin-bottom:4px}
.recht-text a{color:#A85A00}
.recht a:focus-visible{outline:3px solid #E47B02;outline-offset:2px}
@media(max-width:900px){.recht.mit-verz{display:block}.recht-verz{position:static;margin-bottom:40px}.recht-kopf .w{padding-top:48px}.recht-text .klausel{padding-left:0}.recht-text .klausel strong{position:static;margin-right:6px}}
</style>"""


REISEART_CSS = """<style>
.ra-hero{min-height:56vh}
.ra-hero .ra-zurueck{display:inline-block;color:#fff;text-decoration:none;font-size:15px;border-bottom:2px solid #E47B02;margin-bottom:14px}
.ra-hero h1{font:400 clamp(48px,9vw,110px)/.9 'League Gothic','Arial Narrow',sans-serif;text-transform:uppercase;letter-spacing:.02em;margin:0 0 12px;overflow-wrap:anywhere}
.ra{padding:72px 0 96px}
.ra-intro{display:grid;grid-template-columns:minmax(0,1fr) 340px;gap:64px;align-items:start}
.ra-text p{font-size:21px;line-height:1.6;margin:0 0 20px;color:#1F2933;max-width:34em}
.ra-box{background:#1F2933;color:#fff;padding:28px;border-radius:3px}
.ra-box h2{font:400 32px/1 'League Gothic','Arial Narrow',sans-serif;text-transform:uppercase;letter-spacing:.03em;margin:0 0 12px}
.ra-box p{margin:0 0 18px;font-size:16px;line-height:1.5;color:#D5DAE0}
.ra-box .btn{display:inline-block;background:#E47B02;color:#1F2933;text-decoration:none;font-weight:700;text-transform:uppercase;letter-spacing:.08em;font-size:15px;padding:14px 24px;border-radius:3px;margin-bottom:16px}
.ra-box .ra-tel{margin:0}.ra-box .ra-tel a{color:#fff}
.ra-punkte{display:grid;grid-template-columns:repeat(3,minmax(0,1fr));gap:40px;margin:72px 0 88px;padding-top:40px;border-top:1px solid #D5DAE0}
.ra-punkte h3{font-size:19px;margin:0 0 8px;color:#1F2933}
.ra-punkte h3::before{content:"";display:block;width:32px;height:3px;background:#E47B02;margin-bottom:14px}
.ra-punkte p{margin:0;font-size:16px;line-height:1.6;color:#3E4C59}
.ra-wissen{margin:0 0 88px}.ra-wissen-raster{display:grid;grid-template-columns:repeat(2,minmax(0,1fr));gap:32px 56px}.ra-wissen h3{font-size:19px;margin:0 0 8px;color:#1F2933}.ra-wissen p{margin:0;font-size:17px;line-height:1.65;color:#3E4C59;max-width:36em}
.ra-h2{font:400 clamp(34px,5vw,48px)/1 'League Gothic','Arial Narrow',sans-serif;text-transform:uppercase;letter-spacing:.02em;margin:0 0 24px;color:#1F2933}
.ra-hinweis{color:#52606D;margin:16px 0 80px}
.ra-andere{display:flex;flex-wrap:wrap;gap:10px}
.ra-andere a{padding:10px 18px;border:1px solid #CBD2D9;border-radius:40px;text-decoration:none;color:#1F2933;font-size:15px}
.ra-andere a:hover{border-color:#E47B02}
.ra a:focus-visible,.ra-hero a:focus-visible{outline:3px solid #E47B02;outline-offset:3px}
.ra-kopf .w{padding-bottom:40px}
@media(max-width:900px){.ra-wissen-raster{grid-template-columns:1fr;gap:24px}.ra-intro{grid-template-columns:1fr;gap:32px}.ra-punkte{grid-template-columns:1fr;gap:28px}.ra-text p{font-size:19px}}
</style>"""


REISEZEIT_CSS = """<style>
.rz{max-width:1280px;margin:0 auto;box-sizing:border-box;padding:100px 40px;display:flex;flex-direction:column;gap:28px}
.rz h2{margin:0;font-weight:700;font-size:52px;line-height:1.05}
.rz-tabs{display:flex;flex-wrap:wrap;gap:6px}
.rz-panel{display:grid;grid-template-columns:minmax(0,1.1fr) minmax(0,1fr);gap:56px;border-top:1px solid #D5DAE0;padding-top:36px}
.rz-panel[hidden]{display:none}
.rz-saison{display:inline-block;font-size:14px;font-weight:700;padding:4px 10px;border-radius:3px;background:#FDEBD3;color:#A85A00;margin-bottom:12px}
.rz-saison.rz-nass{background:#E1ECF5;color:#2E5E86}
.rz-links h3{font-family:'League Gothic','Arial Narrow',sans-serif;font-weight:400;font-size:40px;line-height:1;text-transform:uppercase;letter-spacing:.02em;margin:0 0 16px}
.rz-links p{margin:0 0 14px;color:#3E4C59;font-size:18px;line-height:1.6;max-width:36em}
.rz-links .rz-gut{color:#1F2933}
.rz-links a{font-weight:700;color:#A85A00}
.rz-titel{display:block;font-weight:700;font-size:15px;color:#52606D;margin-bottom:10px}
.rz-rechts ul{list-style:none;margin:0;padding:0}
.rz-rechts li{display:grid;grid-template-columns:minmax(0,1.1fr) minmax(0,.9fr) minmax(0,1.2fr);gap:16px;align-items:center;padding:16px 0;border-bottom:1px solid #E4E7EB}
.rz-rechts small{display:block;font-size:13px;color:#52606D}
.rz-ort b{font-size:17px}
.rz-temp b{font-family:'League Gothic','Arial Narrow',sans-serif;font-weight:400;font-size:38px;line-height:1;color:#E47B02}
.rz-regen{display:flex;flex-direction:column;gap:6px}
.rz-balken{display:block;height:8px;border-radius:4px;background:#5B8DB8}
.rz-quelle{font-size:13px;color:#7B8794;margin:12px 0 0}
@media(max-width:900px){.rz{padding:64px 20px}.rz h2{font-size:40px}.rz-panel{grid-template-columns:1fr;gap:28px}.rz-rechts li{grid-template-columns:minmax(0,1fr) auto;}.rz-regen{grid-column:1 / -1}}
</style>"""


UEBER_CSS = """<style>
.ue-hero{min-height:64vh}
.ue{padding:80px 0 40px}
.ue h2{font:400 clamp(36px,5vw,52px)/1 'League Gothic','Arial Narrow',sans-serif;text-transform:uppercase;letter-spacing:.02em;margin:0 0 24px;color:#1F2933}
.ue-start{display:grid;grid-template-columns:minmax(0,5fr) minmax(0,7fr);gap:64px;align-items:center;margin-bottom:96px}
.ue-lova{margin:0}.ue-lova img{width:100%;aspect-ratio:4/5;object-fit:cover;object-position:center 20%;border-radius:3px;display:block}
.ue-lova figcaption,.ue-raster figcaption{font-size:14px;color:#52606D;margin-top:10px}
.ue-text p{font-size:20px;line-height:1.65;color:#1F2933;margin:0 0 18px;max-width:34em}
.ue-fotos{margin-bottom:96px}
.ue-raster{display:grid;grid-template-columns:repeat(4,minmax(0,1fr));gap:20px}
.ue-raster figure{margin:0}.ue-raster img{width:100%;aspect-ratio:4/3;object-fit:cover;border-radius:3px;display:block}
.ue-werte{background:#F9F9FB;margin:0 -40px 96px;padding:72px 40px}
.ue-karten{display:grid;grid-template-columns:repeat(3,minmax(0,1fr));gap:28px}
.ue-karten div{background:#fff;border:1px solid #E4E7EB;border-radius:3px;padding:32px}
.ue-wort{display:block;font:400 34px/1 'League Gothic','Arial Narrow',sans-serif;text-transform:uppercase;letter-spacing:.03em;color:#E47B02;margin-bottom:12px}
.ue-karten p{margin:0;font-size:17px;line-height:1.6;color:#3E4C59}
.ue-schritte{margin-bottom:56px}
.ue-schritte ol{margin:0;padding-left:24px;max-width:44em}.ue-schritte li{font-size:18px;line-height:1.6;margin-bottom:14px;color:#3E4C59}.ue-schritte b{color:#1F2933}
.ue-cta{position:relative;min-height:420px;display:flex;align-items:center;color:#fff;overflow:hidden}
.ue-cta img{position:absolute;inset:0;width:100%;height:100%;object-fit:cover}
.ue-cta::after{content:"";position:absolute;inset:0;background:rgba(31,41,51,.62)}
.ue-cta .w{position:relative;z-index:1;width:100%}
.ue-cta h2{font:400 clamp(40px,6vw,72px)/.95 'League Gothic','Arial Narrow',sans-serif;text-transform:uppercase;margin:0 0 10px}
.ue-cta p{font-size:19px;margin:0 0 24px}
.ue-cta-knopf{display:flex;flex-wrap:wrap;gap:24px;align-items:center}
.ue-cta .btn{background:#E47B02;color:#1F2933;padding:16px 28px;border-radius:3px;text-decoration:none;font-weight:700;text-transform:uppercase;letter-spacing:.08em}
.ue-tel{color:#fff;font-size:22px;font-weight:700;text-decoration:none}
@media(max-width:900px){.ue-start{grid-template-columns:1fr;gap:32px}.ue-raster{grid-template-columns:repeat(2,minmax(0,1fr))}.ue-karten{grid-template-columns:1fr}.ue-werte{margin:0 -20px 72px;padding:56px 20px}.ue-text p{font-size:18px}}
</style>"""


WARUM_ICONS = {
    "Seit 2013 auf Madagaskar spezialisiert": ("#F2B661",
        '<path d="M19 44c1.5-8 1-16-1-24h12c-2 8-2.5 16-1 24z"/><path d="M19 20c-3-3-7-4-10-3M21 20c-1-4-3-8-6-10M24 20V9M27 20c1-4 3-8 6-10M29 20c3-3 7-4 10-3M12 44h24"/>'
        '<circle cx="8" cy="16" r="3"/><circle cx="14" cy="9" r="3"/><circle cx="24" cy="7" r="3"/><circle cx="34" cy="9" r="3"/><circle cx="40" cy="16" r="3"/>'),
    "Team in Deutschland und in Madagaskar": ("#6FA3D1",
        '<circle cx="13" cy="15" r="4.5"/><path d="M5 31c0-6 16-6 16 0"/><circle cx="35" cy="15" r="4.5"/><path d="M27 31c0-6 16-6 16 0"/>'
        '<path d="M12 38q12 9 24 0" stroke-dasharray="2.5 3"/><path d="M33 35l3 3-4 1"/>'),
    "Jede Reise individuell geplant": ("#E08A7A",
        '<rect x="8" y="7" width="22" height="31" rx="2"/><path d="M13 15h12M13 21h12M13 27h7"/>'
        '<path d="M29 37l11-11 3.5 3.5-11 11-4.5 1z"/><path d="M37.5 28.5l3.5 3.5"/>'),
    "Begleitung vor Ort": ("#6FB08A",
        '<path d="M24 43S11 30 11 20a13 13 0 0 1 26 0c0 10-13 23-13 23z"/><circle cx="24" cy="17" r="3.5"/><path d="M18.5 27c0-4 11-4 11 0"/>'),
    "Fahrer und Lokalguides, die das Land kennen": ("#E47B02",
        '<path d="M5 31v-7l6-8h20l6 8h6v7h-4M15 31h14M9 31H5"/><path d="M13 24h22M23 16v8"/><path d="M12 12h18"/>'
        '<circle cx="12" cy="32" r="4"/><circle cx="33" cy="32" r="4"/>'),
}

# Ursprüngliche Veröffentlichungsdaten der Blogartikel (alte Website, Web-Archiv)
BLOG_DATUM = {
    "die-beschneidung-in-madagaskar": "2018-12-26",
    "mahajanga-und-seine-sehenswurdigkeiten": "2018-12-26",
    "iles-aux-nattes": "2018-12-26",
    "das-fest-der-unabhangigkeit-in-madagaskar-eine-feier-der-freiheit-und-kultur": "2024-06-14",
    "taolagnaro-fort-dauphin": "2024-09-10",
    "lokobe-das-letzte-urwaldgebiet-der-region-von-nosy-be": "2020-01-06",
    "mazana": "2019-09-05",
    "walbeobachtung-in-madagaskar": "2024-08-13",
    "madagaskar-reise": "2024-03-01",
    "kirindy-mitea": "2024-10-22",
    "das-fest-der-unabhangigkeit": "2018-12-23",
    "belo-sur-mer-madagaskar": "2024-09-18",
    "landestourismus": "2019-08-27",
    "nosy-be-und-sainte-marie-als-schonste-inseln-afrikas-bezeichnet": "2018-12-23",
    "beanka-mandrozo-und-maromizaha": "2018-12-23",
    "nosy-be-die-entwicklung-des-tourismus-fur-die-reisesaison-2018-2": "2018-12-23",
    "anja-reservat-in-madagaskar": "2018-12-23",
    "amoroni-onilahy-biodiversitat-im-sudwesten-madagaskars": "2017-12-26",
    "makay-madagaskar-in-der-schatzgrube-der-natur": "2016-12-26",
    "das-norden-madagaskars": "2018-12-23",
    "litschis-aus-madagaskar": "2018-12-26",
}
