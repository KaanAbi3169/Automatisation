# Erstgespräch: Leitfaden und Einwände

20 Minuten am Telefon oder per Video ohne Kamera, Bildschirm geteilt. Ziel:
klären, ob der Betrieb passt, den Nutzen mit seinen eigenen Zahlen ausrechnen
und einen nächsten Schritt mit Datum vereinbaren. Ein Verkauf im ersten
Gespräch ist kein Ziel.

Platzhalter in [eckigen Klammern] ersetzen. «Anfrageklar» ist der Arbeitsname
der Website; vor dem Start prüfen und überall gleich verwenden.

## Vorbereitung (5 Minuten)

- Website des Betriebs ansehen: Kontaktformular vorhanden? Notdienst? Welche
  Leistungen? Wer steht im Impressum?
- Eintrag in `business/pipeline.csv` öffnen: Quelle, bisherige Kontakte
- `business/finanzmodell.xlsx`, Blatt Kundennutzen, offen und auf
  Beispielwerte zurückgesetzt
- Website-Demo im Browser geladen, eigenes Postfach mit einer
  Beispiel-Weiterleitung bereit
- Ein Glas Wasser, ruhiger Raum, Telefon mit angezeigter Nummer

## Ablauf

### 1. Einstieg (1 Minute)

> Grüezi [Frau/Herr Name], hier ist [Vorname Name] von Anfrageklar. Wir
> haben für heute [Uhrzeit] abgemacht. Passt es Ihnen jetzt für 20 Minuten?
>
> Mein Vorschlag: Zuerst möchte ich verstehen, wie Anfragen bei Ihnen heute
> ankommen. Dann zeige ich Ihnen in fünf Minuten, wie das mit dem
> KI-Posteingang aussieht. Am Schluss entscheiden Sie, ob ein nächster Schritt
> für Sie Sinn macht. Einverstanden?

Kam der Kontakt über einen Partner, das gleich zu Beginn sagen: «[Name] von
[Treuhand/Agentur] hat mir Ihren Kontakt gegeben.»

### 2. Situation verstehen (6 Minuten)

Fragen stellen, zuhören, Zahlen notieren. Nicht jede Frage ist nötig.

1. Wie kommen Anfragen heute bei Ihnen an: Formular, E-Mail, Telefon,
   WhatsApp?
2. Wie viele schriftliche Anfragen sind es ungefähr pro Woche?
3. Wer liest sie, und wann kommt diese Person dazu?
4. Angenommen, um 14 Uhr meldet jemand über das Formular einen Wasserschaden.
   Wann sehen Sie das heute?
5. Wie lange dauert es von der Anfrage bis zur Antwort, und wie viele Minuten
   brauchen Sie selbst pro Anfrage?
6. Wie viel davon ist Werbung, Lieferanten, Spam?
7. Ist schon einmal eine Anfrage liegen geblieben? Was ist dann passiert?

Notieren: Anfragen pro Monat, Minuten pro Anfrage, Kanal, Notdienst ja/nein,
wer entscheidet.

### 3. Nutzen beziffern (3 Minuten)

Blatt Kundennutzen mit den Zahlen des Betriebs füllen und vorlesen:

> Wenn ich Ihre Zahlen nehme: [40] Anfragen im Monat, heute [10] Minuten pro
> Anfrage, mit fertigem Entwurf vielleicht [3]. Das sind [4.7] Stunden im
> Monat. Mit einem Ansatz von [90] Franken entspricht das [420] Franken. Der
> Betrieb kostet 119 Franken im Monat.

Den Ansatz und die Minuten vom Betrieb nennen lassen, nicht vorgeben. Sind die
Zahlen klein, das offen sagen (siehe Kundenprofil unten).

### 4. Demo (5 Minuten)

Bildschirm teilen. Zwei Varianten:

