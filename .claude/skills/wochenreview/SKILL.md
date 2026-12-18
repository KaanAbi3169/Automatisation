---
name: wochenreview
description: Wöchentliche Auswertung des Anfrageklar-Geschäfts. Liest business/pipeline.csv, optional die Stunden und den Serverstatus (kunde.py status). Rechnet pro Kanal Erstkontakte, Erstgespräche und Abschlüsse, dazu Fälligkeiten, Partner-Provisionen und die Abschlussquote. Vergleicht alles mit den Szenarien im Finanzmodell und den Prüfpunkten nach 3, 6 und 12 Monaten und schlägt höchstens drei nächste Schritte vor. Verwende diesen Skill immer, wenn es um den Stand von Vertrieb oder Geschäft geht, auch ohne das Wort Wochenreview, etwa bei «wie läuft es», «was ist diese Woche fällig», «wen muss ich nachfassen», «Pipeline auswerten», «sind wir auf Kurs», «Prüfpunkt Monat 3», «Kennzahlen», «Freitagsrückblick» oder «Monatsabschluss Vertrieb». Nicht für die Einrichtung eines Kunden (Skill neuer-kunde) und nicht für Marketingtexte (Skill inhalt).
---

# Wochenreview

Ziel: In zehn Minuten weiss der Inhaber, was die Woche gebracht hat, was fällig
ist, ob das Geschäft im Rahmen des Finanzmodells liegt und welche drei Dinge
nächste Woche zählen. Die Zahlen rechnet ein Skript, damit nichts geschätzt
wird. Du ordnest ein und schlägst vor.

## Ablauf

1. **Stichtag festlegen.** Standard ist heute. Am Montagvormittag gilt der
   Sonntag davor, damit die abgeschlossene Woche ausgewertet wird. Nennt der
   Inhaber eine Woche, nimm deren Sonntag.

2. **Pipeline finden.** `business/pipeline.csv` ist privat und per
   `.gitignore` ausgeschlossen. Fehlt die Datei, anbieten, sie aus der Vorlage
   anzulegen (`cp business/pipeline-vorlage.csv business/pipeline.csv`). Vorher
   mit `git check-ignore -v business/pipeline.csv` prüfen, dass sie
   ausgeschlossen bleibt. Spalten und erlaubte Werte stehen in
   `business/README.md`.

3. **Kundenstatus holen (wenn es Kunden gibt).** Der Status kommt vom Server.
   Den Inhaber bitten, dort diesen Befehl auszuführen und die Ausgabe
   einzufügen:

   ```bash
   cd /opt/anfrageklar && sudo python3 deploy/kunde.py status --formular
   ```

   Die Ausgabe in eine Datei im Scratchpad schreiben und mit `--status`
   übergeben. Ohne Ausgabe den Abschnitt weglassen und im Bericht vermerken.

4. **Skript ausführen.**

   ```bash
   python3 .claude/skills/wochenreview/scripts/wochenreview.py --stichtag JJJJ-MM-TT [--start JJJJ-MM-TT] [--status DATEI]
   ```

   `--start` ist der Starttag des Geschäfts. Er bestimmt Modellmonat und
   Prüfpunkte und muss deshalb jede Woche gleich bleiben. Ohne Angabe nimmt das
   Skript den ersten Erstkontakt. Hat der Inhaber einen anderen Starttag
   genannt, steht er im Kopf des letzten Berichts in
   `business/privat/wochenreview/`. `--json` liefert dieselben Zahlen
   maschinenlesbar, falls du weiterrechnen musst.

5. **Am Monatsanfang zusätzlich:** Den Inhaber um die
   `[ABRECHNUNG]`-Mails des Vormonats bitten (Betreff und Tabelle genügen).
   Pro Kunde vergleichen:

   | Kennzahl | Annahme oder Ziel | Quelle |
   |---|---|---|
   | Anfragen pro Monat | 60 (Annahme im Modell) | Zeile «verrechenbar» |
   | Mehranfragen über 300 | in die nächste Rechnung | Betreff |
   | Anteil «manuell prüfen» | höchstens 2 % | Tabelle |
   | KI-Kosten pro Anfrage | höchstens CHF 0.05 | Tabelle |
   | Kündigungen | höchstens 2 % pro Monat | Buchhaltung |

6. **Bericht schreiben.** Oben drei Abschnitte von dir, darunter die Ausgabe
   des Skripts unverändert:

   ```markdown
   # Wochenauswertung KW nn/JJJJ

   ## Kurzfazit
   Höchstens drei Sätze mit Zahlen: das Wichtigste der Woche, die Einordnung
   gegenüber dem Modell, ein Risiko, falls vorhanden.

   ## Nächste Woche
   1. Konkrete Handlung mit Firmenname oder Kanal, und welche Zahl sie bewegt.
   2. …
   3. …

   ## Offene Fragen
   Nur was du nicht aus den Dateien weisst (z. B. Stunden, Fallstudien, Kosten).

   (Ausgabe des Skripts)
   ```

