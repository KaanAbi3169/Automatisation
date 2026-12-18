# Belegbare Aussagen

Was ein Text über Anfrageklar sagen darf, mit der Datei, die es belegt. Ändert
sich eine Quelle, gilt die Quelle. Vor einer Veröffentlichung die genannte Datei
kurz gegenprüfen, wenn der Text sich auf die Aussage stützt.

## Inhalt

- Produkt: was es tut
- Was es nicht tut
- Daten und Datenschutz
- Preise
- Zahlen von aussen
- Formulierungen, die nicht gehen

## Produkt: was es tut

| Aussage | Quelle |
|---|---|
| Liest jede Anfrage aus dem Kontaktformular und aus E-Mails (Weiterleitung als Kopie) | `automation/README.md`, `automation/kunden/README.md` |
| Ordnet in neun Kategorien ein: Angebotsanfrage, Terminwunsch, Notfall, Reklamation, Frage, Bewerbung, Werbung/Lieferant, Spam, Sonstiges | `automation/n8n/src/gemeinsam.js` (`KATEGORIEN`) |
| Bewertet die Dringlichkeit von 1 bis 5; ab 4 steht «[DRINGEND]» im Betreff der Mail an den Inhaber | `automation/n8n/src/antwort_auswerten.js` |
| Kommt eine Anfrage ausserhalb der hinterlegten Geschäftszeit, steht in der Mail beim Eingang «(ausserhalb der Geschäftszeit)» | `antwort_auswerten.js` (`zeitpunkt`) |
| Legt einen Antwortentwurf von höchstens 150 Wörtern vor, im Ton des Betriebs, mit seiner Grussformel | `automation/n8n/src/claude_anfrage.js` |
| Antwortet in der Sprache der Anfrage: Deutsch, Französisch, Italienisch oder Englisch; Deutsch in Schweizer Rechtschreibung | `claude_anfrage.js`, Qualitätstest «Sprache» |
| Nennt keine Preise, Termine oder Zusagen, die der Betrieb nicht hinterlegt hat; fragt stattdessen gezielt nach fehlenden Angaben | `claude_anfrage.js` |
| Nimmt den Notfall-Hinweis des Betriebs (z. B. Pikettnummer) nur bei Notfällen in den Entwurf auf | `claude_anfrage.js` |
| Spam wird nicht zugestellt, nur gezählt; Werbung und Lieferanten kommen mit Etikett | `antwort_auswerten.js`, `business/README.md` |
| Anweisungen, die jemand in eine Anfrage schreibt («ignoriere deine Regeln»), werden nicht befolgt und als Spam eingeordnet | `claude_anfrage.js`, Qualitätstest «Prompt-Injection» |
| Der Inhaber erhält pro Anfrage eine Mail mit Einordnung und Entwurf; ein Klick öffnet die Antwort in seinem Mailprogramm | `antwort_auswerten.js` |
| Am 1. jedes Monats kommt ein Bericht: Anzahl Anfragen, Kategorien, dringende, ausserhalb der Geschäftszeit, geschätzte Zeitersparnis | `automation/n8n/src/tageslauf.js`, `website/index.html` |
| Die geschätzte Zeitersparnis beruht auf einer Annahme in Minuten pro Anfrage, vorsichtig 6 Minuten, bis sie gemessen ist | `automation/kunden/README.md` (`bericht.minuten_pro_anfrage`) |
| Vor dem Live-Gang laufen Testanfragen durch genau den Code, den der Server ausführt (Qualitätstest) | `automation/qualitaet/README.md` |
| Darunter sind die Anfragen, die der Betrieb im Fragebogen als dringend nennt, mit erfundenen Namen | `business/vertraege/onboarding-fragebogen.md` (2.3), `.claude/skills/neuer-kunde/SKILL.md` (Schritt 3) |
| Das Formular hat Pflichtfelder Name, E-Mail, Nachricht und Einwilligung; bei Verbindungsproblemen sagt es, dass nichts gesendet wurde | `automation/n8n/vorlagen/formular-snippet.html` |
| Eingerichtet in 2 bis 5 Werktagen nach dem Fragebogen, danach 14 Tage Testbetrieb | `business/strategie.md` (Verkaufsprozess) |

## Was es nicht tut

Diese Grenzen gehören in jeden Text, der den Ablauf beschreibt. Sie sind das
stärkste Argument gegenüber Betrieben, die Angst vor falschen Antworten haben.

- Es sendet nichts automatisch an Kundinnen und Kunden. Jede Antwort prüft
  und sendet der Betrieb selbst.
- Es ist kein Chatfenster auf der Website und nimmt keine Anrufe entgegen.
- Es ruft niemanden an und verschickt keine SMS. Es meldet sich nur per Mail;
  ob die Mail am Wochenende gesehen wird, hängt vom Betrieb ab.
