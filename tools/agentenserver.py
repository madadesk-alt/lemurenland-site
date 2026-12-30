"""MCP-Server für KI-Assistenten (nur lesen): https://lemurenland.de/mcp

Beim Build entstehen:
- mcp-daten.json   Reisen, Reiseführer-Orte und praktische Infos als kleine Liste
- mcp.php          JSON-RPC nach dem Model Context Protocol (Streamable HTTP, ohne Sitzungen)
- /.well-known/mcp.json und /.well-known/mcp/server-card.json  Beschreibung des Servers
- .htaccess-Regel  /mcp -> mcp.php

Die Werkzeuge lesen nur, was ohnehin öffentlich auf der Website steht. Anfragen schickt der Server nicht ab.
"""
import json
import re
from pathlib import Path

DOMAIN = "https://lemurenland.de"
NAME = "lemurenland"
VERSION = "1.0.0"


def _md_kopf(md):
    t = md.read_text(encoding="utf-8")
    titel = re.search(r"^# (.+)$", t, re.M)
    kurz = re.search(r"^> (.+)$", t, re.M)
    return (titel.group(1).strip() if titel else ""), (kurz.group(1).strip() if kurz else "")


def _reisen(out):
    s = (out / "reisen" / "index.html").read_text(encoding="utf-8")
    a, b = s.find("<main"), s.find("</main>")
    reisen, gesehen = [], set()
    for m in re.finditer(r'<a href="/reisen/([a-z0-9-]+)/">.*?<span class="meta">([^<]*)</span><strong>([^<]*)</strong>'
                         r'(?:<span class="kurz">([^<]*)</span>)?', s[a:b], re.S):
        slug, meta, name, kurz = m.groups()
        if slug in gesehen:
            continue
        gesehen.add(slug)
        dauer, _, region = meta.partition(" · ")
        tage = int(re.match(r"\d+", dauer).group(0)) if re.match(r"\d+", dauer) else None
        seite = out / "reisen" / slug / "index.html"
        fakten = dict(re.findall(r"<span[^>]*>([^<]{2,30})</span><b>([^<]*)</b>", seite.read_text(encoding="utf-8"))) if seite.exists() else {}
        en = (out / "en" / "tours" / slug / "index.html").exists()
        reisen.append({"slug": slug, "name": name, "tage": tage, "region": region, "kurz": kurz or "",
                       "beste_reisezeit": fakten.get("Beste Reisezeit", ""), "start": fakten.get("Start", ""),
                       "unterwegs": fakten.get("Unterwegs", ""),
                       "url": f"{DOMAIN}/reisen/{slug}/", "url_en": f"{DOMAIN}/en/tours/{slug}/" if en else ""})
    return reisen


def _ordner(out, pfad):
    eintraege = []
    basis = out / pfad.strip("/")
    for md in sorted(basis.glob("*/index.md")):
        slug = md.parent.name
        titel, kurz = _md_kopf(md)
        if titel:
            eintraege.append({"slug": slug, "titel": titel, "kurz": kurz, "url": f"{DOMAIN}{pfad}{slug}/"})
    return eintraege


def _daten(out):
    return {
        "anbieter": {
            "name": "Lemurenland",
            "beschreibung": "Reisevermittlung aus Hagen am Teutoburger Wald für individuell geplante Reisen nach Madagaskar, "
                            "gegründet 2013 von Lova Sandkämper, mit einem Team in Deutschland und in Madagaskar.",
            "anfrage": DOMAIN + "/angebot-anfragen/",
            "telefon": "+49 5401 59554",
            "email": "info@lemurenland.de",
            "hinweise": ["Preise nennt Lemurenland im persönlichen Angebot, nicht auf der Website.",
                         "Inlandsflüge sind in keiner Rundreise enthalten.",
                         "Jede Reise ist ein Vorschlag und wird an Zeit und Wünsche angepasst."],
        },
        "reisen": _reisen(out),
        "reisefuehrer": _ordner(out, "/reisefuehrer/"),
        "praktische_infos": _ordner(out, "/praktische-infos/"),
    }


