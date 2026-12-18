# Geschäft: Plan, Verkauf, Verträge

Alles, was nicht Technik ist. Die Technik steht in `automation/` und
`deploy/`, die Website in `website/`.

> **Vorlagen, keine Rechtsberatung.** Verträge, AGB und die Rechtsangaben im
> Businessplan vor dem ersten Einsatz von einer Fachperson prüfen lassen
> (90-Tage-Plan, Woche 1–2).

## Dateien

| Datei | Inhalt | Wann |
|---|---|---|
| `strategie.md` | Businessplan Schweiz: Markt, Angebot, Preise, Kanäle, Zahlen, Risiken, Prüfpunkte | einmal ganz lesen, Prüfpunkte monatlich |
| `finanzmodell.xlsx` | drei Szenarien, Kundennutzen, Einflussgrössen; Eingaben blau | Annahmen nach Monat 3 durch gemessene Werte ersetzen |
| `werkzeuge/finanzmodell_erzeugen.py` | erzeugt `finanzmodell.xlsx` neu | nach Änderungen an den Annahmen im Skript |
| `90-tage-plan.md` | Checkliste für die ersten 12 Wochen | wöchentlich |
| `schweiz-checkliste.md` | AHV, MWST, Impressum, Datenschutz, erlaubte Kanäle | vor dem ersten Auftrag |
| `angebot.md` | Angebot und Preise in Kurzform, Profiltext | Grundlage für Website, Verzeichnisse und Offerten |
| `verkauf/nachrichten.md` | Briefe, Nachfassen, Absage, Fallstudie | Erstkontakt |
| `verkauf/erstgespraech.md` | Leitfaden für 20 Minuten, Kundenprofil, Einwände | vor jedem Gespräch |
| `verkauf/demo-video.md` | Drehbuch für 90 und 30 Sekunden, Demo-Kunde | Woche 3–4 |
| `verkauf/partnerprogramm.md` | Bedingungen, Vereinbarung, Offenlegung, Vorlagen | Partner gewinnen |
| `vertraege/offerte-vorlage.md` | Offerte mit Pilot-, Vermittlungs- und Testbetrieb-Varianten | innert 24 Stunden nach dem Erstgespräch |
| `vertraege/agb.md` | Allgemeine Geschäftsbedingungen | Beilage zur Offerte |
| `vertraege/avv-vorlage.md` | Vertrag zur Auftragsbearbeitung, Massnahmen, Unterauftragsbearbeiter, Textbaustein für die Datenschutzerklärung des Kunden | Beilage zur Offerte |
| `vertraege/onboarding-fragebogen.md` | Fragebogen für den Kunden und Zuordnung zu `konfig.json` | nach der Unterschrift |
| `pipeline-vorlage.csv` | Spalten der Verkaufs-Pipeline | als `pipeline.csv` kopieren |

## Vom ersten Kontakt zum Live-Kunden

| Schritt | Unterlage | Ergebnis |
|---|---|---|
| Kontakt | `verkauf/nachrichten.md`, `verkauf/partnerprogramm.md` | Zeile in `pipeline.csv` mit Quelle und Datum |
| Erstgespräch | `verkauf/erstgespraech.md`, Blatt Kundennutzen | Entscheid: Offerte oder Absage |
| Offerte | `vertraege/offerte-vorlage.md`, `agb.md`, `avv-vorlage.md` | unterschriebene Offerte und AVV |
| Einrichtung | `vertraege/onboarding-fragebogen.md`, Skill `neuer-kunde` | `konfig.json`, Qualitätstest bestanden |
| Live-Gang | `automation/kunden/README.md` (Checkliste) | Testbetrieb, Abnahme, Rechnung |
| Betrieb | Monatsbericht, `[ABRECHNUNG]`-Mail, Skill `wochenreview` | Rechnung, Kennzahlen |

## Pipeline

`pipeline-vorlage.csv` nach `business/pipeline.csv` kopieren und die
Beispielzeile löschen. Die Datei ist UTF-8 mit Semikolon als Trennzeichen;
Excel mit Schweizer Einstellungen öffnet sie direkt. Datumsangaben im Format
`JJJJ-MM-TT`.

| Spalte | Inhalt | Werte |
|---|---|---|
| `firma`, `ort`, `branche` | Betrieb | frei |
| `kontaktperson`, `telefon_email` | Ansprechperson | frei |
| `quelle` | Herkunft des Kontakts, für den Nachweis nach UWG | z. B. `Telefonverzeichnis`, `Partner: Muster Treuhand`, `Website-Formular`, `Gewerbeverein Winterthur` |
| `kanal` | Weg der ersten Kontaktaufnahme | `brief`, `telefon`, `partner`, `website`, `verband`, `empfehlung`, `artikel` |
| `sterneintrag` | im Telefonverzeichnis geprüft | `ja` (nicht kontaktieren), `nein`, `ungeprueft` |
| `erstkontakt` | Datum des ersten Kontakts | Datum |
| `status` | Stand | `neu`, `kontaktiert`, `erstgespraech`, `offerte`, `gewonnen`, `live`, `verloren` |
| `letzter_kontakt`, `faellig` | letzter Kontakt und Termin des nächsten Schritts | Datum |
| `naechster_schritt` | was als Nächstes passiert | frei |
| `partner` | vermittelnder Partner, für die Provision | Name oder leer |
| `anfragen_pro_monat` | Schätzung aus dem Erstgespräch | Zahl |
| `notizen` | Einwände, Gründe für `verloren` | frei |

Der Skill `wochenreview` liest diese Spalten. Wer Spalten umbenennt, passt den
Skill an.

## Private Daten

Das Repository ist öffentlich sichtbar. Echte Namen von Betrieben,
Ansprechpersonen und Partnern gehören nie hinein:

- `business/pipeline.csv` und der Ordner `business/privat/` sind in
  `.gitignore` ausgeschlossen. Ausgefüllte Offerten, unterschriebene Verträge,
  Fragebögen und Rechnungen gehören nach `business/privat/` oder ganz ausserhalb
  des Repositorys.
- Kundenordner in `automation/kunden/` sind ebenfalls ausgeschlossen, ausser
  dem Beispiel.
- Besser noch: das Repository auf GitHub auf privat stellen (Settings →
  General → Danger Zone → Change visibility).
