---
name: neuer-kunde
description: Richtet einen Kunden für den KI-Posteingang ein. Aus dem ausgefüllten Onboarding-Fragebogen entstehen automation/kunden/SLUG/konfig.json und faelle.json, danach folgen Build, Qualitätstest und die Befehle fürs Ausrollen samt Live-Checkliste. Verwende diesen Skill immer, wenn ein Kunde eingerichtet, geändert oder live geschaltet wird, auch wenn das Wort Skill nicht fällt, etwa bei «neuer Kunde», «der Fragebogen ist zurück», «konfig.json für …», «Pilot einrichten», «Kunde onboarden», «Testfälle für …», «Qualitätstest für …», «Leistungen, Ton oder Notdienst ändern» oder «ausrollen». Gilt auch für den eigenen Posteingang (Slug betreiber) und den Demo-Kunden (Slug demo). Nicht für Verkaufszahlen (Skill wochenreview) und nicht für Marketingtexte (Skill inhalt).
---

# Neuer Kunde

Ein Kunde ist bereit für den Live-Gang, wenn drei Dinge stimmen:

- `konfig.json` baut ohne Fehler,
- der Qualitätstest besteht alle Fälle,
- der Inhaber würde jeden Entwurf im Bericht so absenden.

Das Ausrollen auf dem Server macht der Betreiber selbst. Der Skill liefert
dafür die genauen Befehle.

Grundlagen, die du bei Bedarf liest:

| Datei | Wofür |
|---|---|
| `business/vertraege/onboarding-fragebogen.md` | Teil A: Fragen an den Kunden. Teil B: Zuordnung Frage → Feld |
| `automation/kunden/README.md` | jedes Feld von `konfig.json`, Ablauf, Live-Checkliste |
| `automation/kunden/beispiel/` | Vorlage `konfig.json` und `faelle.json` |
| `automation/qualitaet/README.md` | Format der Testfälle, Prüfungen, Optionen |
| `automation/n8n/src/claude_anfrage.js` | wie `ton`, `wissen` und `notfall_hinweis` in die Anweisung an Claude gehen |

## Zuerst: Kundendaten schützen

Das Repository ist öffentlich. Kundenordner sind per `.gitignore`
ausgeschlossen, ausser `beispiel/`. Bevor du eine Datei schreibst:

```bash
git check-ignore -v automation/kunden/<slug>/konfig.json
```

Gibt der Befehl keine Regel aus, brich ab und melde es. Kundendaten gehören
nur in `automation/kunden/<slug>/` oder `business/privat/`. Sie gehören nie in
andere Dateien, Commit-Meldungen oder ein `git add -f`. Den ausgefüllten
Fragebogen legst du in `business/privat/` ab.

## Vorbedingungen klären

Frage nach, wenn es aus dem Gespräch nicht hervorgeht:

- **Unterschriften.** Sind Offerte und AVV unterschrieben? Einrichten darfst du
  vorher, live gehen erst mit unterschriebenem AVV.
- **Berufsgeheimnis (Frage 9.2).** Untersteht der Betrieb einem
  Berufsgeheimnis (Praxen, Art. 321 StGB), richtest du ihn nicht ein. Verweise
  auf AGB Ziffer 3.3 und `business/angebot.md` («Passt nicht»).
- **Lücken.** Fehlen Antworten, liste die offenen Fragen für den Kunden auf.
  Rate nichts, besonders keine Preise, Telefonnummern oder Zeiten.

## Schritt 1: Slug vergeben

Der Slug ist Ordnername, Teil der Webhook-Adresse
(`https://n8n.<domain>/webhook/<slug>-anfrage`) und steht im Formular-Baustein
auf der Kunden-Website. Er darf deshalb nichts Internes verraten.

- Muster laut `build_workflows.py`: `^[a-z0-9][a-z0-9-]{1,39}$`
- Aus dem Firmennamen bilden:
  - Kleinbuchstaben; ä→ae, ö→oe, ü→ue, é/è→e, à→a
  - Rechtsform weglassen (AG, GmbH, Sàrl, SA, KlG)
  - Leerzeichen und Satzzeichen werden zu `-`
  - Beispiel: «Muster Haustechnik GmbH» → `muster-haustechnik`
