# Fragebogen zur Einrichtung

> Vorlage. Der Kunde füllt Teil A aus (als PDF oder Word-Datei). Teil B ist nur
> für Anfrageklar und gehört nicht in die Version für den Kunden. Ausgefüllte
> Fragebögen und Beispielanfragen enthalten Kundendaten: ablegen in
> `business/privat/` oder `automation/kunden/<kunde>/`, nie ins Repository.

---

## Teil A: Fragebogen für den Kunden

Danke für Ihren Auftrag. Mit diesen Angaben richte ich Ihren KI-Posteingang
ein. Das Ausfüllen dauert etwa 20 Minuten. Was Sie nicht wissen, lassen Sie
leer; wir klären es im Einrichtungsgespräch.

### 1. Ihr Betrieb

1.1 Firmenname, so wie er in E-Mails erscheinen soll:

1.2 Branche in wenigen Worten (z. B. «Sanitär- und Heizungsbetrieb»):

1.3 Ihre Leistungen, eine pro Zeile (z. B. «Badsanierung», «Notdienst bei
Wasserschäden»):

1.4 Einsatzgebiet (z. B. «Stadt Zürich und Agglomeration»):

1.5 Adresse Ihrer Website:

### 2. Ihre Anfragen heute

2.1 Wie viele schriftliche Anfragen erhalten Sie ungefähr pro Monat
(Formular und E-Mail zusammen)?

2.2 Wie viele Minuten brauchen Sie heute für eine Anfrage, vom Lesen bis zur
Antwort? Eine Schätzung genügt; im Testbetrieb messen wir nach.

2.3 Welche Anfragen sind für Sie dringend?

2.4 Welche Mails stören, etwa Werbung, Lieferanten oder Stellenvermittler?

2.5 Bitte legen Sie 3 bis 5 typische Anfragen aus den letzten Monaten bei.
Schwärzen Sie Namen, Adressen und Telefonnummern. Ideal sind ein Notfall, eine
Offertanfrage, ein Terminwunsch und eine Reklamation.

### 3. Ton und Unterschrift

3.1 Wie sprechen Sie Ihre Kundschaft an?
☐ per Sie  ☐ per Du  ☐ wie in der Anfrage

3.2 Wie sollen die Antworten klingen (z. B. «freundlich, klar, kurz»)?

3.3 Grussformel und Unterschrift unter jeder Antwort, genau so, wie sie
erscheinen sollen:

3.4 In welchen Sprachen erhalten Sie Anfragen? Der Entwurf kommt jeweils in
der Sprache der Anfrage.

### 4. Was in den Antworten stehen darf

Die KI nennt keine Preise, Termine oder Zusagen, die hier nicht stehen.
Tragen Sie deshalb nur ein, was immer gilt.

4.1 Feste Aussagen, eine pro Zeile (z. B. «Besichtigungen und Offerten sind
kostenlos.», «Bürozeiten: Montag bis Freitag, 7–12 und 13–17 Uhr.»):

4.2 Was bieten Sie ausdrücklich nicht an, oder wo arbeiten Sie nicht (z. B.
«Keine Aufträge ausserhalb des Kantons Zürich»)?

### 5. Notdienst

5.1 Haben Sie einen Notdienst oder Pikettdienst?  ☐ ja  ☐ nein

5.2 Falls ja: für welche Fälle, zu welchen Zeiten, unter welcher Nummer?
Diesen Satz übernimmt die KI nur bei Notfällen in den Entwurf, z. B.: «Bei
Wasserschäden ausserhalb der Bürozeiten erreichen Sie unseren Pikettdienst
unter 044 …»

### 6. Geschäftszeiten

6.1 An welchen Tagen und zu welchen Zeiten ist Ihr Büro besetzt? Der
Monatsbericht zählt, wie viele Anfragen ausserhalb dieser Zeit eingehen.

### 7. Wie die Anfragen hereinkommen

7.1 Haben Sie ein Kontaktformular auf der Website?  ☐ ja  ☐ nein
Wer betreut die Website (Sie selbst oder eine Webagentur: Name und Kontakt)?
Mit welchem System ist sie gebaut (z. B. WordPress, Wix, Jimdo)?