WERKZEUGE = [
    {"name": "reisen_suchen",
     "title": "Madagaskar-Reisen suchen",
     "description": "Sucht in den Madagaskar-Reisen von Lemurenland (Rundreisen, Kurzreisen, Ausflüge). "
                    "Filter nach Dauer in Tagen, Region oder Stichwort. Liefert Name, Dauer, Region, beste Reisezeit und Link. "
                    "Searches Lemurenland's Madagascar tours by length, region or keyword.",
     "inputSchema": {"type": "object", "properties": {
         "stichwort": {"type": "string", "description": "Wort im Namen, in der Region oder Beschreibung, z. B. Lemuren, Strand, Tsingy"},
         "tage_min": {"type": "integer", "minimum": 1},
         "tage_max": {"type": "integer", "minimum": 1},
         "region": {"type": "string", "description": "z. B. Norden, Süden, Osten, Westen, Hochland"}}},
     "annotations": {"readOnlyHint": True, "openWorldHint": False}},
    {"name": "reise_lesen",
     "title": "Reiseprogramm lesen",
     "description": "Gibt das vollständige Programm einer Reise als Markdown zurück (Tagesablauf, Leistungen, beste Reisezeit). "
                    "Returns the full itinerary of one tour.",
     "inputSchema": {"type": "object", "required": ["slug"], "properties": {
         "slug": {"type": "string", "description": "Kürzel aus reisen_suchen, z. B. nord-madagaskar"}}},
     "annotations": {"readOnlyHint": True, "openWorldHint": False}},
    {"name": "reisefuehrer_suchen",
     "title": "Orte im Reiseführer suchen",
     "description": "Sucht Orte, Nationalparks und Inseln im Madagaskar-Reiseführer von Lemurenland. "
                    "Searches places and national parks in the Madagascar travel guide.",
     "inputSchema": {"type": "object", "properties": {"stichwort": {"type": "string"}}},
     "annotations": {"readOnlyHint": True, "openWorldHint": False}},
    {"name": "praktische_infos_suchen",
     "title": "Praktische Reiseinfos suchen",
     "description": "Sucht in den praktischen Infos: Visum, Reisezeit, Sicherheit, Malaria, Geld, Trinkgeld, Packliste und mehr. "
                    "Searches practical travel information for Madagascar.",
     "inputSchema": {"type": "object", "properties": {"stichwort": {"type": "string"}}},
     "annotations": {"readOnlyHint": True, "openWorldHint": False}},
    {"name": "seite_lesen",
     "title": "Seite von lemurenland.de lesen",
     "description": "Gibt eine Seite von lemurenland.de als Markdown zurück, z. B. /reisefuehrer/isalo/ oder /praktische-infos/einreise-visum/. "
                    "Returns any page of lemurenland.de as Markdown.",
     "inputSchema": {"type": "object", "required": ["pfad"], "properties": {
         "pfad": {"type": "string", "description": "Pfad oder Adresse der Seite"}}},
     "annotations": {"readOnlyHint": True, "openWorldHint": False}},
    {"name": "anfrage_info",
     "title": "Wie man eine Reise anfragt",
     "description": "Kontakt und Weg zur Reiseanfrage bei Lemurenland. Der Server schickt selbst keine Anfrage ab. "
                    "How to request a tailor-made trip.",
     "inputSchema": {"type": "object", "properties": {}},
     "annotations": {"readOnlyHint": True, "openWorldHint": False}},
]

ANLEITUNG = ("Lemurenland ist eine deutsche Reisevermittlung für individuelle Madagaskar-Reisen. "
             "Nutzen Sie reisen_suchen und reise_lesen für Reisevorschläge, reisefuehrer_suchen für Orte und "
             "praktische_infos_suchen für Visum, Reisezeit oder Sicherheit. Preise stehen nicht auf der Website; "
             "für ein Angebot verweisen Sie auf " + DOMAIN + "/angebot-anfragen/. Antworten auf Deutsch oder Englisch.")

