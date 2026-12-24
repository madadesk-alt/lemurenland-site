"""FAQ-Seite unter /praktische-infos/faq/ (DE) und /en/practical-info/faq/ (EN)."""
import html
import json
import re

P = "/praktische-infos/"

FAQ = {
    "de": dict(
        titel="Häufige Fragen zu Madagaskar-Reisen",
        h1="Häufige Fragen",
        intro="Kurze Antworten auf die Fragen, die Reisende vor einer Madagaskar-Reise am häufigsten stellen. "
              "Zu jedem Thema führt ein Link zum ausführlichen Ratgeber.",
        beschreibung="Häufige Fragen zu Madagaskar-Reisen: Visum, Malaria, Reisezeit, Geld, Sicherheit, Straßen, Flüge und die Planung mit Lemurenland.",
        mehr="Mehr dazu",
        cta_t="Ihre Frage ist nicht dabei?",
        cta="Schreiben Sie uns oder rufen Sie an. Wir antworten persönlich.",
        cta_b="Frage stellen",
        gruppen=[
            ("Reiseplanung", [
                ("Wann ist die beste Reisezeit für Madagaskar?",
                 "Für die meisten Regionen die Trockenzeit von Mai bis Oktober. Der Osten ist zwischen Juli und November am trockensten, der Westen zwischen Juli und September. Von Dezember bis April ist Regen- und Zyklonzeit.",
                 "beste-reisezeit/"),
                ("Wie viele Tage brauche ich?",
                 "Für eine erste Reise empfehlen wir mindestens zwei Wochen. In zehn bis zwölf Tagen sehen Sie eine Region gründlich, in drei Wochen schaffen Sie eine echte Rundreise.",
                 "wie-viele-tage-madagaskar/"),
                ("Welche Region eignet sich für die erste Reise?",
                 "Für Lemuren bei wenig Zeit der Osten mit Andasibe, für die abwechslungsreichste Strecke die RN7 in den Süden, für Baobabs und Tsingy der Westen, für Inseln und Strände der Norden.",
                 "erste-madagaskar-reise-welche-region/"),
                ("Kann man in der Regenzeit reisen?",
                 "Ja, aber mit Einschränkungen. Zwischen Dezember und April sind Pisten im Westen und Süden teils kaum befahrbar, und Zyklone können Pläne ändern. Planen Sie Puffer ein.",
                 "zyklonsaison/"),
                ("Ist Madagaskar etwas für Familien mit Kindern?",
                 "Ja, mit kurzen Fahrstrecken und guter Gesundheitsvorsorge. Osten und Norden eignen sich besonders.",
                 "mit-kindern/"),
            ]),
            ("Einreise und Gesundheit", [
                ("Brauche ich ein Visum?",
                 "Ja. Deutsche bekommen ein e-Visum online oder ein Visum bei der Ankunft am Flughafen, je nach Dauer für 30 bis 50 Euro. Der Reisepass muss noch sechs Monate über das Reiseende hinaus gültig sein.",
                 "einreise-visum/"),
                ("Gibt es Malaria auf Madagaskar?",
                 "Ja, außerhalb von Antananarivo auf der ganzen Insel. Lassen Sie sich vor der Reise reisemedizinisch beraten, auch zu Impfungen.",
                 "malaria-impfungen/"),
                ("Welche Versicherung brauche ich?",
                 "Vor allem eine Auslandsreisekrankenversicherung mit Rücktransport. Die gesetzliche Krankenkasse zahlt in Madagaskar nicht, und bei ernsten Notfällen ist eine Evakuierung nötig.",
                 "reiseversicherung-madagaskar/"),
                ("Kann man das Leitungswasser trinken?",
                 "Nein, auch nicht im Hotel. Trinken Sie verschlossenes Flaschenwasser und verzichten Sie auf Eiswürfel.",
                 "essen-trinkwasser/"),
                ("Wie sicher ist Madagaskar?",
                 "Die Lage hat sich nach den Protesten von 2025 beruhigt. Das Auswärtige Amt rät, nachts nicht zu fahren und in Antananarivo auf Wertsachen zu achten, und warnt vor einigen Orten.",
                 "sicherheit/"),
            ]),
            ("Geld und Kosten", [
                ("Welche Währung gilt, und wie bezahle ich?",
                 "Der Ariary. Ein Euro entsprach Ende 2026 etwa 5.000 Ariary. Bargeld in Euro tauschen Sie am Flughafen oder in der Stadt, Geldautomaten funktionieren nicht immer, Karten werden vor allem in größeren Hotels angenommen.",
                 "geld-ariary/"),
                ("Wie viel Trinkgeld ist üblich?",
                 "Trinkgeld für Fahrer, Guides und Personal ist üblich. Die Beträge, die Veranstalter nennen, gehen weit auseinander; im Ratgeber finden Sie Richtwerte.",
                 "trinkgeld/"),
                ("Was kostet der Eintritt in die Nationalparks?",
                 "Für ausländische Erwachsene je nach Park 55.000 oder 65.000 Ariary, bezahlt in bar am Eingang. Ein lokaler Guide ist Pflicht.",
                 "nationalparks/"),
            ]),
            ("Unterwegs", [
                ("Wie komme ich aus Deutschland nach Madagaskar?",
                 "Es gibt keinen Direktflug. Üblich sind Verbindungen über Paris, Addis Abeba oder Istanbul, die Reise dauert etwa 14 bis 27 Stunden.",
                 "anreise-fluege-deutschland-madagaskar/"),
                ("Wie lange dauern die Fahrten im Land?",
                 "Länger, als die Karte vermuten lässt. Viele Straßen sind Pisten, und gefahren wird nur bei Tageslicht. Inlandsflüge sparen Zeit, sind aber oft verspätet.",
                 "reisezeiten-strasse/"),
                ("Funktioniert mein Handy?",
                 "Mit einer lokalen SIM-Karte von Yas, Orange oder Airtel, erhältlich schon am Flughafen gegen Vorlage des Passes. In Städten gibt es 4G, auf dem Land ist das Netz schwach.",
                 "sim-karte-internet/"),
                ("Brauche ich einen Steckdosenadapter?",
                 "Meist nicht. Es gibt 220 Volt, und deutsche Stecker passen in die üblichen Steckdosen. Stromausfälle kommen vor, eine Powerbank hilft.",
                 "strom-steckdosen/"),
                ("Wo kann man gut baden?",
                 "Rund um Nosy Be, auf Sainte-Marie und in den Lagunen von Ifaty und Anakao. An der offenen Ostküste ist das Meer an vielen Stellen gefährlich.",
                 "baden-straende-madagaskar/"),
                ("Was darf ich als Souvenir mitnehmen?",
                 "Vanille bis 2 Kilogramm, Edelsteine und Edelholz nur mit Beleg. Tiere, Muscheln, Korallen und Pflanzen bleiben im Land.",
                 "souvenirs-zoll-madagaskar/"),
            ]),
            ("Reisen mit Lemurenland", [
                ("Wie läuft die Planung mit Lemurenland ab?",
                 "Sie schreiben uns über das Anfrageformular, per WhatsApp oder rufen an. Wir antworten persönlich und planen die Reise mit Ihnen, mit unserem Team in Deutschland und in Madagaskar.",
                 None),
                ("Kann ich eine Reise aus dem Programm anpassen?",
                 "Ja. Jede Reise auf unserer Seite ist ein Vorschlag, den wir an Ihre Zeit, Ihr Tempo und Ihre Wünsche anpassen.",
                 None),
                ("Was kostet eine Reise?",
                 "Das hängt von Dauer, Route, Unterkünften und Reisezeit ab. Den Preis nennen wir Ihnen in Ihrem persönlichen Angebot.",
                 None),
            ]),
        ],
    ),
    "en": dict(
        titel="Frequently asked questions about travelling to Madagascar",
        h1="Frequently asked questions",
        intro="Short answers to the questions travellers ask most often before a trip to Madagascar. "
              "Each topic links to the full guide.",
        beschreibung="FAQ about travelling to Madagascar: visa, malaria, best time to go, money, safety, roads, flights and planning with Lemurenland.",
        mehr="Read more",
        cta_t="Your question is not here?",
        cta="Write to us or give us a call. We reply personally.",
        cta_b="Ask a question",
        gruppen=[
            ("Planning", [
                ("When is the best time to visit Madagascar?",
                 "For most regions the dry season from May to October. The east is driest between July and November, the west between July and September. December to April is the rainy and cyclone season.",
                 "beste-reisezeit/"),
                ("How many days do I need?",
                 "For a first trip we recommend at least two weeks. In ten to twelve days you see one region properly; three weeks allow a real round trip.",
                 "wie-viele-tage-madagaskar/"),
                ("Which region suits a first trip?",
                 "For lemurs with little time, the east around Andasibe; for the most varied route, the RN7 to the south; for baobabs and tsingy, the west; for islands and beaches, the north.",
                 "erste-madagaskar-reise-welche-region/"),
                ("Can I travel in the rainy season?",
                 "Yes, with limits. Between December and April some tracks in the west and south are barely passable, and cyclones can change plans. Build in buffer days.",
                 "zyklonsaison/"),
                ("Is Madagascar suitable for families with children?",
                 "Yes, with short drives and good health preparation. The east and the north are especially suitable.",
                 "mit-kindern/"),
            ]),
            ("Entry and health", [
                ("Do I need a visa?",
                 "Yes. You can get an e-visa online or a visa on arrival at the airport, costing 30 to 50 euros depending on the length of stay. Your passport must be valid for six months beyond the end of your trip.",
                 "einreise-visum/"),
                ("Is there malaria in Madagascar?",
                 "Yes, across the whole island outside Antananarivo. Get travel health advice before you go, including on vaccinations.",
                 "malaria-impfungen/"),
                ("What insurance do I need?",
                 "Above all, travel health insurance that includes repatriation. German statutory health insurance does not pay in Madagascar, and serious emergencies require evacuation.",
                 "reiseversicherung-madagaskar/"),
                ("Can I drink the tap water?",
                 "No, not even in hotels. Drink sealed bottled water and avoid ice cubes.",
                 "essen-trinkwasser/"),
                ("How safe is Madagascar?",
                 "The situation has calmed down since the 2025 protests. The German Foreign Office advises against driving at night and to watch your valuables in Antananarivo, and warns against a few places.",
                 "sicherheit/"),
            ]),
            ("Money and costs", [
                ("What is the currency, and how do I pay?",
                 "The ariary. At the end of 2026 one euro was worth about 5,000 ariary. You change euro cash at the airport or in town; ATMs do not always work, and cards are mainly accepted in larger hotels.",
                 "geld-ariary/"),
                ("How much should I tip?",
                 "Tipping drivers, guides and staff is customary. Amounts given by tour operators vary widely; the guide has reference values.",
                 "trinkgeld/"),
                ("What do national park fees cost?",
                 "For foreign adults 55,000 or 65,000 ariary depending on the park, paid in cash at the entrance. A local guide is compulsory.",
                 "nationalparks/"),
            ]),
            ("Getting around", [
                ("How do I get to Madagascar from Germany?",
                 "There is no direct flight. Usual connections run via Paris, Addis Ababa or Istanbul, and the journey takes about 14 to 27 hours.",
                 "anreise-fluege-deutschland-madagaskar/"),
                ("How long do journeys take within the country?",
                 "Longer than the map suggests. Many roads are tracks, and people only drive in daylight. Domestic flights save time but are often delayed.",
                 "reisezeiten-strasse/"),
                ("Will my phone work?",
                 "With a local SIM card from Yas, Orange or Airtel, available at the airport on showing your passport. Towns have 4G; in the countryside the signal is weak.",
                 "sim-karte-internet/"),
                ("Do I need a plug adapter?",
                 "Usually not. The supply is 220 volts and German plugs fit the usual sockets. Power cuts happen, so a power bank helps.",
                 "strom-steckdosen/"),
                ("Where can I swim?",
                 "Around Nosy Be, on Sainte-Marie and in the lagoons of Ifaty and Anakao. On the open east coast the sea is dangerous in many places.",
                 "baden-straende-madagaskar/"),
                ("What souvenirs may I take home?",
                 "Vanilla up to 2 kilograms; gemstones and precious wood only with a receipt or certificate. Animals, shells, corals and plants stay in the country.",
                 "souvenirs-zoll-madagaskar/"),
            ]),
            ("Travelling with Lemurenland", [
                ("How does planning with Lemurenland work?",
                 "You write to us via the enquiry form or WhatsApp, or give us a call. We reply personally and plan the trip with you, with our team in Germany and in Madagascar.",
                 None),
                ("Can I adapt a tour from your programme?",
                 "Yes. Every tour on our site is a suggestion that we adapt to your time, your pace and your wishes.",
                 None),
                ("What does a trip cost?",
                 "That depends on the length, route, accommodation and season. We give you the price in your personal quote.",
                 None),
            ]),
        ],
    ),
}