7.2 An welche E-Mail-Adresse schreiben Ihnen Kundinnen und Kunden (z. B.
info@…)? Bei welchem Anbieter liegt das Postfach (z. B. Bluewin, Hostpoint,
Microsoft 365)?

7.3 Wer richtet die Weiterleitung ein (Sie selbst oder Ihre IT-Betreuung)?

### 8. Empfänger

8.1 An welche E-Mail-Adresse sollen die Freigabe-Mails gehen? Dorthin kommt
auch der Monatsbericht.

### 9. Datenschutz

9.1 Hat Ihre Website eine Datenschutzerklärung, und wer passt sie an? Den
Textbaustein liefere ich.

9.2 Enthalten Anfragen manchmal Gesundheitsangaben oder andere heikle Daten?
Unterstehen Sie einem Berufsgeheimnis?

### 10. Rechnung

10.1 Rechnungsadresse und E-Mail-Adresse für Rechnungen:

10.2 Zahlung für den Betrieb:  ☐ monatlich  ☐ jährlich im Voraus

---

## Teil B: Zuordnung zur Konfiguration (nur für Anfrageklar)

Aus den Antworten entsteht `automation/kunden/<kunde>/konfig.json` (Vorlage:
`automation/kunden/beispiel/konfig.json`, alle Felder in
`automation/kunden/README.md`). Der Claude-Code-Skill `neuer-kunde` führt
durch diese Schritte.

| Frage | Feld in `konfig.json` | Hinweis |
|---|---|---|
| – | `kunde.slug` | von Anfrageklar vergeben: `a-z`, `0-9`, `-`, z. B. `muster-haustechnik` |
| 1.1 | `kunde.firmenname` | |
| 1.2 | `kunde.branche` | |
| 1.3 | `kunde.leistungen` | eine Leistung pro Eintrag |
| 1.4 | `kunde.einsatzgebiet` | |
| 1.5 | `kunde.websites` | nur `https://`-Adressen; Pflicht, wenn das Formular aktiv ist |
| 2.1 | – | über 300 pro Monat: Mehranfragen ansprechen; unter 20: Nutzen offen rechnen |
| 2.2 | `bericht.minuten_pro_anfrage` | Das Feld zählt die gesparten Minuten: heute minus mit Entwurf. Bis zur Messung im Testbetrieb höchstens 6 |
| 2.3, 2.5 | `faelle.json` | Beispiele als Testfälle für den Qualitätstest, Namen durch erfundene ersetzen |
| 2.4 | – | im Qualitätstest prüfen, ob solche Mails als «werbung» oder «spam» landen |
| 3.1, 3.2 | `kunde.ton` | z. B. «freundlich, klar, per Sie» |
| 3.3 | `kunde.unterschrift` | Zeilen mit `\n` trennen |
| 3.4 | – | bei Französisch oder Italienisch einen Testfall in dieser Sprache anlegen |
| 4.1, 4.2 | `kunde.wissen` | nur belegte Aussagen, je ein ganzer Satz |
| 5.2 | `kunde.notfall_hinweis` | leer lassen, wenn es keinen Notdienst gibt |
| 6.1 | `geschaeftszeiten.tage`, `.von`, `.bis` | 1 = Montag; bei Mittagspause Beginn und Ende des Tages |
| 7.1 | `kanaele.formular`, `kanaele.formular_pfad` | `formular-snippet.html` an die Webagentur |
| 7.2, 7.3 | `kanaele.email`, `kanaele.email_postfach` | Weiterleitung als Kopie ins KI-Postfach; nie das Hauptpostfach anbinden |
| 8.1 | `kunde.inhaber_email` | |
| 9.1 | – | Textbaustein aus Anhang 3 des AVV senden |
| 9.2 | – | Berufsgeheimnis: nicht ohne Abklärung anbinden (AGB Ziffer 3.3) |
| 10 | – | Buchhaltung; Unterlagen in `business/privat/` |