PHP = r'''<?php
// MCP-Server von lemurenland.de (nur lesen). Wird beim Build erzeugt, nicht von Hand ändern.
header('Access-Control-Allow-Origin: *');
header('Access-Control-Allow-Methods: POST, GET, OPTIONS');
header('Access-Control-Allow-Headers: Content-Type, Accept, Mcp-Protocol-Version, Mcp-Session-Id');
header('X-Robots-Tag: noindex');
if ($_SERVER['REQUEST_METHOD'] === 'OPTIONS') { http_response_code(204); exit; }
if ($_SERVER['REQUEST_METHOD'] === 'GET') {
  header('Content-Type: application/json; charset=utf-8');
  if (strpos($_SERVER['HTTP_ACCEPT'] ?? '', 'text/event-stream') !== false) { http_response_code(405); header('Allow: POST'); exit; }
  echo file_get_contents(__DIR__ . '/.well-known/mcp/server-card.json');
  exit;
}
if ($_SERVER['REQUEST_METHOD'] !== 'POST') { http_response_code(405); header('Allow: POST, GET, OPTIONS'); exit; }

$ROOT = __DIR__;
$DATEN = json_decode(file_get_contents($ROOT . '/mcp-daten.json'), true);
$WERKZEUGE = json_decode('__WERKZEUGE__', true);
$ANLEITUNG = '__ANLEITUNG__';
$VERSIONEN = ['2025-11-25', '2025-06-18', '2025-03-26', '2024-11-05'];

function klein($s) { return mb_strtolower((string)$s, 'UTF-8'); }
function passt($text, $wort) { return $wort === '' || mb_strpos(klein($text), klein($wort), 0, 'UTF-8') !== false; }
function text_ergebnis($t) { return ['content' => [['type' => 'text', 'text' => $t]]]; }
function json_ergebnis($d) {
  return ['content' => [['type' => 'text', 'text' => json_encode($d, JSON_UNESCAPED_UNICODE | JSON_UNESCAPED_SLASHES | JSON_PRETTY_PRINT)]],
          'structuredContent' => $d];
}
function fehler_ergebnis($t) { return ['content' => [['type' => 'text', 'text' => $t]], 'isError' => true]; }

function md_lesen($root, $pfad) {
  $pfad = preg_replace('#^https?://(www\.)?lemurenland\.de#i', '', trim((string)$pfad));
  $pfad = '/' . trim(parse_url($pfad, PHP_URL_PATH) ?? '', '/');
  if (!preg_match('#^[a-z0-9/_-]*$#', $pfad) || strpos($pfad, '..') !== false) return null;
  $datei = $root . ($pfad === '/' ? '' : $pfad) . '/index.md';
  $echt = realpath($datei);
  if ($echt === false || strpos($echt, realpath($root)) !== 0) return null;
  return file_get_contents($echt);
}

function werkzeug($name, $a, $DATEN, $ROOT) {
  switch ($name) {
    case 'reisen_suchen':
      $wort = trim($a['stichwort'] ?? ''); $reg = trim($a['region'] ?? '');
      $min = isset($a['tage_min']) ? (int)$a['tage_min'] : 0; $max = isset($a['tage_max']) ? (int)$a['tage_max'] : 999;
      $treffer = [];
      foreach ($DATEN['reisen'] as $r) {
        if ($r['tage'] !== null && ($r['tage'] < $min || $r['tage'] > $max)) continue;
        if (!passt($r['region'], $reg)) continue;
        if (!passt($r['name'] . ' ' . $r['region'] . ' ' . $r['kurz'] . ' ' . $r['slug'], $wort)) continue;
        $treffer[] = $r;
      }
      return json_ergebnis(['anzahl' => count($treffer), 'reisen' => $treffer, 'hinweis' => $DATEN['anbieter']['hinweise']]);
    case 'reise_lesen':
      $slug = preg_replace('#[^a-z0-9-]#', '', (string)($a['slug'] ?? ''));
      $md = $slug ? md_lesen($ROOT, '/reisen/' . $slug . '/') : null;
      return $md === null ? fehler_ergebnis('Reise nicht gefunden. Nutzen Sie reisen_suchen für die Kürzel.') : text_ergebnis($md);
    case 'reisefuehrer_suchen':
    case 'praktische_infos_suchen':
      $liste = $DATEN[$name === 'reisefuehrer_suchen' ? 'reisefuehrer' : 'praktische_infos'];
      $wort = trim($a['stichwort'] ?? '');
      $treffer = array_values(array_filter($liste, function ($e) use ($wort) { return passt($e['titel'] . ' ' . $e['kurz'] . ' ' . $e['slug'], $wort); }));
      return json_ergebnis(['anzahl' => count($treffer), 'seiten' => $treffer, 'tipp' => 'Mit seite_lesen den ganzen Text abrufen.']);
    case 'seite_lesen':
      $md = md_lesen($ROOT, $a['pfad'] ?? '');
      return $md === null ? fehler_ergebnis('Seite nicht gefunden. Pfade wie /reisen/, /reisefuehrer/isalo/ oder /praktische-infos/faq/ funktionieren.') : text_ergebnis($md);
    case 'anfrage_info':
      return json_ergebnis($DATEN['anbieter']);
  }
  return null;
}

function antwort($nachricht, $DATEN, $ROOT, $WERKZEUGE, $ANLEITUNG, $VERSIONEN) {
  if (!is_array($nachricht) || ($nachricht['jsonrpc'] ?? '') !== '2.0' || !isset($nachricht['method'])) {
    return ['jsonrpc' => '2.0', 'id' => $nachricht['id'] ?? null, 'error' => ['code' => -32600, 'message' => 'Invalid Request']];
  }
  if (!array_key_exists('id', $nachricht)) return null; // Benachrichtigung
  $id = $nachricht['id']; $p = $nachricht['params'] ?? [];
  switch ($nachricht['method']) {
    case 'initialize':
      $gewuenscht = $p['protocolVersion'] ?? $VERSIONEN[0];
      $r = ['protocolVersion' => in_array($gewuenscht, $VERSIONEN, true) ? $gewuenscht : $VERSIONEN[0],
            'capabilities' => ['tools' => ['listChanged' => false]],
            'serverInfo' => ['name' => '__NAME__', 'title' => 'Lemurenland: Madagaskar-Reisen', 'version' => '__VERSION__',
                             'websiteUrl' => 'https://lemurenland.de/'],
            'instructions' => $ANLEITUNG];
      break;
    case 'ping': $r = new stdClass(); break;
    case 'tools/list': $r = ['tools' => $WERKZEUGE]; break;
    case 'tools/call':
      $r = werkzeug($p['name'] ?? '', is_array($p['arguments'] ?? null) ? $p['arguments'] : [], $DATEN, $ROOT);
      if ($r === null) return ['jsonrpc' => '2.0', 'id' => $id, 'error' => ['code' => -32602, 'message' => 'Unknown tool']];
      break;
    case 'resources/list': $r = ['resources' => []]; break;
    case 'prompts/list': $r = ['prompts' => []]; break;
    default: return ['jsonrpc' => '2.0', 'id' => $id, 'error' => ['code' => -32601, 'message' => 'Method not found']];
  }
  return ['jsonrpc' => '2.0', 'id' => $id, 'result' => $r];
}

$roh = file_get_contents('php://input');
if (strlen($roh) > 100000) { http_response_code(413); exit; }
$eingang = json_decode($roh, true);
header('Content-Type: application/json; charset=utf-8');
if ($eingang === null) {
  echo json_encode(['jsonrpc' => '2.0', 'id' => null, 'error' => ['code' => -32700, 'message' => 'Parse error']]); exit;
}
$liste = (is_array($eingang) && array_keys($eingang) === range(0, count($eingang) - 1)) ? $eingang : null;
if ($liste !== null) {
  $aus = [];
  foreach (array_slice($liste, 0, 20) as $n) { $x = antwort($n, $DATEN, $ROOT, $WERKZEUGE, $ANLEITUNG, $VERSIONEN); if ($x !== null) $aus[] = $x; }
  if (!$aus) { http_response_code(202); exit; }
  echo json_encode($aus, JSON_UNESCAPED_UNICODE | JSON_UNESCAPED_SLASHES); exit;
}
$x = antwort($eingang, $DATEN, $ROOT, $WERKZEUGE, $ANLEITUNG, $VERSIONEN);
if ($x === null) { http_response_code(202); exit; }
echo json_encode($x, JSON_UNESCAPED_UNICODE | JSON_UNESCAPED_SLASHES);
'''