CSS = """<style>
.faq-intro{max-width:46em;font-size:18px;color:#3E4C59;margin:0 0 10px}
.faq-gruppe{margin:40px 0 0}
.faq-gruppe>h2{font-size:24px;margin:0 0 14px;padding-bottom:8px;border-bottom:2px solid #E47B02;display:inline-block}
.faq details{border-bottom:1px solid #E4E7EB;max-width:52em}
.faq summary{cursor:pointer;list-style:none;padding:16px 36px 16px 0;font-weight:700;font-size:18px;color:#1F2933;position:relative}
.faq summary::-webkit-details-marker{display:none}
.faq summary::after{content:"+";position:absolute;right:6px;top:12px;font-size:24px;color:#E47B02;font-weight:400}
.faq details[open] summary::after{content:"\\2212"}
.faq summary:focus-visible{outline:3px solid #E47B02;outline-offset:2px}
.faq details p{margin:0 0 16px;color:#3E4C59;line-height:1.6}
.faq details a{color:#B45F00;font-weight:600}
.faq-cta{margin:46px 0 56px;padding:26px 28px;background:#1F2933;color:#F3F4F7;border-radius:3px;display:flex;flex-wrap:wrap;gap:18px;align-items:center;justify-content:space-between}
.faq-cta h2{margin:0 0 6px;color:#fff;font-size:22px}.faq-cta p{margin:0}
.faq-cta a{background:#E47B02;color:#1F2933;padding:14px 24px;border-radius:3px;text-decoration:none;font-weight:700;text-transform:uppercase;letter-spacing:.08em;font-size:14px}
</style>
"""


