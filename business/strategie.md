# Businessplan KI-Posteingang

Stand 17. Dezember 2026. Zahlen zu Umsatz, Kosten und Zeit stammen aus
`business/finanzmodell.xlsx` (Basis-Szenario, wenn nicht anders vermerkt).
Belege zu Marktzahlen und Studien stehen im Abschnitt [Quellen](#quellen).
Keine Rechts- oder Steuerberatung: Status, Abgaben und Vorlagen vor dem Start
mit einer Treuhänderin oder einem Treuhänder klären.

## Kurzfassung

Der KI-Posteingang liest jede Anfrage, die ein Handwerks- oder
Dienstleistungsbetrieb über sein Kontaktformular oder per E-Mail erhält. Er
ordnet sie ein (Notfall, Angebotsanfrage, Reklamation und sechs weitere
Kategorien), bewertet die Dringlichkeit von 1 bis 5 und legt dem Betrieb einen
Antwortentwurf vor. Der Betrieb prüft den Entwurf und antwortet aus seinem
eigenen Postfach; an Endkunden geht nichts automatisch.

Zielkunden sind Gebäudetechnik- und Elektrobetriebe in der Deutschschweiz mit
3 bis 30 Mitarbeitenden. Hausverwaltungen und Garagen folgen als zweites Segment, sobald
das erste zehn zahlende Kunden hat. Der Betrieb kostet CHF 119 im Monat
inklusive 300 Anfragen, die Einrichtung CHF 890. Die ersten drei Kunden zahlen
für die Einrichtung CHF 490 und stellen dafür eine Referenz.

Das Geschäft braucht keinen Auftritt mit Gesicht. Erstgespräche entstehen über
Partner, persönliche Briefe, Verbände und ein Demo-Video als
Bildschirmaufnahme; sie laufen am Telefon mit geteiltem Bildschirm. Das
Impressum nennt trotzdem Name und Postadresse, ganz anonym geht es in der
Schweiz nicht.

Über den Erfolg entscheidet der Vertrieb, die Technik ist günstig. Ein Kunde
bringt im Basis-Szenario CHF 124 Deckungsbeitrag pro Monat, die KI kostet davon
rund CHF 2. Mit 4 bis 8 Erstgesprächen pro Monat und einer Abschlussquote von
25 % rechnet das Modell mit 15 Kunden nach 12 und 33 Kunden nach 24 Monaten. Im
zweiten Jahr bleiben so CHF 52'442 vor AHV und Einkommenssteuer, bei rund 11
Arbeitsstunden pro Woche. Mit 2 bis 4 Gesprächen und 15 % Abschlussquote
(konservativ) bringt das erste Jahr nur CHF 1'452. Der Kapitalbedarf ist klein:
Der grösste kumulierte Verlust liegt je nach Szenario zwischen CHF 837 und
CHF 1'698.

Ein Einkommen ist nicht garantiert. Der Plan setzt deshalb Prüfpunkte nach 3,
6 und 12 Monaten, an denen die gemessenen Zahlen über Weitermachen, Umbauen
oder Aufhören entscheiden.

## Geschäftsmodell

**Leistung.** Pro Kunde laufen auf einem Server in der Schweiz zwei Abläufe in
n8n: der Posteingang und ein Fehler-Alarm. Anfragen kommen über das
Kontaktformular der Website (Webhook) oder als Kopie aus dem E-Mail-Postfach
des Betriebs in ein eigenes KI-Postfach. Claude (Anthropic) ordnet ein und
schreibt den Entwurf. Der Betrieb erhält pro Anfrage eine E-Mail mit Kategorie,
Dringlichkeit, Zusammenfassung, fehlenden Angaben und Entwurf. Am 1. jedes
Monats folgt ein Bericht mit Anfragen pro Kategorie und gesparter Zeit.

**Sicherungen.** Fällt die KI aus, stellt der Ablauf die Anfrage ohne Entwurf
zu und meldet das dem Betreiber. Bleiben Anfragen ungewöhnlich lange aus,
alarmiert der Stille-Alarm (Formular kaputt, Weiterleitung abgestellt).
Unklare Fälle landen als «manuell prüfen» beim Betrieb. Vor dem Live-Gang
laufen mindestens 17 Testanfragen mit echten KI-Aufrufen durch genau den Code,
den n8n ausführt (`automation/qualitaet/`).

**Abgrenzung.** Kunden erhalten nie Zugang zu n8n. Sie sehen nur die
weitergeleiteten Anfragen und den Monatsbericht. Das hält die Nutzung innerhalb
der n8n-Lizenz (siehe [Risiken](#risiken-und-gegenmassnahmen)) und macht den
Betrieb für den Kunden wartungsfrei.

**Technische Basis.** Die Konfiguration eines Kunden steht in einer Datei
(`automation/kunden/<kunde>/konfig.json`), ein Befehl baut die Abläufe und
spielt sie auf den Server (`deploy/kunde.py ausrollen <kunde>`). Server, Domain
und Claude-Konto gehören dem Betreiber; pro Kunde gibt es einen eigenen
Claude-Workspace mit Ausgabenlimit. Einrichtung und Betrieb sind in
`deploy/ANLEITUNG.md` beschrieben.

## Zielmarkt

### Segmente

| Segment | Grösse | Rolle im Plan |
|---|---|---|
| Gebäudetechnik (Sanitär, Heizung, Lüftung, Klima, Spengler) | rund 8'000 Betriebe mit rund 70'000 Beschäftigten [1] | Startsegment |
| Elektroinstallation | EIT.swiss vertritt rund 2'000 Unternehmen mit über 40'000 Mitarbeitenden [2] | Startsegment, gleiche Ansprache |
| Immobilienbewirtschaftung | SVIT Schweiz: 2'732 Mitglieder [3] | zweites Segment, mehr Anfragen pro Betrieb |
| Garagen und Carrosserien | Zahl vor dem Einstieg erheben (Branchenverband AGVS) | zweites Segment |

Die Marktgrösse begrenzt das Geschäft in den ersten Jahren nicht.
Gebäudetechnik, Elektro und Immobilienbewirtschaftung zusammen umfassen gut
12'000 Betriebe oder Mitglieder. Die 33 Kunden des Basis-Szenarios nach
24 Monaten entsprechen davon knapp 0.3 %, die 76 Kunden des optimistischen
Szenarios knapp 0.6 %. Begrenzend wirken die Zahl der Gespräche, die eine
Person führen kann, und das Vertrauen in einen neuen Anbieter.

### KI-Nutzung in Schweizer KMU

Die KMU-Arbeitsmarktstudie 2026 von AXA (durchgeführt von Sotomo, 336 befragte
KMU, März 2026) ergibt: 35 % der KMU integrieren KI bewusst in ihre Prozesse,
39 % erproben sie, 26 % nutzen sie noch nicht. Unter den Einsatzzwecken steht
Korrespondenz mit 42 % an zweiter Stelle nach Übersetzungen (47 %). 47 % der
KMU mit KI-Erfahrung erwarten Zeitersparnis ohne Auswirkung auf die
Stellenzahl [4].

Drei Viertel der befragten KMU haben KI also schon eingesetzt oder getestet,
häufig als Chatfenster, in das man einen Text kopiert. Im Erstgespräch muss
deshalb niemand erklären, was KI ist; die Demo zeigt, welche Handgriffe
wegfallen, wenn Einordnung und Entwurf schon im Posteingang liegen.

### Kundenprofil

- Inhabergeführt, 3 bis 30 Mitarbeitende, Deutschschweiz
- 20 bis 150 schriftliche Anfragen im Monat über Formular und E-Mail
- Inhaber oder eine Bürokraft bearbeitet Anfragen nebenbei, oft abends
- Notdienst oder dringende Fälle (Wasserschaden, Heizungsausfall)
- Website mit Kontaktformular oder ein zentrales E-Mail-Postfach (info@)

Zum Start ausgeschlossen: Arzt-, Zahnarzt- und Therapiepraxen wegen des
Berufsgeheimnisses (StGB Art. 321) und Kunden ausserhalb der Schweiz wegen der
zusätzlichen Pflichten nach DSGVO (Details in `business/schweiz-checkliste.md`).

## Kundenproblem

Schriftliche Anfragen kommen in kleinen Betrieben bei der Person an, die
tagsüber auf der Baustelle oder in der Werkstatt steht. Gelesen wird abends
oder am nächsten Morgen. Ein Notfall im Kontaktformular fällt dann so spät auf
wie eine Lieferantenwerbung, Offerten verzögern sich, und Interessenten fragen
in der Zwischenzeit beim nächsten Betrieb an.

Die Studie «The Short Life of Online Sales Leads» (Harvard Business Review,
März 2011) untersuchte die Reaktionszeit von US-Firmen auf Web-Anfragen und
fand, dass die meisten Firmen zu langsam antworten; wer innert einer Stunde
reagierte, erreichte den Interessenten häufiger [5]. Den Volltext mit den oft
zitierten Faktoren habe ich nicht geprüft, und die Studie betrifft weder die
Schweiz noch das Handwerk. Verkaufsunterlagen nennen deshalb keinen Faktor;
die Pilotkunden messen die Wirkung selbst.

Für den Zeitbedarf rechnet das Modell mit 10 Minuten pro Anfrage ohne und
3 Minuten mit vorbereitetem Entwurf. Beide Werte sind Annahmen. Die
Pilotkunden messen sie zwei Wochen lang (Strichliste oder Zeiterfassung);
danach ersetzen die gemessenen Werte die Annahmen im Monatsbericht
(`bericht.minuten_pro_anfrage`) und im Nutzenrechner.

## Angebot und Preise

### Preisliste

| Position | Preis | Inhalt |
|---|---|---|
| Einrichtung | CHF 890 einmalig | Fragebogen, Konfiguration, Qualitätstest, Anbindung Formular oder Weiterleitung, 14 Tage Testbetrieb |
| Einrichtung Pilot | CHF 490 einmalig | wie oben, für die ersten 3 Kunden gegen Referenz (Name, Zitat, gemessene Zahlen) |
| Betrieb | CHF 119 pro Monat | Server in der Schweiz, KI-Nutzung bis 300 Anfragen, Updates, Überwachung, Monatsbericht, kleine Anpassungen |
| Mehranfragen | CHF 0.10 pro Anfrage über 300 | Spam und Werbung zählen nicht |
| Erweiterung | ab CHF 490 einmalig | weiterer Ablauf, z. B. Belege erfassen oder Bewertungen anfragen |

Keine Mehrwertsteuer, solange der Umsatz unter CHF 100'000 im Jahr bleibt.
Kündigung monatlich. Die Preise stimmen mit `website/index.html` und
`business/angebot.md` überein und müssen bei jeder Änderung an allen drei
Stellen angepasst werden.

### Preisbegründung

- **Betrieb.** Bei 40 Anfragen im Monat und 7 gesparten Minuten pro Anfrage
  spart der Betrieb 4.7 Stunden. Zu einem internen Ansatz von CHF 90 sind das
  CHF 420 im Monat; der Betriebspreis entspricht 28 % davon (Blatt
  Kundennutzen, alle Werte Annahmen). Ein zusätzlicher Auftrag pro Halbjahr
  ist dabei noch nicht eingerechnet.
- **Inklusive 300 Anfragen.** Die Szenarien rechnen mit 40 bis 90 Anfragen pro
  Kunde. Die Grenze schützt vor Ausreissern, etwa einer grossen
  Hausverwaltung. Eine Mehranfrage kostet rund CHF 0.03 KI und bringt CHF 0.10.
- **Einrichtung.** Geplant sind 6 Stunden pro Kunde; CHF 890 ergeben rund
  CHF 148 pro Stunde. Der Pilotpreis ergibt rund CHF 82 pro Stunde und ist als
  Investition in Referenzen gedacht.
- **KI-Kosten.** Geschätzt CHF 0.034 pro Anfrage (3'000 Tokens Eingabe,
  1'500 Ausgabe, `claude-opus-5-5` zu USD 4 und USD 20 pro Million Tokens,
  CHF 0.80 pro USD). Dreimal höhere KI-Preise senken das Ergebnis des zweiten
  Jahres um 2 % (siehe Einflussgrössen). Den gemessenen Wert liefert die
  `[ABRECHNUNG]`-Mail am 1. jedes Monats.

### Zusatzoptionen (nicht im Finanzmodell)

- **Jahresvorauszahlung:** 12 Monate für CHF 1'309 (11 × CHF 119). Bessere
  Liquidität, weniger Kündigungen.
- **Testbetrieb ohne Risiko:** Wer nach den 14 Tagen nicht weitermachen will,
  zahlt nur die Hälfte der Einrichtung und keinen Betrieb. Nur anbieten, wenn
  ein Abschluss an der Unsicherheit scheitert.
- **Preisanpassung:** Ab 10 zahlenden Kunden mit Referenzen kostet die
  Einrichtung für Neukunden CHF 1'290. Bestehende Kunden behalten ihren
  Betriebspreis mindestens 12 Monate.
- **Empfehlungsbonus:** Ein Monat Betrieb gratis für jeden Kunden, dessen
  Empfehlung zu einem Abschluss führt.

## Wettbewerb und Positionierung

| Alternative des Betriebs | Stärke | Schwäche | Antwort im Gespräch |
|---|---|---|---|
| Alles bleibt, wie es ist | kostet nichts Zusätzliches | Anfragen warten bis abends, Notfälle fallen spät auf | Nutzenrechner mit den Zahlen des Betriebs |
| ChatGPT, Copilot oder Gemini selbst nutzen | oft schon bezahlt, flexibel | jede Anfrage kopieren und einfügen, kein Firmenwissen, keine Übersicht, Datenschutz ungeklärt | läuft im Posteingang ohne Zutun, kennt Leistungen und Notdienst, Monatsbericht, Vertrag zur Auftragsbearbeitung |
| KI-Telefonassistent (Anbieter aus Deutschland, laut Anbieter-Blogs rund EUR 50 bis 200 pro Monat) [6] | nimmt Anrufe an | schriftliche Anfragen bleiben liegen | ergänzt sich mit dem KI-Posteingang |
| Helpdesk- oder CRM-Software mit KI | viele Funktionen | Einführung, Schulung, Lizenz pro Person | nichts Neues zu lernen, das gewohnte Postfach bleibt |
| Agentur oder IT-Dienstleister mit Einzelprojekt | individuell | teurer, Betrieb und Wartung oft unklar | als Partner gewinnen |
| Bürokraft in Teilzeit | erledigt mehr als Anfragen | Lohnkosten, Ferien, Abwesenheiten | Entlastung für die vorhandene Bürokraft |

**Positionierung.** Für Inhaber von Gebäudetechnik- und Elektrobetrieben in der
Deutschschweiz, die Anfragen nebenbei bearbeiten: Der KI-Posteingang ordnet jede
schriftliche Anfrage in Sekunden ein und legt einen Antwortentwurf in der
Sprache des Betriebs bereit. Fester Monatspreis, Server in der Schweiz, keine
neue Software, und jede Antwort gibt der Betrieb selbst frei.

## Kundengewinnung ohne Gesicht

Gesichtslos heisst hier: kein Gesicht in Videos, Bildern und Werbung. Inhalte
sind Bildschirmaufnahmen, Grafiken und Texte unter dem Markennamen; Gespräche
laufen am Telefon oder per Video ohne Kamera. Name und Adresse stehen im
Impressum (UWG Art. 3 Abs. 1 lit. s).

### Kanäle nach Priorität

1. **Partner.** Treuhänder, Webagenturen und IT-Supporter betreuen genau die
   Zielbetriebe. Webagenturen bauen die Kontaktformulare, IT-Supporter
   verwalten die Postfächer. Provision CHF 150 pro abgeschlossenem Kunden,
   Bedingungen in `business/verkauf/partnerprogramm.md`. Ziel: 5 aktive
   Partner bis Monat 6.
2. **Persönliche Briefe.** Adressierte, einzeln geschriebene Briefe an 15 bis
   20 Betriebe pro Woche, mit QR-Code zum Demo-Video und einem konkreten
   Gesprächsangebot. Nachfassen per Telefon nach 5 bis 7 Tagen. Vorher im
   Telefonverzeichnis prüfen, ob der Betrieb einen Sterneintrag hat; der Stern
   schliesst Werbung allgemein aus (UWG Art. 3 Abs. 1 lit. u).
3. **Verbände und Gewerbevereine.** Mitgliedschaft im lokalen Gewerbeverein,
   Fachbeitrag oder Inserat in Verbandsmitteilungen, Angebot für ein
   Mitgliederwebinar mit Bildschirmdemo.
4. **Website, Demo-Video und Fachartikel.** Ein Video von 90 Sekunden und eine
   Kurzfassung von 30 Sekunden (Drehbuch in `business/verkauf/`), dazu ein
   Fachartikel pro Monat zu einem konkreten Fall, etwa dem Erkennen von
   Notfällen im Kontaktformular. Die Website-Demo zeigt das Ergebnis ohne
   Anmeldung.
5. **Empfehlungen** zufriedener Kunden, angestossen beim Monatsbericht nach
   dem dritten Monat.
6. **Telefon.** Nur an Nummern ohne Sterneintrag und mit angezeigter eigener
   Nummer (UWG Art. 3 Abs. 1 lit. u und v), am besten als Nachfassen auf einen
   Brief.

Nicht erlaubt und nicht geplant: Massen-E-Mails ohne Einwilligung (UWG Art. 3
Abs. 1 lit. o, gilt auch zwischen Firmen) und gekaufte Adresslisten für
E-Mail-Werbung. Jede Kontaktaufnahme kommt mit Quelle und Datum in die
Pipeline (`business/pipeline-vorlage.csv`), damit sich jederzeit belegen lässt,
woher ein Kontakt stammt.

### Gesprächsbedarf

Das Basis-Szenario braucht 4 Erstgespräche pro Monat in den Monaten 1 bis 3,
6 in den Monaten 4 bis 12 und 8 ab Monat 13. Wie viele Briefe, Partnerkontakte
und Artikel es für ein Erstgespräch braucht, ist offen. Die ersten drei Monate
messen das; die Wochenauswertung rechnet daraus den Aufwand pro Gespräch und
pro Kanal.

## Verkaufsprozess

| Schritt | Inhalt | Dauer | Unterlage |
|---|---|---|---|
| 1. Erstkontakt | Brief, Partner, Website, Verband | – | `business/verkauf/nachrichten.md` |
| 2. Erstgespräch | Ablauf heute, Anzahl Anfragen, Notdienst, Nutzenrechner | 20 Minuten | `business/verkauf/erstgespraech.md`, Blatt Kundennutzen |
| 3. Demo | Bildschirmdemo mit Beispielanfragen aus der Branche | 15 Minuten, oft im Erstgespräch | Website-Demo, Demo-Video |
| 4. Offerte | Preis, Leistungen, Ablauf, Pilotkonditionen | innert 24 Stunden | `business/vertraege/offerte-vorlage.md` |
| 5. Nachfassen | Fragen klären, Einwände beantworten | nach 3 und 10 Tagen | Einwände in `erstgespraech.md` |
| 6. Auftrag | Offerte unterschrieben, Vertrag zur Auftragsbearbeitung | – | `business/vertraege/` |
| 7. Onboarding | Fragebogen, typische Anfragen, Weiterleitung oder Formular | 2 bis 5 Werktage | `business/vertraege/onboarding-fragebogen.md` |
| 8. Qualitätstest und Live-Gang | alle Testfälle bestanden, Bericht gelesen | 1 Tag | `automation/qualitaet/` |
| 9. Testbetrieb und Abnahme | 14 Tage, danach Rechnung | 14 Tage | QR-Rechnung |

Ziel für die Abschlussquote im Basis-Szenario: 25 % der Erstgespräche.

## Lieferung und Betrieb

- **Zeitbudget:** 6 Stunden pro Einrichtung, 0.5 Stunden Betreuung pro Kunde
  und Monat, 2 Stunden pro Monat für Updates und Sicherungen. Bei 33 Kunden
  sind das rund 19 Stunden Betreuung und Betrieb im Monat.
- **Routine pro Monat:** Am 1. kommen Monatsberichte und `[ABRECHNUNG]`-Mails.
  Mehranfragen verrechnen, Fälle «manuell prüfen» ansehen, n8n- und
  Server-Updates nach `deploy/ANLEITUNG.md` einspielen.
- **Server:** 2 GB Arbeitsspeicher bis rund 10 Kunden, danach 4 GB. Tägliche
  Sicherung, Wiederherstellung beschrieben und einmal pro Quartal geprobt.
- **Datenschutz:** Vertrag zur Auftragsbearbeitung mit jedem Kunden (DSG
  Art. 9), Datenschutzhinweis für dessen Website, Datenverarbeitungsvertrag mit
  Anthropic und dem Hoster. Erfolgreiche Abläufe speichert n8n nicht, fehlerhafte
  14 Tage zur Fehlersuche. KI-Postfächer löschen Mails nach 30 Tagen.
- **Abrechnung:** QR-Rechnung, Betrieb monatlich oder jährlich im Voraus,
  Mehranfragen mit der nächsten Rechnung.

## Wirtschaftlichkeit

### Szenarien

| Kennzahl | Konservativ | Basis | Optimistisch |
|---|---:|---:|---:|
| Erstgespräche pro Monat (Monate 1–3 / 4–12 / ab 13) | 2 / 3 / 4 | 4 / 6 / 8 | 6 / 10 / 12 |
| Abschlussquote | 15 % | 25 % | 35 % |
| Kündigungsrate pro Monat | 3 % | 2 % | 1.5 % |
| Kunden nach 12 Monaten | 4.3 | 14.9 | 35.1 |
| Kunden nach 24 Monaten | 9.1 | 33.2 | 75.7 |
| Wiederkehrender Umsatz pro Monat nach 24 Monaten | CHF 1'080 | CHF 3'955 | CHF 9'010 |
| Umsatz Jahr 1 | CHF 6'035 | CHF 23'528 | CHF 56'142 |
| Umsatz Jahr 2 | CHF 16'178 | CHF 57'499 | CHF 130'409 |
| Ergebnis vor AHV und Steuern, Jahr 1 | CHF 1'452 | CHF 18'127 | CHF 48'618 |
| Ergebnis vor AHV und Steuern, Jahr 2 | CHF 12'896 | CHF 52'442 | CHF 121'262 |
| Arbeitsstunden pro Woche, Jahr 2 | 5.3 | 11.0 | 20.1 |
| Ergebnis pro Arbeitsstunde, Jahr 1 | CHF 7 | CHF 50 | CHF 78 |
| Ergebnis pro Arbeitsstunde, Jahr 2 | CHF 46 | CHF 91 | CHF 116 |
| Kumuliertes Ergebnis erstmals positiv | Monat 10 | Monat 4 | Monat 2 |
| Grösster kumulierter Verlust | CHF 1'698 | CHF 1'295 | CHF 837 |
| MWST-Schwelle erreicht | nein | nein | Monat 19 |

Kundenzahlen sind Erwartungswerte, deshalb mit Kommastelle. Das Ergebnis ist
vor AHV und Einkommenssteuer gerechnet; die eigene Arbeitszeit ist nicht als
Kosten verbucht, sondern als Stunden ausgewiesen.

### Kundenwert

| Pro Kunde (Basis) | Wert |
|---|---:|
| Umsatz pro Monat (Betrieb und anteilige Erweiterungen) | CHF 127.17 |
| KI-Kosten pro Monat (60 Anfragen) | CHF 2.02 |
| KI-Postfach pro Monat, Durchschnitt | CHF 1.00 |
| Deckungsbeitrag pro Monat | CHF 124.15 |
| Bruttomarge | 97.6 % |
| Erwartete Kundendauer bei 2 % Kündigungen | 50 Monate |
| Kundenwert über die Dauer, inkl. Einrichtung, abzüglich Provision | CHF 7'053 |
| Arbeitszeit über die Dauer, inkl. Akquise | 37 Stunden |
| Kundenwert pro Arbeitsstunde | CHF 191 |

### Einflussgrössen

Jede Zeile ändert im Basis-Szenario genau eine Annahme und lässt alle anderen
stehen (nachgerechnet mit `business/finanzmodell.xlsx`).

| Änderung gegenüber Basis | Kunden nach 24 Monaten | Ergebnis Jahr 2 vor AHV und Steuern | Differenz |
|---|---:|---:|---:|
| keine (Basis) | 33.2 | CHF 52'442 | – |
| Erstgespräche wie konservativ (2 / 3 / 4 pro Monat) | 16.6 | CHF 24'811 | −53 % |
| Abschlussquote 15 % statt 25 % | 19.9 | CHF 30'347 | −42 % |
| Betriebspreis CHF 99 statt CHF 119 | 33.2 | CHF 46'759 | −11 % |
| Kündigungsrate 3 % statt 2 % pro Monat | 30.3 | CHF 50'028 | −5 % |
| KI-Preise dreimal so hoch | 33.2 | CHF 51'297 | −2 % |
| Erweiterungen bei 10 % statt 20 % der Kunden pro Jahr | 33.2 | CHF 51'282 | −2 % |
| Einrichtung CHF 1'290 statt CHF 890, gleiche Abschlussquote | 33.2 | CHF 62'042 | +18 % |

Die Zahl der Erstgespräche und die Abschlussquote bestimmen das Ergebnis,
Preis und Kündigungen folgen mit Abstand, die KI-Kosten spielen kaum eine
Rolle. Deshalb gehört die meiste Arbeitszeit der ersten Monate dem Vertrieb.
Die höhere Einrichtung wirkt nur, wenn die Abschlussquote
hält; sie kommt deshalb erst mit Referenzen (siehe Zusatzoptionen).

Im konservativen Fall ist das erste Jahr praktisch unbezahlte Aufbauarbeit:
CHF 7 pro Stunde. Wer den Aufbau neben einer Anstellung betreibt, plant das
ein und hält sich an die Prüfpunkte.

Im optimistischen Szenario wird die MWST-Schwelle von CHF 100'000 Umsatz in
Monat 19 erreicht. Dann sind Anmeldung und Abrechnung mit 8.1 % nötig; für
Geschäftskunden mit Vorsteuerabzug ändert sich der Preis effektiv nicht.

### Abgaben

- AHV als Selbständige: Rückstellung 10 % des Gewinns (sinkende Skala, voller
  Satz ab CHF 60'500; Mindestbeitrag CHF 530, 2027 CHF 541). Nebenerwerb bis
  CHF 2'500 pro Jahr ist nur auf Wunsch beitragspflichtig.
- Einkommenssteuer: im Modell nicht enthalten, mit der Treuhand schätzen und
  monatlich zurücklegen.
- Säule 3a: Ohne Pensionskasse bis 20 % des Nettoeinkommens abziehbar
  (höchstens CHF 36'288 im Jahr 2026).

## Risiken und Gegenmassnahmen

| Risiko | Wahrscheinlichkeit | Wirkung | Gegenmassnahme |
|---|---|---|---|
| Zu wenige Erstgespräche | hoch | hoch | Partner ab Monat 1 aufbauen, Kanäle wöchentlich messen, Prüfpunkt Monat 3 |
| Abschlussquote unter 15 % | mittel | hoch | Einwände protokollieren, Demo mit Branchenbeispielen, Testbetrieb ohne Risiko anbieten |
| n8n-Lizenz | tief | hoch | siehe unten |
| Abhängigkeit von Anthropic (Ausfall, Preis, Modellwechsel) | mittel | mittel | Zustellung ohne KI bei Ausfall, KI-Kosten unter 2 % des Umsatzes, Qualitätstest vor jedem Modellwechsel |
| Falsche Einordnung oder schlechter Entwurf | mittel | mittel | Betrieb gibt jede Antwort frei, Kategorie «manuell prüfen», Testfälle pro Kunde, Quote im Monatsbericht |
| Datenschutzvorfall | tief | hoch | Server in der Schweiz, keine Speicherung erfolgreicher Abläufe, MFA, Updates monatlich, Berufshaftpflicht |
| Microsoft oder Google bauen ähnliche Funktionen ins Postfach ein | mittel | mittel | Einrichtung auf den Betrieb zugeschnitten, Monatsbericht, persönlicher Betrieb; Erweiterungen als zweites Standbein |
| Zeit des Gründers (Nebenerwerb, Krankheit, Ferien) | mittel | hoch | Arbeitsvertrag prüfen, Wochenbudget aus dem Modell, Abläufe dokumentiert, Alarme per Mail |
| Kaltakquise verletzt UWG | tief | mittel | nur Kanäle aus dem Abschnitt Kundengewinnung, Quelle jedes Kontakts in der Pipeline |
| Server-Ausfall | tief | mittel | Uptime-Überwachung, tägliche Sicherung, geprobte Wiederherstellung |

### n8n-Lizenz

n8n steht unter der Sustainable Use License. Die offizielle Lizenz-FAQ erlaubt
ausdrücklich, Automatisierungen für Kunden auf der eigenen Instanz zu bauen
und zu betreiben, solange die Kunden sie nicht selbst erstellen oder ändern
können, und nennt keine Obergrenze für die Zahl der Kunden. Nicht erlaubt sind
n8n als Dienst, in dem Kunden eigene Workflows bauen, und White-Labeling [7].

Daraus folgen drei Regeln: Kunden erhalten nie Zugang zum Editor; alle
Zugangsdaten (Claude-Workspaces, Absender, KI-Postfächer) gehören dem
Betreiber; im Zweifel vor einer Änderung des Modells bei license@n8n.io
nachfragen. Ausweichplan: Die Logik liegt als JavaScript in
`automation/n8n/src/` und lässt sich in einen eigenen Node.js-Dienst
übertragen.

## Kennzahlen

| Kennzahl | Rhythmus | Ziel | Quelle |
|---|---|---|---|
| Erstkontakte pro Kanal | wöchentlich | Aufwand pro Gespräch kennen | Pipeline |
| Erstgespräche | wöchentlich | Basis: 1 bis 2 pro Woche | Pipeline |
| Abschlussquote | monatlich, rollend über 3 Monate | ≥ 25 % | Pipeline |
| Zahlende Kunden und wiederkehrender Umsatz | monatlich | nach Szenario | `kunde.py status`, Buchhaltung |
| Kündigungen | monatlich | ≤ 2 % pro Monat | Buchhaltung |
| Anfragen pro Kunde | monatlich | Annahme 60 prüfen | `[ABRECHNUNG]`-Mail |
| Anteil «manuell prüfen» | monatlich | ≤ 2 %, nach 3 Monaten neu festlegen | `[ABRECHNUNG]`-Mail |
| KI-Kosten pro Anfrage | monatlich | ≤ CHF 0.05 | `[ABRECHNUNG]`-Mail |
| Stunden pro Einrichtung | pro Kunde | ≤ 6 | Zeiterfassung |
| Arbeitsstunden pro Woche | wöchentlich | im Rahmen des Wochenbudgets | Zeiterfassung |

Die Wochenauswertung (Claude-Code-Skill `wochenreview`) fasst Pipeline,
Kundenstatus und Stunden zusammen und vergleicht sie mit dem Szenario.

## Fahrplan für 12 Monate

| Zeitraum | Schwerpunkt | Ergebnis |
|---|---|---|
| Monat 1 | Fundament: Treuhand, AHV-Anmeldung, Arbeitsvertrag, Domain, Server, eigener Posteingang, Website, Vorlagen rechtlich prüfen | System läuft für den eigenen Betrieb, Website online |
| Monate 1–3 | Piloten: Briefe, erste Partner, 3 Pilotkunden zum Pilotpreis, Zeit pro Anfrage messen | 3 Kunden live, erste Fallstudie mit gemessenen Zahlen |
| Monate 4–6 | Standardpreis, Partnerprogramm, Demo-Video, ein Fachartikel pro Monat | 5 aktive Partner, rund 7 Kunden (Basis) |
| Monate 7–12 | zweites Segment testen, erste Erweiterung als Produkt, Preise überprüfen | rund 15 Kunden (Basis), Entscheid über Preiserhöhung |

Die Aufgaben der ersten 90 Tage stehen als Checkliste in
`business/90-tage-plan.md`.

## Prüfpunkte

| Zeitpunkt | Messgrösse | Unter dem konservativen Szenario | Im Basis-Szenario oder darüber |
|---|---|---|---|
| Monat 3 | Erstgespräche seit Start | unter 6: Kanal und Botschaft wechseln, Partner verstärken | ab 12: weiter nach Plan |
| Monat 3 | Abschlüsse | 0 bei mindestens 6 Gesprächen: Angebot, Demo oder Segment ändern | ab 3: Pilotphase abschliessen |
| Monat 6 | Zahlende Kunden | unter 2: Segment wechseln oder Aufhören prüfen | ab 7: Standardpreis bestätigen, Partner ausbauen |
| Monat 12 | Zahlende Kunden | unter 4: geordnet aufhören oder Modell grundlegend ändern | ab 15: Einrichtungspreis erhöhen, zweites Segment |

Liegt ein Wert zwischen den beiden Spalten, geht es nach Plan weiter, und die
schwächste Stufe des Verkaufsprozesses bekommt den nächsten Monat Vorrang.
Geordnet aufhören heisst: Kunden mindestens drei Monate im Voraus informieren,
Daten nach Vertrag löschen, Server und Konten kündigen.

## Lernplan

| Woche | Thema | Material |
|---|---|---|
| 1–2 | n8n-Grundlagen: Workflows, Credentials, Webhooks, Ausführungen | n8n-Kurse Level 1 und 2 (docs.n8n.io/courses), `automation/README.md` |
| 3–4 | Claude API: Anweisungen, strukturierte Ausgabe, Kosten | Anthropic-Dokumentation (platform.claude.com/docs), `automation/n8n/src/claude_anfrage.js`, Qualitätstest selbst ausführen |
| 5–6 | Betrieb: Server, Docker, Sicherung, Wiederherstellen | `deploy/ANLEITUNG.md`, Wiederherstellung einmal proben |
| 7–8 | Datenschutz: Auftragsbearbeitung, technische und organisatorische Massnahmen | EDÖB (edoeb.admin.ch), DSG Art. 9 und 19 auf fedlex.admin.ch, `business/vertraege/avv-vorlage.md` |
| 9–10 | Werberecht und Akquise | UWG Art. 3 auf fedlex.admin.ch, `business/schweiz-checkliste.md` |
| 11–12 | Selbständigkeit: Buchhaltung, QR-Rechnung, AHV | KMU-Portal (kmu.admin.ch), Treuhandgespräch |
| laufend | Verkauf | eigene Gesprächsnotizen, Einwände in `business/verkauf/erstgespraech.md` ergänzen |

## Quellen

1. Branchenlösung Nr. 80 «Betriebe der Gebäudetechnik-Branchen», Kurzbeschrieb
   der EKAS (Eidgenössische Koordinationskommission für Arbeitssicherheit):
   rund 8'000 Betriebe, rund 70'000 Beschäftigte. Stichtag im Dokument nicht
   eindeutig. Das PDF war unter
   `ekas.admin.ch/fileadmin/Dokumente/Kurzbeschriebe_ueBL_ASA-Loesungen/Branchenloesungen/DE/BL_80_Betriebe_der_Gebaeudetechnik-Branchen.pdf`
   veröffentlicht und ist seit Dezember 2026 dort nicht mehr abrufbar. Vor
   einer Verwendung gegenüber Dritten durch eine aktuelle Zahl ersetzen
   (Bundesamt für Statistik, Unternehmensstatistik STATENT).
2. EIT.swiss, «Politische Schwerpunkte 2025»: gut 2'000 Unternehmen der
   Elektrobranche mit über 40'000 Mitarbeitenden, jährlich rund 3'000
   Lehrabschlüsse.
   https://www.eit.swiss/fileadmin/user_upload/documents/Branche/Politik/EITswiss_Politische_Schwerpunkte_2025.pdf
3. immobilia (Verbandszeitschrift SVIT Schweiz), Ausgabe 10/2025: «Seit 2010
   hat sich die Anzahl SVIT-Mitglieder um 70 % auf aktuell 2732 erhöht.»
   https://a.storyblok.com/f/314427/x/9bbb567c30/immobilia_1025_low.pdf
4. AXA Schweiz, Medienmitteilung vom 15. September 2026 zur
   KMU-Arbeitsmarktstudie (Sotomo, 336 KMU, 11. bis 18. März 2026).
   https://www.axa.ch/de/ueber-axa/medien/medienmitteilungen/aktuelle-medienmitteilungen/2026/20260915-kmu-arbeitsmarktstudie-kuenstliche-intelligenz.html
5. James B. Oldroyd, Kristina McElheran, David Elkington: «The Short Life of
   Online Sales Leads», Harvard Business Review, März 2011. Geprüft wurde nur
   die frei zugängliche Einleitung.
   https://hbr.org/2011/03/the-short-life-of-online-sales-leads
6. Preisangaben zu KI-Telefonassistenten stammen aus Blogs der Anbieter
   (z. B. https://zeeg.me/de/blog/content/ki-telefonassistent-handwerk) und
   sind Werbeaussagen, keine unabhängigen Erhebungen.
7. n8n, Sustainable Use License FAQ.
   https://docs.n8n.io/n8n-community-license/community-license/license-faq
8. Schweizer Abgaben, Schwellen und Werberecht mit Belegen:
   `business/schweiz-checkliste.md` und
   `research_notes/Faceless KI Business Automatisierung/schweiz_recht_steuern.md`.
