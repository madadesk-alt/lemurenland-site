"""Suchmaschinen-Titel der Reiseseiten und Alternativtexte der Reisekarten."""
import html
import re

# Pfad-Kürzel: (deutscher Titel, englischer Titel)
REISEN = {
    "chamaeleon-reise": ("Chamäleon-Reise Madagaskar: 13 Tage Reptilien und Frösche", "Madagascar chameleon tour: 13 days of reptiles and frogs"),
    "orchideenreise": ("Orchideenreise Madagaskar: 14 Tage Regenwald und Hochland", "Madagascar orchid tour: 14 days of rainforest and highlands"),
    "vogelreise": ("Vogelreise Madagaskar: 16 Tage Vogelbeobachtung", "Madagascar birding tour: 16 days of birdwatching"),
    "allee-der-baobabs": ("Allee der Baobabs: Tagesausflug ab Morondava", "Avenue of the Baobabs: day trip from Morondava"),
    "ambohimanga": ("Ambohimanga: Tagesausflug zum Königshügel", "Ambohimanga: day trip to the royal hill"),
    "ampefy-itasy": ("Ampefy und Itasy-See: Tagesausflug ab Tana", "Ampefy and Lake Itasy: day trip from Tana"),
    "andasibe-kurzreise": ("Andasibe Kurzreise: 2 Tage bei den Indris", "Andasibe short trip: 2 days with the indris"),
    "andringitra-trekking": ("Andringitra Trekking: 5 Tage zum Pic Boby", "Andringitra trekking: 5 days to Pic Boby"),
    "anja-ambalavao": ("Anja und Ambalavao: Kattas und Zebumarkt", "Anja and Ambalavao: lemurs and zebu market"),
    "antananarivo-stadttag": ("Antananarivo Stadtführung: ein Tag in Tana", "Antananarivo city tour: one day in Tana"),
    "antsirabe-tritriva": ("Antsirabe und Tritriva-See: 2 Tage Hochland", "Antsirabe and Lake Tritriva: 2 days"),
    "fort-dauphin-berenty": ("Fort Dauphin und Berenty: 4 Tage im Süden", "Fort Dauphin and Berenty: 4 days in the south"),
    "grosse-rundreise": ("Madagaskar Rundreise 3 Wochen: die große Tour in 21 Tagen", "Madagascar round trip: 21 days across the island"),
    "hochzeitsreise": ("Madagaskar Hochzeitsreise: 12 Tage Regenwald und Nosy Be", "Madagascar honeymoon: 12 days, rainforest and Nosy Be"),
    "ifaty-riff": ("Ifaty: Tagesausflug zu Riff und Dornenwald", "Ifaty: day trip to the reef and spiny forest"),
    "isalo-kurzreise": ("Isalo Nationalpark: 2 Tage Canyons und Naturbecken", "Isalo National Park: 2 days of canyons and pools"),
    "kirindy": ("Kirindy-Wald: 2 Tage Trockenwald und Lemuren", "Kirindy forest: 2 days of dry forest and lemurs"),
    "lemuren-naturreise": ("Lemuren-Reise Madagaskar: 14 Tage Naturreise", "Madagascar lemur tour: a 14-day nature trip"),
    "madaschleife": ("Madagaskar Westküste: 7 Tage Morondava bis Ifaty", "Madagascar west coast: 7 days, Morondava to Ifaty"),
    "mahajanga-ankarafantsika": ("Mahajanga und Ankarafantsika: 4 Tage Nordwesten", "Mahajanga and Ankarafantsika: 4 days"),
    "makay-sued-nach-nord": ("Makay Expedition: 16 Tage Trekking durch die Canyons", "Makay expedition: 16 days trekking the canyons"),
    "masoala": ("Masoala und Nosy Mangabe: 7 Tage Regenwald", "Masoala and Nosy Mangabe: 7 days of rainforest"),
    "montagne-d-ambre": ("Montagne d’Ambre: Tagesausflug in den Bergregenwald", "Montagne d’Ambre: day trip to the rainforest"),
    "nord-madagaskar": ("Nord-Madagaskar Rundreise: 12 Tage Tsingy und Nosy Be", "Northern Madagascar tour: 12 days, Tsingy and Nosy Be"),
    "nosy-be": ("Nosy Be Reise: 5 Tage Inseln und Lokobe", "Nosy Be trip: 5 days of islands and Lokobe"),
    "nosy-iranja": ("Nosy Iranja: Tagesausflug zur Schildkröteninsel", "Nosy Iranja: day trip to turtle island"),
    "nosy-komba-tanikely": ("Nosy Komba und Tanikely: Tagesausflug ab Nosy Be", "Nosy Komba and Tanikely: day trip from Nosy Be"),
    "ost-und-sued-madagaskar": ("Madagaskar Rundreise: 15 Tage Osten und Süden", "Madagascar round trip: 15 days east and south"),
    "osten-und-sainte-marie": ("Ost-Madagaskar: 11 Tage Pangalanes und Sainte-Marie", "Eastern Madagascar: 11 days, Pangalanes and Sainte-Marie"),
    "rn7-und-anakao": ("RN7 Rundreise: 12 Tage von Tana bis Anakao", "RN7 road trip: 12 days from Tana to Anakao"),
    "sainte-marie-wale": ("Wale beobachten auf Sainte-Marie: 2 Tage", "Whale watching on Sainte-Marie: 2 days"),
    "smaragdmeer": ("Smaragdmeer: Tagesausflug ab Diego Suarez", "Emerald Sea: day trip from Diego Suarez"),
    "sued-madagaskar": ("Süd-Madagaskar Rundreise: 13 Tage RN7 und Isalo", "Southern Madagascar tour: 13 days, RN7 and Isalo"),
    "tiefer-sueden": ("Tiefer Süden: 9 Tage von Anakao bis Fort Dauphin", "Deep south: 9 days from Anakao to Fort Dauphin"),
    "tsingy-rouges": ("Tsingy Rouges: Tagesausflug ab Diego Suarez", "Tsingy Rouges: day trip from Diego Suarez"),
    "tsingy-und-fluss": ("Tsingy de Bemaraha: 11 Tage mit Flussfahrt", "Tsingy de Bemaraha: 11 days with a river trip"),
    "tsiribihina": ("Tsiribihina Flussfahrt: 3 Tage im Boot", "Tsiribihina river trip: 3 days by boat"),
    "wandern-im-hochland": ("Wandern in Madagaskar: 13 Tage Tsaranoro bis Isalo", "Hiking in Madagascar: 13 days, Tsaranoro to Isalo"),
    "west-madagaskar": ("West-Madagaskar Rundreise: 11 Tage Baobabs und Tsingy", "Western Madagascar tour: 11 days, baobabs and Tsingy"),
    "zafimaniry": ("Zafimaniry Trekking: 8 Tage zu Fuß im Hochland", "Zafimaniry trekking: 8 days on foot in the highlands"),
    "zug-nach-manakara": ("Zug nach Manakara: 11 Tage Hochland und Ostküste", "Train to Manakara: 11 days, highlands and east coast"),
}


