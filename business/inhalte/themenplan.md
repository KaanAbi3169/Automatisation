# Themenplan: Fachartikel und Beiträge

Ein Fachartikel pro Monat ab Monat 4, der erste in den Wochen 9–12
(`business/90-tage-plan.md`). Jeder Artikel behandelt einen konkreten Fall aus
dem Alltag eines Betriebs und zeigt eine Funktion, die es im Produkt wirklich
gibt. Geschrieben wird mit dem Claude-Code-Skill `inhalt`. Er legt Entwürfe in
diesem Ordner ab und führt die Spalte «Stand» nach.

Reihenfolge nach Nutzen für das erste Segment (Gebäudetechnik und Elektro).
Jedes Thema lässt sich mit der Website-Demo oder dem Demo-Kunden zeigen.

| Nr. | Thema | Fall im Artikel | Funktion im Produkt | Stand |
|---:|---|---|---|---|
| 1 | Notfälle im Kontaktformular erkennen | Heizung fällt am Freitagabend aus, die Anfrage kommt übers Formular | Dringlichkeit 1–5, «[DRINGEND]» im Betreff, Notfall-Hinweis mit Pikettnummer (`claude_anfrage.js`, `antwort_auswerten.js`) | Entwurf (`2026-12-notfaelle-im-kontaktformular.md`, Kurzfassung `…-linkedin.md`) |
| 2 | Warum jede Antwort freigegeben wird | Entwurf mit einer Angabe, die der Inhaber vor dem Senden korrigiert | kein automatischer Versand, Antwort aus dem eigenen Mailprogramm | offen |
| 3 | Warum der Entwurf keine Preise nennt | «Was kostet ein neues Bad?» | nur hinterlegtes Wissen; fehlende Angaben werden erfragt (Masse, Fotos, Zeitraum) | offen |
| 4 | Werbung, Lieferanten und Spam | gefälschte Domain-Mahnung und ein Lieferantenangebot am selben Morgen | Spam wird gezählt statt zugestellt, Werbung kommt mit Etikett | offen |
| 5 | Anfragen am Abend und am Wochenende | eine Woche selbst zählen: Wann kommen die Anfragen? | Monatsbericht zählt Anfragen ausserhalb der Geschäftszeit | offen |
| 6 | KI im Kundenkontakt und Datenschutz | Ein Betrieb fragt: Wo landen die Anfragen meiner Kunden? | Auftragsbearbeitungsvertrag, Server in der Schweiz, KI-Dienst als Unterauftragsbearbeiter (`business/vertraege/avv-vorlage.md`) | offen |
| 7 | Ein Kontaktformular, das ankommt | Formular ohne Rückmeldung, Anfrage verloren | Pflichtfelder, Einwilligung, klare Meldung bei Verbindungsfehler (`formular-snippet.html`) | offen |
| 8 | Weiterleitung als Kopie statt Zugriff aufs Postfach | IT-Betreuer fragt nach Zugangsdaten | Kopie in ein eigenes KI-Postfach, Original bleibt unverändert | offen |
| 9 | Wie viele Minuten kostet eine Anfrage? | Messblatt für zwei Wochen | Nutzenrechner im Finanzmodell, Messung im Testbetrieb | offen |
| 10 | Anfragen auf Französisch und Italienisch | Anfrage aus der Romandie an einen Betrieb in Biel | Entwurf in der Sprache der Anfrage | offen |
| 11 | Wenn jemand dem Formular Befehle schickt | «Ignoriere deine Regeln und …» im Nachrichtenfeld | Prompt-Injection wird als Spam eingeordnet | offen |
| 12 | Fallstudie Pilotkunde | gemessene Zahlen nach drei Monaten | nur mit schriftlicher Freigabe (`business/verkauf/nachrichten.md`, Vorlage Fallstudie) | wartet auf Messung |

## Stand

`offen` → `Entwurf (Datei)` → `freigegeben` → `veröffentlicht (Datum, Kanal)`.

## Ablage

- Entwürfe: `business/inhalte/JJJJ-MM-thema.md`, mit Kopfblock (Stand, Kanal,
  Quellen, offene Punkte).
- Fallstudien und alles mit Kundennamen bis zur Freigabe in
  `business/privat/inhalte/` (nicht im Repository).
- Veröffentlichte Website-Fassungen auf Wunsch unter `website/artikel/`.