- **Website-Demo (ohne Vorbereitung):** die drei vorbereiteten Beispiele
  durchklicken: Heizungsausfall (Notfall, Dringlichkeit 5), Badsanierung
  (Angebotsanfrage) und eine gefälschte Domain-Mahnung (Spam: wird
  aussortiert, es kommt keine Mail).
- **Live mit dem Demo-Kunden:** Auf dem eigenen Server läuft der fiktive
  Betrieb «Musterfirma Haustechnik» (Einrichtung in `demo-video.md`,
  Abschnitt Demo-Umgebung). Der Betrieb diktiert eine typische Anfrage, sie
  geht mit
  `NACHRICHT="…" automation/scripts/test_anfrage.sh https://n8n.[domain]/webhook/demo-anfrage`
  hinein, und nach 10 bis 30 Sekunden liegt die E-Mail im eigenen Postfach.
  Wirkt stärker, braucht aber eine Probe vor dem ersten Gespräch.

Zeigen und erklären:

1. Kategorie und Dringlichkeit im Betreff, bei Notfällen mit `[DRINGEND]`.
2. Zusammenfassung, fehlende Angaben und nächster Schritt.
3. Antwortentwurf im Ton des Betriebs, bei Notfällen mit der Notfallnummer.
4. Werbung und Lieferantenangebote kommen markiert an; reiner Spam wird gar
   nicht zugestellt, nur im Monatsbericht gezählt. Dann:

> Sie bekommen pro Anfrage eine solche Mail. Sie lesen den Entwurf, ändern,
> was Sie ändern möchten, und antworten aus Ihrem eigenen Postfach. An Ihre
> Kundschaft geht nichts, ohne dass Sie es abschicken.

### 5. Preis und Ablauf (3 Minuten)

> Die Einrichtung kostet einmalig 890 Franken. Dazu gehören ein Fragebogen,
> die Einrichtung auf Ihre Leistungen und Ihren Ton und ein Test mit Ihren
> typischen Anfragen. Danach läuft alles 14 Tage zur Probe. Der Betrieb kostet
> 119 Franken im Monat, inklusive 300 Anfragen, monatlich kündbar. Ihre
> Website muss nicht geändert werden: Sie können Anfragen auch einfach als
> Kopie aus Ihrem Postfach weiterleiten.

Pilotangebot nur, solange es gilt (erste drei Kunden):

> Ich suche noch [zwei] Betriebe, die als Referenz mitmachen. Für sie kostet
> die Einrichtung 490 statt 890 Franken. Im Gegenzug messen Sie zwei Wochen
> mit, wie viel Zeit Sie sparen, und ich darf Ihren Betrieb als Referenz
> nennen.

### 6. Abschluss (2 Minuten)

Immer mit einem konkreten nächsten Schritt enden:

> Soll ich Ihnen die Offerte schicken? Dann bekommen Sie sie bis morgen
> Mittag, zusammen mit dem Fragebogen.

Oder, wenn der Betrieb überlegen will:

> Gerne. Was wird bei der Entscheidung die wichtigste Frage sein? Darf ich am
> [Datum] nachfragen?

## Kundenprofil

| Einschätzung | Merkmale | Vorgehen |
|---|---|---|
| Passt gut | ab 20 schriftlichen Anfragen im Monat, Inhaber oder Büro beantwortet selbst, Notdienst, Formular oder zentrales Postfach | Offerte |
| Prüfen | unter 20 Anfragen im Monat, die meisten Anfragen telefonisch, mehrere Entscheider | Nutzen offen rechnen, eventuell nur E-Mail-Kanal |
| Passt nicht | Praxis mit Patientendaten, Sitz ausserhalb der Schweiz, will automatische Antworten ohne Freigabe, will selbst Abläufe in n8n bauen | freundlich absagen (Vorlage in `nachrichten.md`) |

Unter etwa fünf Anfragen pro Woche lohnt sich der Dienst kaum. Das ehrlich
zu sagen kostet einen Abschluss und bringt oft eine Empfehlung.

## Einwände

