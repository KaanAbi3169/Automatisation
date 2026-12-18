# Nachrichtenvorlagen

Platzhalter in [eckigen Klammern] ersetzen. Jede Nachricht einzeln schreiben
und mit einer echten Beobachtung zum Betrieb beginnen; ohne diese Beobachtung
nicht versenden.

## Regeln vor dem Versand

| Kanal | Erlaubt, wenn … | Grundlage |
|---|---|---|
| Brief per Post, adressiert | der Betrieb keinen Sterneintrag im Telefonverzeichnis hat | UWG Art. 3 Abs. 1 lit. u |
| Telefon | kein Sterneintrag, eigene Nummer wird angezeigt | UWG Art. 3 Abs. 1 lit. u und v |
| E-Mail | die Person angefragt, eingewilligt oder ein Gespräch vereinbart hat, oder bereits Kunde ist | UWG Art. 3 Abs. 1 lit. o |
| Massen-E-Mail, gekaufte E-Mail-Listen | nie | UWG Art. 3 Abs. 1 lit. o |

Jeden Kontakt mit Quelle und Datum in `business/pipeline.csv` eintragen. Wer
keinen weiteren Kontakt möchte, wird markiert und nie wieder angesprochen.

## 1. Brief an einen Betrieb

```text
[Vorname Name] · Anfrageklar · [Strasse Nr.] · [PLZ Ort]
[Telefon] · [E-Mail] · [domain]

[Firma]
[Frau/Herr Vorname Name]
[Strasse Nr.]
[PLZ Ort]

[Ort], [Datum]

Anfragen aus Ihrem Kontaktformular, sortiert und mit Antwortentwurf

Sehr geehrte Frau [Name] / Sehr geehrter Herr [Name]

[Beobachtung, z. B.: Auf Ihrer Website bieten Sie einen Notdienst bei
Wasserschäden an.] Kommt so eine Meldung über das Kontaktformular, während
Sie auf einer Baustelle sind, sehen Sie sie oft erst am Abend.

Ich richte für Betriebe wie Ihren einen KI-Posteingang ein. Er liest jede
Anfrage aus Formular oder E-Mail, erkennt Notfälle, markiert Werbung und legt
Ihnen einen Antwortentwurf in Ihrem Ton bereit. Sie lesen, passen an und
senden selbst. Der Server steht in der Schweiz, und an Ihrer Website müssen
Sie nichts ändern.

Wie das aussieht, zeigt ein Video von 90 Sekunden: [QR-Code] [domain]

[Nur solange es gilt:] Ich suche drei Betriebe in [Region], die den Dienst als
Referenz einsetzen. Für sie kostet die Einrichtung CHF 490 statt CHF 890. Der
Betrieb kostet CHF 119 im Monat und ist monatlich kündbar.

In der Woche vom [Datum] rufe ich Sie kurz an und frage, ob ein Gespräch von
20 Minuten für Sie interessant ist. Möchten Sie keinen Anruf, genügt eine
kurze Nachricht an [E-Mail].

Freundliche Grüsse

[Vorname Name]
Anfrageklar
```

## 2. Nachfassen per Telefon

Nur ohne Sterneintrag, mit angezeigter Nummer, fünf bis sieben Tage nach dem
Brief.

> Grüezi [Frau/Herr Name], [Vorname Name] von Anfrageklar. Ich habe Ihnen
> letzte Woche einen Brief geschickt, zu den Anfragen aus Ihrem
> Kontaktformular. Haben Sie eine Minute?
>
> Kurz gesagt: Ich richte einen Posteingang ein, der Anfragen sortiert und die
> Antwort vorbereitet. Sie geben jede Antwort selbst frei. Wie viele
> schriftliche Anfragen bekommen Sie ungefähr pro Woche?
>
> Darf ich Ihnen das in 20 Minuten zeigen, am Telefon mit geteiltem
> Bildschirm? Passt Ihnen [Tag, Zeit] oder [Tag, Zeit]?

Bei einem Nein:

> Danke für die offene Antwort. Darf ich fragen, woran es liegt? … Gut, dann
> melde ich mich nicht mehr. Einen schönen Tag noch.

Danach in der Pipeline «kein Interesse» mit Grund eintragen.

## 3. Antwort auf eine Anfrage über die Website

```text
Betreff: Ihre Anfrage zum KI-Posteingang

Guten Tag Frau [Name] / Guten Tag Herr [Name]

Danke für Ihre Nachricht. [Eingehen auf die konkrete Frage.]

Am einfachsten zeige ich Ihnen den KI-Posteingang in einem Gespräch von
20 Minuten, am Telefon mit geteiltem Bildschirm, ohne Kamera und ohne
Installation. Passt Ihnen einer dieser Termine?

- [Wochentag, Datum, Zeit]
- [Wochentag, Datum, Zeit]
- [Wochentag, Datum, Zeit]

Freundliche Grüsse
[Vorname Name]
Anfrageklar · [Telefon] · [domain]
```

## 4. Bestätigung des Erstgesprächs

```text
Betreff: Bestätigung: Gespräch am [Datum] um [Zeit]

Guten Tag Frau [Name] / Guten Tag Herr [Name]

Wie besprochen rufe ich Sie am [Wochentag, Datum] um [Zeit] unter
[Telefonnummer] an. Fünf Minuten vorher schicke ich Ihnen einen Link, über den
Sie meinen Bildschirm sehen.

Damit ich mich vorbereiten kann: Wie viele schriftliche Anfragen erhalten Sie
ungefähr pro Woche, und über welche Wege kommen sie herein?

Freundliche Grüsse
[Vorname Name]
```

## 5. Begleitmail zur Offerte

```text
Betreff: Offerte KI-Posteingang für [Firma]

Guten Tag Frau [Name] / Guten Tag Herr [Name]

Danke für das Gespräch von [gestern]. Im Anhang finden Sie die Offerte, die
Allgemeinen Geschäftsbedingungen und den Fragebogen.

Die Rechnung mit Ihren Zahlen: [40] Anfragen im Monat, [7] Minuten gespart pro
Anfrage, Ihr Ansatz CHF [90]. Das ergibt rund CHF [420] Zeitwert im Monat; der
Betrieb kostet CHF 119.

Wenn Sie zusagen: Offerte unterschrieben zurückschicken (ein Scan genügt).
Danach erhalten Sie den Vertrag zur Auftragsbearbeitung, und wir vereinbaren
die Einrichtung. Startklar wären Sie etwa [fünf] Werktage später.

Die Offerte gilt bis [Datum].

Freundliche Grüsse
[Vorname Name]
```

## 6. Nachfassen nach der Offerte

Nach drei Tagen:

```text
Betreff: Offerte KI-Posteingang: offene Fragen?

Guten Tag [Name]

Ist die Offerte gut angekommen? Wenn Fragen offen sind, rufe ich Sie gern
an. Passt Ihnen [Tag, Zeit]?

Freundliche Grüsse
[Vorname Name]
```

Nach zehn Tagen, letzte Nachfrage:

```text
Betreff: Offerte KI-Posteingang

Guten Tag [Name]

Ich frage ein letztes Mal nach: Ist der KI-Posteingang für Sie zurzeit ein
Thema? Eine kurze Antwort genügt, auch ein Nein. Dann schliesse ich das
Dossier und melde mich nicht mehr.

Freundliche Grüsse
[Vorname Name]
```

## 7. Ehrliche Absage bei zu wenigen Anfragen

```text
Betreff: Ihre Anfrage zum KI-Posteingang

Guten Tag [Name]

Nach Ihren Angaben kommen pro Woche rund [drei] schriftliche Anfragen. Bei
dieser Menge spart Ihnen der KI-Posteingang zu wenig Zeit für CHF 119 im
Monat, deshalb rate ich Ihnen davon ab.

Steigt die Zahl, etwa mit einer neuen Website, melden Sie sich gern wieder.
Und wenn Sie einen Betrieb kennen, der täglich viele Anfragen bekommt, freue
ich mich über eine Empfehlung.

Freundliche Grüsse
[Vorname Name]
```