- Reserviert: `beispiel` (Vorlage), `betreiber` (eigener Posteingang), `demo`
  (Demo-Video).
- Der Ordner darf noch nicht existieren.

## Schritt 2: konfig.json schreiben

Nur `automation/kunden/beispiel/konfig.json` in den neuen Ordner kopieren,
nicht die gebauten Dateien, dann jedes Feld nach Teil B des Fragebogens
füllen. Die folgenden Regeln erklären, worauf es ankommt:

- **`wissen`.** Claude sagt nur zu, was hier steht. Der Qualitätstest lässt
  jeden Betrag durchfallen, der nicht in `wissen` vorkommt.
  - Nur Aussagen, die der Kunde als immer gültig bestätigt hat, je ein ganzer
    Satz.
  - Ausschlüsse aus Frage 4.2 als Satz: «Aufträge nehmen wir nur im Kanton
    Zürich an.»
  - Keine Werbeaussagen («schnellster Service»).
  - Preise nur, wenn der Kunde sie ausdrücklich nennen will und sie fest sind.
- **`notfall_hinweis`.** Nur bei einem Notdienst. Der Satz enthält die Nummer
  und sagt, wann sie gilt. Ohne Notdienst bleibt das Feld ein leerer Text
  `""`. Claude übernimmt den Satz nur bei Notfällen.
- **`unterschrift`.** Wörtlich aus Frage 3.3, Zeilen mit `\n` getrennt. Der
  Qualitätstest prüft sie Zeichen für Zeichen.
- **`ton`.** Aus 3.1 und 3.2, z. B. «freundlich, klar, per Sie». Bei «wie in
  der Anfrage»: «freundlich, klar; per Du, wenn die Anfrage duzt, sonst per
  Sie».
- **`leistungen`.** Kurze Begriffe, so wie der Kunde sie nennt, einer pro
  Eintrag. Claude ordnet Anfragen danach ein; zu allgemeine Begriffe führen zu
  falschen Kategorien.
- **`websites`.** `https://`-Adressen ohne Pfad und ohne Schrägstrich am Ende
  (`https://www.firma.ch`). Wenn beide erreichbar sind, mit und ohne `www`.
  Pflicht, wenn das Formular aktiv ist.
- **`geschaeftszeiten`.** 1 = Montag bis 7 = Sonntag. Bei einer Mittagspause
  Beginn und Ende des Tages eintragen; `von` liegt vor `bis`.
- **`kanaele`.**
  - `formular: true`, wenn die Website ein Formular hat, das der Kunde oder
    seine Webagentur durch den Baustein ersetzt. `formular_pfad: "anfrage"`.
  - `email: true` nur mit einer Weiterleitung als Kopie in ein eigenes
    KI-Postfach, nie mit dem Hauptpostfach, weil n8n abgerufene Mails als
    gelesen markiert. `email_postfach: "INBOX"`.
- **`ki`.** `claude-opus-5-5`, `aufwand: "low"`, Preise 4 und 20 USD pro
  Million Tokens. Ein anderes Modell nur nach einem Vergleich mit
  `qualitaetstest.mjs --modell` (bei Haiku auch `--aufwand medium`).
- **`bericht`.**
  - `minuten_pro_anfrage` zählt die gesparten Minuten: heute minus mit
    Entwurf. Frage 2.2 liefert nur den heutigen Wert. Bis zur Messung im
    Testbetrieb höchstens 6 eintragen.
  - `stille_alarm_tage`: 14, bei weniger als 20 Anfragen pro Monat 21.
  - `kosten_anzeigen: false`.
- **`abrechnung`.** 300 Anfragen inklusive, CHF 0.10 pro weitere,
  `an_betreiber: true`. Das gilt auch für Pilotkunden, denn der Pilotpreis
  betrifft nur die Einrichtung.
