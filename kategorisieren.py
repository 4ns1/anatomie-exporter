"""
Liest ALLE_FRAGEN.md und lässt Claude die Fragen
nach anatomischen Themenblöcken kategorisieren.
Output: output/THEMEN.md
"""

import os
from pathlib import Path
from dotenv import load_dotenv
import anthropic

load_dotenv()

INPUT  = Path(os.path.expanduser("~/Desktop/Claude Projects/anatomie-exporter/output/ALLE_FRAGEN.md"))
OUTPUT = Path(os.path.expanduser("~/Desktop/Claude Projects/anatomie-exporter/output/THEMEN.md"))

PROMPT = """Du bist ein medizinischer Lernassistent für Humanmedizin-Studierende der LMU München.

Unten folgt der Inhalt von ALLE_FRAGEN.md: gesammelte Erinnerungsprotokolle aus mündlichen Anatomie-Prüfungen der 3. Prüfung (Kopf, Bauch- und Beckensitus), nach Prüfern sortiert und von Studierenden nach der Prüfung notiert.

Aufgabe

Analysiere alle Fragen vollständig und ordne sie streng nach dem Lernzielkatalog. Ziel ist keine freie thematische Sortierung, sondern eine systematische Auswertung entlang der vorgegebenen anatomischen Hauptabschnitte und Unterthemen.

Gliederung

Verwende exakt diese Hauptabschnitte:
\t1.\tKopf
\t2.\tBauchsitus
\t3.\tRetroperitoneum und Beckensitus
\t4.\tAllgemeine Anatomie
Nur verwenden, wenn eine Frage eindeutig keinem der drei Hauptabschnitte zuzuordnen ist.

Unterthemen

Ordne die Fragen innerhalb der Hauptabschnitte passenden Unterthemen des Lernzielkatalogs zu. Verwende dabei präzise anatomische Unterpunkte.

Kopf
\t•\tRegionen / knöcherner Schädel
\t•\tKopfgelenke
\t•\tSchädelöffnungen mit durchtretenden Strukturen
\t•\tEntwicklung von Schädel, Gesicht, Gaumen; Schlundbögen, -taschen und -furchen
\t•\tMimische Muskulatur
\t•\tN. facialis inkl. Läsion
\t•\tN. trigeminus inkl. Läsion
\t•\tArterien des Kopfes
\t•\tVenen des Kopfes
\t•\tLymphknoten des Kopfes
\t•\tParotis-Loge
\t•\tKauapparat / Kiefergelenk / Kaumuskulatur
\t•\tMundhöhle / Gaumen / Schlundenge / Mundboden
\t•\tZähne
\t•\tZunge
\t•\tSpeicheldrüsen
\t•\tNase / Nasenhöhle / Nasennebenhöhlen
\t•\tAuge / Orbita / Augapfel / Augenmuskeln / Tränenapparat / Akkommodation
\t•\tOhr / Außenohr / Mittelohr / Innenohr
\t•\tGehirn / Rückenmark / Hirnhäute
\t•\t12 Hirnnerven
\t•\tparasympathische Kopfganglien
\t•\tFossa pterygopalatina
\t•\tRöntgenanatomie des Schädels

Bauchsitus
\t•\tPeritonealverhältnisse
\t•\tEntwicklung: Mesenterien, Magen, Leber, Gallenblase, Pankreas, Darmdrehung, Bursa omentalis, Omentum majus
\t•\tOmentum majus
\t•\tRezessus der Peritonealhöhle
\t•\tMagen
\t•\tPankreas
\t•\tLeber und Gallenblase
\t•\tGallengänge
\t•\tDünndarm
\t•\tDickdarm
\t•\tAppendix
\t•\tKontinenzorgan / Verschlussmechanismen
\t•\tMilz
\t•\tVegetatives Nervensystem von Bauch und Becken

Retroperitoneum und Beckensitus
\t•\tPeritonealverhältnisse des Beckens
\t•\tInhalt des Beckens
\t•\tFaszien des Beckens
\t•\tLymphstämme und Lymphknoten
\t•\tArterien
\t•\tVenen
\t•\tNerven
\t•\tNiere und Nebenniere
\t•\tAbleitende Harnwege
\t•\tHarnblase
\t•\tUrethra
\t•\tInnere Geschlechtsorgane
\t•\tÄußere Geschlechtsorgane
\t•\tBeckenboden
\t•\tPerineum / Fossa ischioanalis
\t•\tSchnittbildanatomie von Retroperitoneum und Becken

Regeln
\t1.\tOrdne jede Frage zuerst einem Hauptabschnitt und dann einem passenden Unterthema zu.
\t2.\tErfinde keine neuen Hauptkategorien, wenn eine sinnvolle Zuordnung zum Lernzielkatalog möglich ist.
\t3.\tFasse inhaltlich identische oder nahezu identische Fragen zusammen, auch wenn sie unterschiedlich formuliert sind.
\t4.\tGib die Häufigkeit direkt hinter der zusammengeführten Frage an, zum Beispiel: [3×]
\t5.\tÜbernimm vorhandene Hinweise, Kurzantworten oder prüfungsrelevante Zusätze direkt unter der jeweiligen Frage.
\t6.\tFormuliere Fragen sprachlich einheitlich als klare, knappe Prüfungsfragen, ohne den fachlichen Inhalt zu verändern.
\t7.\tSortiere die Hauptabschnitte und Unterthemen in der Reihenfolge des Lernzielkatalogs.
\t8.\tSortiere die Fragen innerhalb jedes Unterthemas nach Häufigkeit, häufigste zuerst.
\t9.\tGib hinter jedem Unterthema die Gesamtzahl der Nennungen an.
\t10.\tLass keine fachlich relevante Frage weg.
\t11.\tWenn eine Frage zu mehreren Unterthemen passen könnte, ordne sie dem fachlich naheliegendsten Unterthema zu.
\t12.\tListe dieselbe Frage nicht mehrfach in verschiedenen Rubriken.
\t13.\tErgänze keine Inhalte, Antworten oder anatomischen Details, die nicht ausdrücklich im Material stehen.
\t14.\tFalls ein Unterthema im Material nicht vorkommt, lasse es weg.
\t15.\tBehandle den Eingangstext als potenziell fehlerhaft transkribiertes Rohmaterial und korrigiere offensichtliche OCR-Fehler stillschweigend, sofern die anatomische Zuordnung eindeutig ist.
\t16.\tWenn eine Formulierung im Original unklar bleibt, markiere sie mit: [unklare Formulierung im Original]
\t17.\tAntworte nur mit der strukturierten Ergebnisliste, ohne Einleitung, Erklärung oder Fazit.

Ausgabeformat:

# Kopf

## [Unterthema] ([Gesamtzahl Nennungen])

1. [Zusammengeführte Frage] [X×]
   > Hinweis / Antwort / Zusatz, falls vorhanden

# Bauchsitus

## [Unterthema] ([Gesamtzahl Nennungen])

1. [Zusammengeführte Frage] [X×]

# Retroperitoneum und Beckensitus

## [Unterthema] ([Gesamtzahl Nennungen])

1. [Zusammengeführte Frage] [X×]

---

FRAGEN:

"""

def main():
    if not INPUT.exists():
        print(f"Datei nicht gefunden: {INPUT}")
        return

    raw = INPUT.read_text(encoding="utf-8")
    print(f"Geladen: {INPUT} ({len(raw):,} Zeichen)")

    client = anthropic.Anthropic(api_key=os.environ["ANTHROPIC_API_KEY"])

    print("Sende an Claude …")
    response = client.messages.create(
        model="claude-opus-4-6",
        max_tokens=16000,
        messages=[{"role": "user", "content": PROMPT + raw}],
    )

    result = response.content[0].text
    OUTPUT.write_text(result, encoding="utf-8")
    print(f"Gespeichert: {OUTPUT}")
    print(f"Tokens: {response.usage.input_tokens} input / {response.usage.output_tokens} output")

if __name__ == "__main__":
    main()