| Einwand | Antwort |
|---|---|
| «Das ist mir zu teuer.» | Zurück zu den Zahlen: «Wie viele Anfragen und wie viele Minuten waren es?» Den Zeitwert mit dem Monatspreis vergleichen. Rabatt nur über die Jahresvorauszahlung (12 Monate zum Preis von 11). Den Monatspreis nicht senken: Er bestimmt das Ergebnis stark (siehe `business/strategie.md`, Einflussgrössen). |
| «Ich mache das schon mit ChatGPT.» | «Wie läuft das konkret ab? Kopieren Sie jede Anfrage hinein?» Dann die Unterschiede: läuft ohne Zutun im Posteingang, kennt Ihre Leistungen und den Notdienst, markiert Werbung, Monatsbericht, Vertrag zur Auftragsbearbeitung. Kundendaten landen nicht in einem privaten Chat-Konto. |
| «KI macht Fehler.» | «Stimmt, deshalb sendet sie nichts. Sie lesen jeden Entwurf, bevor er rausgeht. Unklare Fälle sind als ‹manuell prüfen› markiert. Vor dem Start teste ich mit Ihren eigenen typischen Anfragen, und Sie sehen jeden Testentwurf.» |
| «Wo sind meine Daten?» | Server in der Schweiz. Für Einordnung und Entwurf geht der Text der Anfrage an Anthropic in den USA, abgesichert mit Standardvertragsklauseln. Erfolgreiche Abläufe speichert der Server nicht. Dazu gibt es einen Vertrag zur Auftragsbearbeitung und einen Textbaustein für Ihre Datenschutzerklärung. |
| «Wir haben nur wenige Anfragen.» | «Wie viele sind es pro Woche?» Unter fünf: ehrlich abraten. Darüber: mit den eigenen Zahlen rechnen. |
| «Muss ich an meiner Website etwas ändern?» | «Nein. Sie leiten Anfragen als Kopie aus Ihrem Postfach weiter, das richten wir zusammen in zehn Minuten ein. Wenn Sie möchten, stellt Ihr Webdesigner später das Formular direkt um.» |
| «Ich habe keine Zeit für so etwas.» | «Ihr Aufwand ist ein Fragebogen von etwa 20 Minuten und die Weiterleitung. Den Rest erledige ich, und in den 14 Probetagen sehen Sie, ob es Zeit spart.» |
| «Was ist, wenn es Sie nicht mehr gibt?» | Monatlich kündbar. Beim E-Mail-Kanal bleibt das Original jeder Anfrage in Ihrem Postfach; es ist nur eine Kopie, die zu mir kommt. Fällt der Server aus, erhalte ich einen Alarm. |
| «Ich muss das noch besprechen.» | «Gerne. Was wird die wichtigste Frage sein?» Die Rechnung mit den Zahlen des Betriebs schriftlich schicken, Termin zum Nachfragen festlegen. |
| «Kann die KI nicht direkt antworten?» | «Technisch ginge das. Ich biete es bewusst nicht an: Eine falsche Zusage an Ihre Kundschaft wäre teurer als die gesparte Minute.» |
| «Wer steckt eigentlich dahinter?» | «Ich arbeite unter dem Namen Anfrageklar. Im Impressum stehen mein Name und meine Adresse. Referenzen von Betrieben, die den Dienst nutzen, gebe ich Ihnen gern.» |
| «Wir haben schon eine Software (CRM, Helpdesk).» | «Wo landen die Anfragen heute zuerst?» Läuft alles über die Software, passt der Dienst eventuell nicht. Landen sie im Postfach, ergänzt er die Software. |

## Nach dem Gespräch (5 Minuten)

1. `business/pipeline.csv` nachführen: Status, Anfragen pro Monat, Kanal,
   Einwände, nächster Schritt mit Datum.
2. Offerte innert 24 Stunden (`business/vertraege/offerte-vorlage.md`), mit
   den Zahlen aus dem Nutzenrechner.
3. Neue Einwände mit der Antwort, die funktioniert hat, in diese Datei
   übernehmen.