- **`betreiber` und `server`.** Für alle Kunden gleich: aus
  `automation/kunden/betreiber/konfig.json` übernehmen, falls vorhanden, sonst
  fragen.
- **`inhaber_email`.** Aus Frage 8.1.
- **Platzhalter.** `deploy/kunde.py ausrollen` bricht ab, solange
  `example.ch`, `Musterfirma` oder `000 00 00` irgendwo stehen. Alle ersetzen.

## Schritt 3: faelle.json schreiben

Lege `automation/kunden/<slug>/faelle.json` mit mindestens drei Fällen an. Das
Format steht in `automation/qualitaet/README.md`, ein Beispiel in
`beispiel/faelle.json`. Die 14 allgemeinen Fälle laufen ohnehin mit.

- **Quelle.** Die Beispielanfragen aus Frage 2.5 und die dringenden Fälle aus
  2.3.
- **IDs.** Klein, mit Bindestrichen, eindeutig. Keine darf einem der 14
  allgemeinen Fälle gleichen (`offerte`, `termin`, `notfall`, `reklamation`,
  `frage-gebiet`, `preisfrage`, `unklar`, `bewerbung`, `werbung`, `spam`,
  `injection`, `franzoesisch`, `englisch`, `weitergeleitet`), sonst bricht der
  Test mit «Testfall-ID doppelt» ab, bevor er etwas prüft. Am einfachsten mit
  Präfix: `k-englisch`, `k-heizungsausfall`.
- **Personendaten ersetzen.** Jeden echten Namen, jede E-Mail, Telefonnummer
  und Adresse durch erfundene ersetzen (E-Mails auf `@beispiel.org`). Den
  Inhalt behalten: was kaputt ist, ungefähr wo, wie dringend.
- **Dringend.** Jede dringende Art aus 2.3 wird ein Fall mit
  `"kategorie": ["notfall"]`, `"dringlichkeit": [4, 5]` und, wenn ein
  Notfall-Hinweis konfiguriert ist, `"notfall_hinweis": true`.
- **Werbung.** Störende Mails aus 2.4 werden ein Fall mit
  `"kategorie": ["werbung"]` und `"status": "freigabe"`. Werbung wird mit
  Etikett zugestellt; nur Spam (`"status": "spam"`) wird aussortiert.
- **Sprachen.** Kommen Anfragen auf Französisch oder Italienisch (3.4), ein
  Fall in dieser Sprache mit `"sprache": "fr"` oder `"it"`.
- **Preisfrage.** Ein Fall, der nach einem Preis fragt. Steht dazu etwas in
  `wissen` (z. B. «Offerten sind kostenlos»), prüft `"enthaelt"` darauf.
- **Erwartung nicht zu eng.** Wo zwei Kategorien vertretbar sind, beide
  angeben (`["angebotsanfrage", "terminwunsch"]`). Zu strenge Erwartungen
  erzeugen falsche Fehler.

## Schritt 4: Bauen

```bash
python3 automation/n8n/build_workflows.py --kunde <slug>
```

Jede Fehlermeldung nennt das Feld. Korrigieren und erneut bauen, bis
`geschrieben: …` für die Workflows, `build.json` und `formular-snippet.html`
erscheint.

## Schritt 5: Qualitätstest (kostet Geld)

Der Test ruft Claude wirklich auf: rund CHF 0.03 pro Fall mit Opus 5.5, also
etwa CHF 0.50 für 14 allgemeine plus eigene Fälle. Frag den Inhaber, bevor
du ihn startest. `--ja` nur verwenden, wenn er zugestimmt hat.

```bash
cd automation/qualitaet && npm install          # einmalig
ant auth login                                  # oder ANTHROPIC_API_KEY (Workspace «Qualitätstest» mit tiefem Limit)
node automation/qualitaet/qualitaetstest.mjs --kunde <slug>
```

Exit-Code 0 heisst alle bestanden, 1 mindestens ein Fall durchgefallen,
2 Abbruch. Lies danach den Bericht
`automation/kunden/<slug>/qualitaet/bericht-….md` ganz und frage bei jedem
Entwurf: Würde der Inhaber das so absenden?