7. **Ablegen.** Als `business/privat/wochenreview/JJJJ-KWnn.md` speichern. Der
   Ordner `business/privat/` ist ausgeschlossen. Prüfe das mit
   `git check-ignore`, denn der Bericht enthält Firmennamen. Nie committen.

8. **Pipeline nachführen anbieten.** Für die Meldungen unter «Datenqualität»
   konkrete Korrekturen vorschlagen und nur nach Bestätigung eintragen.
   Daten, die niemand genannt hat, nie selbst einsetzen.

## Einordnen

Die Prüfpunkte in `business/strategie.md` sagen: Liegt ein Wert zwischen
konservativ und Basis, geht es nach Plan weiter. Die schwächste Stufe des
Verkaufsprozesses bekommt den nächsten Monat Vorrang. Finde diese Stufe so:

| Stufe | Schwach, wenn … | Typische nächste Schritte |
|---|---|---|
| Erstkontakte | in den Wochen 5–8 deutlich unter 15 Briefen pro Woche, oder Partner melden nichts | Briefe für die nächste Region vorbereiten (Vorlage 1 in `business/verkauf/nachrichten.md`), Partner nach `business/verkauf/partnerprogramm.md` anschreiben |
| Kontakt → Gespräch | Gespräch pro Kontakt bleibt tief bei mindestens 10 Kontakten | Nachfassen nach 5–7 Tagen einhalten (Fälligkeiten), Beobachtung zum Betrieb im Brief schärfen, Demo-Video per QR-Code |
| Gespräch → Abschluss | Abschlussquote unter 25 % bei mindestens 6 Gesprächen | Einwände in `notizen` lesen und mit `business/verkauf/erstgespraech.md` vergleichen; Offerte innert 24 Stunden; Demo mit Branchenbeispiel |
| Abschluss → live | Abschlüsse länger als 3 Wochen nicht live | Einrichtung mit Skill `neuer-kunde`, fehlende Angaben beim Kunden einfordern |

Dabei gilt:

- **Kleine Zahlen nennen statt Prozente.** «3 von 4 Gesprächen» statt
  «75 %». Kanäle erst ab etwa 5 Kontakten vergleichen, darunter «zu wenige
  Daten» schreiben.
- **Erste Wochen sind Rauschen.** Das Skript schreibt «zu früh für eine
  Einordnung», solange weniger als ein Ereignis erwartet ist. Nicht
  überinterpretieren.
- **Erreichter Prüfpunkt kommt zuerst.** Ist ein Prüfpunkt erreicht («In
  Tagen» 0 oder negativ), steht er im Kurzfazit, mit der Regel aus der
  Strategie. Den Entscheid trifft der Inhaber: Optionen nennen, nicht
  entscheiden, und daran erinnern, ihn schriftlich festzuhalten.
- **Kundenbetrieb vor Vertrieb.** Ist ein zahlender Kunde nicht vollständig
  aktiv, verliert er Anfragen. Das gehört an die erste Stelle von «Nächste
  Woche»: pausiert wegen Zahlungsverzug oder kaputt? Neu einspielen mit
  `sudo python3 deploy/kunde.py ausrollen <kunde>`. Bei Formularfehlern hilft
  `deploy/ANLEITUNG.md`, Abschnitt «Fehler beheben».
- **Rechtliche Meldungen zuerst.** Ein Sterneintrag mit Brief oder Anruf
  (UWG Art. 3 Abs. 1 lit. u) und fehlende Quellen gehen vor allen anderen
  Datenfehlern. Betriebe mit «kein Kontakt mehr» nie wieder ansprechen.
- **Stunden im Blick.** Liegt der Aufwand zwei Wochen über dem Basis-Budget
  und die Ergebnisse darunter, das offen ansprechen (Nebenerwerb,
  Arbeitsvertrag). Mehr als 6 Stunden pro Einrichtung: fragen, wo die Zeit
  hinging.
- **Partner pflegen.** Offene Provisionen nennen (CHF 150 nach Abnahme und
  Zahlung der Einrichtungsrechnung). Partner ohne Meldung seit 90 Tagen
  einmal im Monat kontaktieren.

## Grenzen

- Szenarien sind Rechnungen, keine Prognosen. Nie ein Einkommen oder einen
  Erfolg zusichern.
- Keine Zahl erfinden. Steht etwas nicht in Pipeline, Stunden oder Status,
  fragen oder «unbekannt» schreiben.
- Der Skill schreibt niemandem. Er schlägt nur vor. Briefe und Mails
  verschickt der Inhaber selbst.
- Firmennamen erscheinen nur im lokalen Bericht und im Chat, nie in Commits.

## Wartung

Werden Spalten der Pipeline umbenannt oder Prüfpunkte in der Strategie
geändert, `scripts/wochenreview.py` anpassen (Konstanten `SPALTEN`,
`PRUEFPUNKTE`, `ZIELE_90`) und die Tests laufen lassen:

```bash
python3 .claude/skills/wochenreview/scripts/test_wochenreview.py
```

Die Szenarien liest das Skript direkt aus `business/finanzmodell.xlsx`, Blatt
«Monate». Ändern sich dort die Annahmen, folgt die Auswertung automatisch.