## 8. Anschreiben an mögliche Partner

Per Brief oder nach telefonischer Zustimmung per E-Mail. Bedingungen in
`partnerprogramm.md`.

```text
Betreff: Zusammenarbeit: KI-Posteingang für Ihre Kundschaft im Handwerk

Guten Tag Frau [Name] / Guten Tag Herr [Name]

Sie betreuen [als Treuhandbüro / als Webagentur / als IT-Supporter]
Handwerksbetriebe in [Region]. Viele davon beantworten Anfragen aus Formular
und E-Mail abends nebenbei.

Für solche Betriebe richte ich einen KI-Posteingang ein. Er sortiert
Anfragen, erkennt Notfälle und bereitet Antworten vor, die der Betrieb selbst
freigibt. Er läuft auf einem Server in der Schweiz. Die Einrichtung kostet
CHF 890, der Betrieb CHF 119 im Monat.

Für jeden Kunden, den Sie vermitteln, zahle ich CHF 150, sobald der Kunde die
Einrichtung abgenommen hat. Die Provision legen Sie Ihrer Kundschaft offen;
möchten Sie keine, erhält der Betrieb die CHF 150 als Rabatt. [Für
Webagenturen: Das Formular Ihrer Kunden bleibt in Ihrer Hand; Anpassungen
verrechnen Sie direkt.] Die Bedingungen liegen bei.

Darf ich Ihnen den Dienst in 20 Minuten zeigen?

Freundliche Grüsse
[Vorname Name]
Anfrageklar · [Telefon] · [domain]
```

## 9. Bitte um eine Empfehlung

Nach dem dritten Monatsbericht, nur bei zufriedenen Kunden.

```text
Betreff: Ihr Monatsbericht [Monat] und eine Frage

Guten Tag [Name]

Im [Monat] hat der KI-Posteingang [N] Anfragen für Sie eingeordnet, davon
[n] Notfälle. Nach Ihrer Schätzung sind das rund [h] Stunden.

Kennen Sie einen Betrieb, dem das ebenfalls helfen würde? Führt Ihre
Empfehlung zu einem Auftrag, schenke ich Ihnen einen Monat Betrieb. Fragen
Sie den Betrieb bitte zuerst, ob ich mich melden darf; dann genügen mir Name
und Telefonnummer.

Freundliche Grüsse
[Vorname Name]
```

## 10. Freigabe einer Fallstudie

```text
Betreff: Fallstudie zur Freigabe

Guten Tag [Name]

Wie beim Pilotstart vereinbart, habe ich eine kurze Fallstudie geschrieben
(Beilage). Sie enthält Ihren Firmennamen, die gemessenen Zahlen und das Zitat
aus unserem Gespräch. Ich veröffentliche nur, was Sie freigeben. Eine Antwort
mit «freigegeben» oder Ihren Änderungen genügt.

Freundliche Grüsse
[Vorname Name]
```

## Vorlage Fallstudie

Eine Seite, nur gemessene oder vom Kunden bestätigte Zahlen.

```text
[Firma], [Ort]: [Ergebnis in einem Satz, z. B. Notfälle aus dem Formular in
Minuten statt am Abend gesehen]

Betrieb: [Branche], [Anzahl] Mitarbeitende, [Region]
Ausgangslage: [Wie kamen Anfragen an, wer hat sie wann bearbeitet?]
Einrichtung: [Kanal: Formular / Weiterleitung], live seit [Datum]
Zahlen nach [3] Monaten:
  - [N] Anfragen pro Monat, davon [n] Notfälle und [w] Werbung
  - Minuten pro Anfrage: vorher [x], jetzt [y] (zwei Wochen gemessen)
  - [weitere gemessene Zahl, falls vorhanden]
Zitat: «[wörtlich, vom Kunden freigegeben]», [Vorname Name], [Funktion]
```