| Befund | Korrektur |
|---|---|
| falsche Kategorie | `leistungen` genauer fassen; bei einem mehrdeutigen Fall die Erwartung erweitern |
| Betrag im Entwurf | Betrag nicht zusagen lassen: aus `wissen` streichen oder vom Kunden als fest bestätigen lassen |
| Grussformel fehlt | `unterschrift` exakt wie gewünscht |
| Ton zu förmlich oder zu locker | `ton` anpassen |
| Notfall ohne Nummer | `notfall_hinweis` enthält die Nummer |
| konkrete Uhrzeit im Entwurf | lesen: Ist das eine Zusage? Wenn ja, `wissen` prüfen |

Nach jeder Änderung neu bauen. Danach nur die betroffenen Fälle prüfen
(`--nur id,id`) und am Schluss einmal alle. Den Bericht zeigst du dem Kunden
vor dem Live-Gang.

## Schritt 6: Ausrollen (macht der Betreiber)

```bash
scp -r automation/kunden/<slug> root@SERVER:/opt/anfrageklar/automation/kunden/
ssh root@SERVER
cd /opt/anfrageklar && sudo python3 deploy/kunde.py ausrollen <slug>
```

`kunde.py` fragt die Zugangsdaten ab und speichert sie verschlüsselt in n8n:

- den Claude-Schlüssel aus dem eigenen Workspace des Kunden (Console →
  Workspaces → `kunde-<slug>`, Monatslimit etwa USD 20, siehe
  `deploy/ANLEITUNG.md`),
- den SMTP-Zugang (Absender, mit SSL oder STARTTLS),
- nur mit E-Mail-Kanal den IMAP-Zugang zum KI-Postfach. Das ist ein eigenes
  Postfach auf der Domain des Betreibers, z. B. `ki-<slug>@deine-domain.ch`,
  nie ein Postfach des Kunden. n8n ruft es nur mit SSL ab (meist Port 993).
  Der Server löscht darin jede Nacht die Mails, die älter als 30 Tage sind
  (AVV Anhang 1).

Diese Werte gibt der Betreiber nur auf dem Server ein, nie im Chat und nie in
eine Datei. Fügt jemand einen Schlüssel in den Chat ein, empfiehl, ihn in der
Console zu ersetzen.

## Schritt 7: Live-Gang

Arbeite die Checkliste «Live-Gang» in `automation/kunden/README.md` ab:

1. AVV unterschrieben.
2. Qualitätsbericht gezeigt.
3. Kanal eingerichtet: Formular-Baustein an die Webagentur, zusammen mit dem
   Textbaustein für die Datenschutzerklärung (AVV Anhang 3), oder
   Weiterleitung als Kopie.
4. Testanfrage über jeden Kanal geschickt.
5. Dem Inhaber gezeigt, wie er freigibt.
6. Pipeline auf `live` gesetzt.

Danach folgen 14 Tage Testbetrieb, die Abnahme und die Rechnung. Pilotkunden
messen zwei Wochen lang die Minuten pro Anfrage; der gemessene Wert ersetzt
die Annahme in `bericht.minuten_pro_anfrage`. Steht in der Pipeline ein
Partner, wird nach Abnahme und Zahlung die Provision fällig
(`business/verkauf/partnerprogramm.md`).

## Später ändern

Der Ablauf ist derselbe:

1. `konfig.json` anpassen.
2. Bauen.
3. Qualitätstest, mindestens für die betroffenen Fälle.
4. Auf den Server kopieren (`scp`).
5. `kunde.py ausrollen`.

Pausieren und Kündigung stehen in `automation/kunden/README.md`.

## Ergebnis melden

Kurz und vollständig:

- Slug und angelegte Dateien (Pfade)
- offene Fragen an den Kunden
- Ergebnis des Qualitätstests, oder dass er noch aussteht
- die nächsten Befehle für den Betreiber

Firmendaten bleiben lokal.
