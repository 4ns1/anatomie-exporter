"""
Liest ALLE_FRAGEN.md der Neuroanatomie-Gruppe und kategorisiert
die Fragen nach dem LMU-Lernzielkatalog (7M0211).
Output: output_Neuroanatomie_BMC_Prüfer/THEMEN.md
"""

import os
from pathlib import Path
from dotenv import load_dotenv
import anthropic

load_dotenv(Path(__file__).parent / ".env")

INPUT  = Path(os.path.expanduser("~/output_Neuroanatomie_BMC_Prüfer/ALLE_FRAGEN.md"))
OUTPUT = Path(os.path.expanduser("~/output_Neuroanatomie_BMC_Prüfer/THEMEN.md"))

LERNZIELKATALOG = """
Kurstag 1 – Einführung
• Unterschiede ZNS/PNS, somatisches/autonomes Nervensystem
• Gliederung Sympathikus/Parasympathikus, Afferenzen/Efferenzen
• Landmarken in Basal-, Apikal- und Mediansagittalansicht
• Lagebeziehungen des Gehirns, makroskopische Gliederung
• Morphologie Nervenzelle / Neuronentypen
• Histologie grauer und weißer Substanz, Gliazellen
• Aufbau Synapse und Subtypen
• Grundzüge ZNS-Entwicklung: Gastrulation, Neurulation, Bläschenbildung, Grundplatte/Flügelplatte
• Gyrusbildung, Opercularisierung

Kurstag 2+3 – Rückenmark und Spinalnerven
• Makroskopische Gliederung und Topographie: Intumescentia cervicalis/lumbosacralis
• Entwicklung, Aszensus des Rückenmarks
• Histologischer Aufbau: weiße/graue Substanz, Kerngebiete
• Querschnitte auf verschiedenen Höhen
• Vorder-, Hinter-, Seitenhorn und deren Inhalte
• Vorder-, Hinter-, Seitenstränge und deren Inhalte
• Sensibilitätsqualitäten
• Spinalnerv: strukturelle und funktionelle Gliederung, segmentale Innervation
• Plexusbildung, Dermatome, Head'sche Zonen
• Reflexe: Rezeptortypen, Fasereigenschaften, Verschaltung
• Rückenmarkshäute und Räume
• Blutversorgung des Rückenmarks
• Klinisch: Lumbalpunktion, Bandscheibenvorfall, Anästhesie, Brown-Séquard-Syndrom

Kurstag 4 – Meningen, Liquorräume und Blutversorgung I
• Hirnhäute und Räume im Vergleich zum Rückenmark
• Kompartimentierung durch Duraduplikaturen
• Innervation und Gefäßversorgung der Meningen
• Circulus arteriosus Willisii
• Sinus durae matris, Verbindungen zu cranialen Venen
• Subarachnoidalraum, Zisternen, Ventrikelsystem
• Sinus cavernosus: Lage und Inhalt
• Blut-Liquor-Schranke, Blut-Hirn-Schranke, zirkumventrikuläre Organe, Virchow-Robin-Raum
• Ventrikelsystem: Anteile und Begrenzungen
• Liquor: Funktion, Produktion, Zusammensetzung, Zirkulation, Resorption; Plexus choroideus
• Klinisch: Hydrocephalus, Hirnblutungen (epidural, subdural, subarachnoidal)

Kurstag 5+6 – Hirnstamm und Hirnnerven
• Makroskopische Anatomie und innere Gliederung des Hirnstamms (Basis, Tegmentum, Tectum)
• Histologie Mesencephalon und Medulla oblongata
• Austritt der Hirnnerven
• Kerngebiete und Funktionen der Hirnnerven
• Vegetative Kopfganglien
• Lemniscus medialis und lateralis
• Tractus tegmentalis centralis, Fasciculus longitudinalis medialis
• Neurotransmitterspezifische Kerngruppen
• Formatio reticularis
• Blutversorgung des Hirnstamms
• Hirnstammreflexe: Pupillen-Licht-Reflex, Lidschlagreflex, Schluck-/Würgereflex
• Klinisch: Trigeminusneuralgie, zentrale/periphere Fazialisparese

Kurstag 7 – Kortex und Blutversorgung II
• Circulus arteriosus Willisii: Äste, Gefäßterritorien, Kollateralen
• Gliederung Großhirnrinde: Paläo-, Archi-, Neokortex
• Schichtung Isokortex, granulärer/agranulärer Kortex
• Funktionelle Gliederung der Großhirnrinde, kolumnare Einheit
• Kommissuren-, Assoziations-, Projektionsfasern
• Primäres Sehzentrum, Hörzentrum, Sprachzentren
• Somatomotorik und Somatosensibilität, motorischer/sensibler Homunculus
• Klinisch: Verschlusssyndrome der hirnversorgenden Arterien, Schlaganfall, Aphasie

Kurstag 8 – Basalganglien und Thalamus
• Aufbau und Funktion des Thalamus, Lagebeziehung zu Ventrikeln
• Spezifische vs. unspezifische Thalamuskerne
• Topographie, Entwicklung, Lagebeziehungen und Aufbau der Basalganglien
• Entwicklung und Funktion des Striatums
• Schnittanatomie der Basalganglien
• Direkter, hyperdirekte und indirekter Weg
• Dopamin und nigrostriatale Projektionen
• Klinisch: Morbus Parkinson, Chorea Huntington, Hemiballismus

Kurstag 9 – Diencephalon und Endokrines System
• Makroskopische Strukturen und Topographie des Diencephalons
• Lagebeziehungen: Epithalamus, Thalamus, Subthalamus, Hypothalamus
• Funktion und Kerngruppen des Hypothalamus
• Hypophyse: Entwicklung, Topographie, Anteile und Funktion
• Adeno- und Neurohypophyse, hypothalamo-hypophysärer Pfortaderkreislauf, Eminentia mediana
• Faserverbindungen des Hypothalamus: Fornix, Stria terminalis, Fasc. mammillo-tegmentalis, Tractus hypothalamo-hypophysialis
• Klinisch: Funktionsstörungen der Hypophyse, Diabetes insipidus, Hypophysentumoren

Kurstag 10 – Cerebellum
• Entwicklung des Cerebellums
• Makroskopische Anatomie
• Funktionelle Einordnung
• Spino-, Ponto- und Vestibulocerebellum
• Kleinhirnstiele und Bahnsysteme
• Moosfasern und Kletterfasern
• Mikroskopische Schichtung: Rinde und Mark mit Kernen
• Kleinhirn-Verschaltungsprinzipien
• Blutversorgung des Kleinhirns
• Klinisch: Tonsillen-Einklemmung, Intentionstremor, Nystagmus, Ataxie, vestibulookulärer Reflex

Kurstag 11 – Motorisches System
• Lage und Funktion prämotorischer und motorischer Kortexareale
• Verlauf Tractus cortico-nuclearis und cortico-spinalis
• Einfluss Basalganglien- und Kleinhirnschleife auf Motorik
• Klinisch: Motoneuronerkrankungen (ALS, Poliomyelitis), Myopathien (Myasthenia gravis, Muskeldystrophie), Pyramidenbahn-Störungen

Kurstag 12 – Sensibles System
• Periphere sensible Rezeptororgane
• Sensibilitätsqualitäten: epikritisch, protopathisch, propriozeptiv, viszeral
• Lemniskales und extralemniskales System
• Sensible Versorgung des Kopfbereichs: Kerngebiete N. trigeminus
• Somatotopik
• Komponenten des Schmerzes, Stationen der Schmerzleitung, spinale Schmerzverarbeitung
• Absteigende schmerzhemmende Systeme
• Klinisch: Schmerztherapie

Kurstag 13 – Lernen und limbisches System
• Definition und makroskopischer Aufbau des limbischen Systems
• Hippocampus und Hippocampusformation
• Histologischer Aufbau des Hippocampus
• Papez-Neuronenkreis
• Verschaltungsprinzip der Hippocampusformation
• Entorhinaler Kortex: Struktur und Funktion
• Amygdala: Lage, Funktion, Verbindungen
• Deklaratives und nicht-deklaratives Gedächtnis
• Klinisch: retrograde/anterograde Amnesie, Korsakow-Syndrom

Kurstag 14 – Sehen, Hören und Gleichgewicht
• Augapfel: Bau und Funktion
• Aufbau und Funktion der Retina
• Sehbahn
• Sehrinde, Gennari-Streifen
• Pupillomotorik, konsensuelle Lichtreaktion, Kornealreflex
• Cochlea und Corti-Organ
• Nuclei cochleares, Hörbahn
• Gleichgewichtsorgan
• Nuclei vestibulares, Gleichgewichtsbahn
• Klinisch: Sehbahnstörungen, homo-/heteronyme Hemianopsie
"""