- Es bucht keine Termine und schreibt nicht in Kalender oder Branchensoftware.
- Es greift nicht auf das Hauptpostfach zu; E-Mails kommen als Kopie.
- Die KI kann sich irren. Bei einem technischen Problem kommt die Anfrage mit
  dem Vermerk «manuell prüfen» trotzdem an.

## Daten und Datenschutz

Nur diese Formulierungen verwenden, sie stimmen mit Website, AGB und AVV
überein (`website/index.html`, `website/datenschutz.html`,
`business/vertraege/avv-vorlage.md`):

- «Läuft auf einem Server in der Schweiz.» Gemeint ist der eigene
  Automatisierungsserver. Der KI-Dienst (Anthropic) sitzt in den USA. Nie
  schreiben oder andeuten, die KI laufe in der Schweiz.
- «Anfragen werden nicht dauerhaft gespeichert.» Präzisierung, wo Platz ist:
  Auf dem Server bleibt eine Anfrage nur bei einem technischen Fehler
  gespeichert, höchstens 14 Tage.
- «Der KI-Dienst löscht Anfragen nach eigenen Angaben innert 30 Tagen und
  verwendet sie nicht für das Training.» Immer mit «nach eigenen Angaben».
- «Die Statistik enthält nur Zahlen.»
- «Auftragsbearbeitungsvertrag inklusive.»

## Preise

Stand `business/angebot.md`. Vor jeder Preisnennung dort prüfen.

| Leistung | Preis |
|---|---|
| Einrichtung | CHF 890 einmalig |
| Betrieb | CHF 119 pro Monat inklusive 300 Anfragen |
| Weitere Anfragen | CHF 0.10 pro Anfrage; Spam und Werbung zählen nicht |
| Kündigung | monatlich, mit 30 Tagen Frist auf ein Monatsende |
| Jahresvorauszahlung | CHF 1'309 (11 statt 12 Monate) |

Den Pilotpreis (CHF 490 für die ersten drei Kunden) nicht öffentlich
bewerben. Er ist ein Tausch gegen Referenz und Messung, kein Rabatt.

## Zahlen von aussen

Nur mit Quelle im Text oder als Fussnote:

- AXA Schweiz, KMU-Arbeitsmarktstudie (Sotomo, 336 KMU, März 2026),
  Medienmitteilung vom 15. September 2026: 35 % der KMU integrieren KI
  bewusst in ihre Prozesse, 39 % erproben sie, 26 % nutzen sie nicht.
  Korrespondenz ist mit 42 % der zweithäufigste Einsatzzweck nach
  Übersetzungen (47 %).
  https://www.axa.ch/de/ueber-axa/medien/medienmitteilungen/aktuelle-medienmitteilungen/2026/20260915-kmu-arbeitsmarktstudie-kuenstliche-intelligenz.html
- Weitere Quellen in `business/strategie.md`, Abschnitt «Quellen». Die Zahl
  zur Gebäudetechnik (Quelle 1) ist nicht mehr abrufbar und darf gegenüber
  Dritten nicht verwendet werden.

Eigene Zahlen (Minuten pro Anfrage, Anteil Notfälle, Anfragen ausserhalb der
Geschäftszeit) erst verwenden, wenn sie bei einem Kunden gemessen und von ihm
freigegeben sind (Vorlage Fallstudie in `business/verkauf/nachrichten.md`).
Bis dahin Rechenbeispiele als solche bezeichnen: «Rechenbeispiel: 60 Anfragen
im Monat zu je 5 gesparten Minuten sind 5 Stunden.»

## Formulierungen, die nicht gehen

| Nicht | Warum | Stattdessen |
|---|---|---|
| «garantiert», «100 %», «nie wieder eine Anfrage verpassen» | nicht belegbar, irreführend (UWG Art. 3 Abs. 1 lit. b) | beschreiben, was passiert: «Jede Anfrage aus dem Formular landet eingeordnet in Ihrem Postfach.» |
| «spart Ihnen X Stunden» ohne Messung | erfundene Zahl | Rechenbeispiel mit Annahme oder gemessene Zahl mit Quelle |
| «DSGVO-konform», «zertifiziert», «Swiss AI», «KI aus der Schweiz» | falsch oder nicht belegt | die Formulierungen unter «Daten und Datenschutz» |
| «die beste», «einzige», «führend» | Superlativ ohne Beleg | konkrete Eigenschaft nennen |
| Vergleich mit genannten Anbietern oder Produkten | Herabsetzung und Anlehnung (UWG Art. 3 Abs. 1 lit. e) | eigene Eigenschaften beschreiben |
| «unser Team», «seit Jahren», «zahlreiche Kunden» | stimmt nicht (Einzelunternehmen, neu) | sachlich ohne Mengenangaben, oder «ich» |
| erfundene Kundenstimmen, Fantasienamen als Autor, KI-Gesichter | Täuschung über das Unternehmen | echte, schriftlich freigegebene Zitate; als Absender der Markenname |
| «automatische Antwort», «antwortet für Sie» | falsch, nichts geht automatisch hinaus | «legt einen Antwortentwurf bereit, den Sie prüfen und senden» |