def _php_string(s):
    return s.replace("\\", "\\\\").replace("'", "\\'")


def anwenden(out):
    out = Path(out)
    if not (out / "reisen" / "index.html").exists():
        return
    daten = _daten(out)
    (out / "mcp-daten.json").write_text(json.dumps(daten, ensure_ascii=False), encoding="utf-8")
    php = (PHP.replace("__WERKZEUGE__", _php_string(json.dumps(WERKZEUGE, ensure_ascii=False)))
              .replace("__ANLEITUNG__", _php_string(ANLEITUNG))
              .replace("__NAME__", NAME).replace("__VERSION__", VERSION))
    (out / "mcp.php").write_text(php, encoding="utf-8")
    karte = {
        "$schema": "https://static.modelcontextprotocol.io/schemas/mcp-server-card/v1.json",
        "name": "de.lemurenland/madagaskar-reisen",
        "title": "Lemurenland: Madagaskar-Reisen",
        "description": "Madagaskar-Reisen, Reiseführer und praktische Reiseinfos von Lemurenland (nur lesen). "
                       "Madagascar tours, travel guide and practical travel info from Lemurenland (read-only).",
        "version": VERSION,
        "websiteUrl": DOMAIN + "/",
        "remotes": [{"type": "streamable-http", "url": DOMAIN + "/mcp"}],
        "authentication": {"required": False},
        "capabilities": {"tools": {"listChanged": False}},
        "tools": [{"name": w["name"], "title": w["title"], "description": w["description"]} for w in WERKZEUGE],
        "contact": {"email": "info@lemurenland.de", "url": DOMAIN + "/angebot-anfragen/"},
    }
    wk = out / ".well-known"
    (wk / "mcp").mkdir(parents=True, exist_ok=True)
    text = json.dumps(karte, ensure_ascii=False, indent=2)
    (wk / "mcp" / "server-card.json").write_text(text, encoding="utf-8")
    (wk / "mcp.json").write_text(text, encoding="utf-8")
    ht = out / ".htaccess"
    if ht.exists():
        s = ht.read_text(encoding="utf-8")
        if "mcp.php" not in s:
            regel = ("\n# MCP-Server für KI-Assistenten\nRewriteRule ^mcp/?$ /mcp.php [L,QSA]\n"
                     "<Files \"mcp-daten.json\">\nHeader set X-Robots-Tag \"noindex\"\n</Files>\n")
            s = s.replace("RewriteEngine On\n", "RewriteEngine On\n" + regel, 1) if "RewriteEngine On\n" in s else s + regel
            ht.write_text(s, encoding="utf-8")
    llms = out / "llms.txt"
    if llms.exists():
        s = llms.read_text(encoding="utf-8")
        if "/mcp" not in s:
            s = s.replace("\n\n## ", f"\n\nMCP-Server (nur lesen, Streamable HTTP): {DOMAIN}/mcp\n\n## ", 1)
            llms.write_text(s, encoding="utf-8")