PROMPT = f"""Du bist ein medizinischer Lernassistent für Humanmedizin-Studierende der LMU München.

Unten folgen gesammelte Erinnerungsprotokolle aus mündlichen Neuroanatomie-Prüfungen (Seminar 7M0211, BMC), nach Prüfern sortiert und von Studierenden nach der Prüfung notiert.

Aufgabe

Analysiere alle Fragen vollständig und ordne sie streng nach dem Lernzielkatalog. Ziel ist eine systematische Auswertung entlang der vorgegebenen Kurstage und Unterthemen.

Lernzielkatalog:
{LERNZIELKATALOG}

Regeln
1. Ordne jede Frage einem Kurstag und einem passenden Unterthema zu.
2. Erfinde keine neuen Hauptkategorien.
3. Fasse inhaltlich identische oder nahezu identische Fragen zusammen.
4. Gib die Häufigkeit direkt hinter der Frage an: [3×]
5. Übernimm vorhandene Hinweise/Kurzantworten direkt unter der jeweiligen Frage.
6. Formuliere Fragen sprachlich einheitlich, ohne fachlichen Inhalt zu verändern.
7. Sortiere Kurstage in der Reihenfolge des Lernzielkatalogs.
8. Sortiere Fragen innerhalb jedes Unterthemas nach Häufigkeit, häufigste zuerst.
9. Gib hinter jedem Unterthema die Gesamtzahl der Nennungen an.
10. Lass keine fachlich relevante Frage weg.
11. Liste dieselbe Frage nicht mehrfach in verschiedenen Rubriken.
12. Ergänze keine Inhalte, die nicht im Material stehen.
13. Falls ein Kurstag im Material nicht vorkommt, lass ihn weg.
14. Markiere unklare Formulierungen mit: [unklare Formulierung im Original]
15. Antworte nur mit der strukturierten Ergebnisliste, ohne Einleitung oder Fazit.

Ausgabeformat:

# Kurstag 1 – Einführung

## [Unterthema] ([Gesamtzahl Nennungen])

1. [Frage] [X×]
   > Hinweis, falls vorhanden

# Kurstag 2+3 – Rückenmark und Spinalnerven

## [Unterthema] ([Gesamtzahl Nennungen])

1. [Frage] [X×]

[usw. für alle relevanten Kurstage]

---

FRAGEN:

"""

def main():
    if not INPUT.exists():
        print(f"Nicht gefunden: {INPUT}")
        return

    raw = INPUT.read_text(encoding="utf-8")
    print(f"Geladen: {INPUT} ({len(raw):,} Zeichen)")

    client = anthropic.Anthropic(api_key=os.environ["ANTHROPIC_API_KEY"])

    print("Sende an Claude (streaming) …")
    result = ""
    with client.messages.stream(
        model="claude-opus-4-6",
        max_tokens=32000,
        messages=[{"role": "user", "content": PROMPT + raw}],
    ) as stream:
        for text in stream.text_stream:
            result += text
            print(text, end="", flush=True)
        final = stream.get_final_message()

    print()
    OUTPUT.write_text(result, encoding="utf-8")
    print(f"\nGespeichert: {OUTPUT}")
    print(f"Stop-Reason: {final.stop_reason}")
    print(f"Tokens: {final.usage.input_tokens} input / {final.usage.output_tokens} output")
    if final.stop_reason == "max_tokens":
        print("⚠️  Output wurde abgeschnitten – max_tokens erhöhen!")

if __name__ == "__main__":
    main()