def _mit_marke(t):
    return t + " | Lemurenland" if len(t) + 14 <= 62 else t


def titel():
    out = {}
    for kurz, (de, en) in REISEN.items():
        out[f"/reisen/{kurz}/"] = _mit_marke(de)
        out[f"/en/tours/{kurz}/"] = _mit_marke(en)
    return out


def _text(teil):
    t = re.sub(r"<[^>]+>", " ", teil)
    return " ".join(html.unescape(t).split())


def alt_texte(s):
    """Leere Alternativtexte in verlinkten Karten mit der Überschrift der Karte füllen."""
    if 'alt=""' not in s:
        return s

    def karte(m):
        a = m.group(0)
        if 'alt=""' not in a:
            return a
        kopf = re.search(r"<(strong|h2|h3|h4|b)\b[^>]*>(.*?)</\1>", a, re.S)
        name = _text(kopf.group(2)) if kopf else ""
        if not name:
            return a
        meta = re.search(r'<span class="meta">(.*?)</span>', a, re.S)
        zusatz = _text(meta.group(1)).replace(" · ", ", ") if meta else ""
        alt = name + (f" ({zusatz})" if zusatz else "")
        return a.replace('alt=""', f'alt="{html.escape(alt, quote=True)}"', 1)

    s = re.sub(r"<a\b[^>]*>.*?</a>", karte, s, flags=re.S)
    s = re.sub(r'<aside class="reise-tipp">.*?</aside>', karte, s, flags=re.S)

    def hero(m):
        h1 = re.search(r"<h1[^>]*>(.*?)</h1>", m.group(0), re.S)
        name = _text(h1.group(1)) if h1 else ""
        if not name:
            return m.group(0)
        return m.group(0).replace('alt=""', f'alt="{html.escape(name, quote=True)}"', 1)

    return re.sub(r'<section class="artikel-hero[^"]*">.*?</section>', hero, s, flags=re.S)