def seite_html(seite, en=False):
    sp = "en" if en else "de"
    f = FAQ[sp]
    gruppen = ""
    eintraege = []
    for name, fragen in f["gruppen"]:
        teile = ""
        for frage, antwort, link in fragen:
            mehr = (' <a href="%s%s">%s</a>' % (P, link, f["mehr"])) if link else ""
            teile += "<details><summary>%s</summary><p>%s%s</p></details>" % (html.escape(frage), html.escape(antwort), mehr)
            eintraege.append({"@type": "Question", "name": frage, "acceptedAnswer": {"@type": "Answer", "text": antwort}})
        gruppen += '<section class="faq-gruppe"><h2>%s</h2><div class="faq">%s</div></section>' % (html.escape(name), teile)
    daten = {"@context": "https://schema.org", "@type": "FAQPage", "mainEntity": eintraege}
    inhalt = (CSS + '<h1 style="margin-top:56px">%s</h1><p class="faq-intro">%s</p>%s'
              '<aside class="faq-cta"><div><h2>%s</h2><p>%s</p></div><a href="/angebot-anfragen/">%s</a></aside>'
              % (f["h1"], f["intro"], gruppen, f["cta_t"], f["cta"], f["cta_b"]))
    s = seite(f["titel"], inhalt)
    s = s.replace("</title>", '</title>\n<meta name="description" content="%s">\n<script type="application/ld+json">%s</script>'
                  % (html.escape(f["beschreibung"], quote=True), json.dumps(daten, ensure_ascii=False)), 1)
    return s
