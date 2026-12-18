---
name: inhalt
description: Schreibt Marketingtexte für Anfrageklar ohne Gesicht und ohne erfundene Zahlen, in Schweizer Rechtschreibung und nach Schweizer Werberecht (UWG). Dazu gehören monatliche Fachartikel, Beiträge für die LinkedIn-Unternehmensseite, Fachbeiträge und Inserate für Gewerbevereine und Verbandsmitteilungen, Fallstudien und Texte zum Demo-Video. Prüft jede Aussage gegen eine Liste belegter Produktfakten und führt den Themenplan in business/inhalte/ nach. Verwende diesen Skill immer, wenn ein Text über Anfrageklar oder den KI-Posteingang veröffentlicht oder an Dritte gegeben werden soll, auch ohne das Wort Marketing, etwa bei «schreib einen Artikel», «Beitrag für den Gewerbeverein», «LinkedIn-Post», «Inserat», «Text fürs Verbandsheft», «Fallstudie schreiben», «nächstes Thema», «Untertitel fürs Video» oder «Website-Text». Nicht für Briefe und Mails an einzelne Betriebe (Vorlagen in business/verkauf/nachrichten.md) und nicht für Verträge.
---

# Inhalt

Die Texte gewinnen Erstgespräche, ohne dass jemand ein Gesicht zeigt.
Glaubwürdig sind sie durch Genauigkeit: ein konkreter Fall aus dem Alltag
eines Handwerksbetriebs, ehrlich beschrieben, mit den Grenzen des Produkts.
Eine erfundene Zahl oder ein zu grosses Versprechen kostet mehr Vertrauen, als
jeder Text gewinnt. In der Schweiz kann das zudem unlauter sein (UWG Art. 3).

Grundlagen, die du bei Bedarf liest:

| Datei | Wofür |
|---|---|
| `references/fakten.md` | was ein Text über das Produkt sagen darf, mit Quelle; verbotene Formulierungen |
| `business/inhalte/themenplan.md` | Themen mit Fall und Produktfunktion, Stand pro Thema |
| `business/angebot.md` | Preise, Zielgruppe, Kurzprofil für Verzeichnisse |
| `business/strategie.md` | Zielgruppe, Kanäle, Quellen für Zahlen von aussen |
| `website/demo.js` | drei ausgearbeitete Beispielanfragen im echten Format der Freigabe-Mail |
| `business/verkauf/demo-video.md` | Drehbuch, Demo-Kunde |
| `business/verkauf/nachrichten.md` | Vorlage Fallstudie, Freigabe einer Fallstudie |

## Ablauf

1. **Auftrag klären.** Format, Kanal und Thema. Fehlt das Thema, nimm das
   nächste offene aus dem Themenplan. Zielgruppe ist ohne andere Angabe der
   Inhaber oder das Büro eines Gebäudetechnik- oder Elektrobetriebs mit 3 bis
   30 Mitarbeitenden in der Deutschschweiz.
2. **Fakten sammeln.**
   - Jede Aussage über das Produkt muss in `references/fakten.md` stehen.
   - Beschreibt der Text ein Verhalten im Detail, prüfe es im genannten Code.
     Ein Beispiel: Der Notfall-Hinweis steht nur bei Notfällen im Entwurf
     (`claude_anfrage.js`).
   - Preise immer frisch aus `business/angebot.md`.
   - Fehlt ein Fakt, schreib ihn als offene Frage auf und erfinde ihn nicht.
3. **Gliedern.** Ein Kernpunkt pro Text, an einer Stelle gesagt. Bewährt:
   - der Fall,
   - wie es heute läuft,
   - was hilft (auch ohne Anfrageklar),
   - wie es im KI-Posteingang aussieht, mit seinen Grenzen,
   - ein praktischer Schritt für den Leser.
4. **Schreiben** nach den Regeln unten.
5. **Prüfen** mit der Prüfliste unten. Ist der Skill `unslop` verfügbar, führe
   ihn zusätzlich im Prüfmodus über den Text.
6. **Ablegen.** Als `business/inhalte/JJJJ-MM-thema.md` mit Kopfblock
   speichern, dann im Themenplan den Stand auf `Entwurf (Datei)` setzen.
   Texte mit Kundennamen bleiben bis zur schriftlichen Freigabe in
   `business/privat/inhalte/`. Prüfe mit `git check-ignore`, dass der Ordner
   ausgeschlossen ist.

   ```markdown
   ---
   stand: Entwurf
   format: Fachartikel
   kanal: Website, LinkedIn
   thema: 1 (Themenplan)
   quellen:
     - references/fakten.md, Produkt
     - AXA/Sotomo 2026 (business/strategie.md, Quelle 4)
   offen:
     - Die Pikettnummer im Beispiel ist erfunden
   ---
   ```

7. **Übergeben.** Den Text im Chat zeigen, darunter die offenen Punkte.
   Veröffentlichen oder einplanen nur auf ausdrücklichen Wunsch und erst, wenn
   der Inhaber die Endfassung freigegeben hat.

## Formate

| Format | Länge | Aufbau |
|---|---|---|
| Fachartikel (Website, Verbandszeitschrift, LinkedIn-Artikel) | 600–900 Wörter | Titel benennt den Inhalt; Einstieg mit dem Fall in zwei bis drei Sätzen; Zwischentitel als Sachbegriffe; ein Abschnitt mit einem Tipp, der auch ohne Produkt hilft; Schluss mit dem nächsten Schritt für den Leser, dann Kurzprofil und Link zur Demo |
| Beitrag LinkedIn-Unternehmensseite | 120–220 Wörter | erster Satz ist der Fall; drei bis fünf Sätze Substanz; Link zum Artikel oder zur Demo; höchstens drei Hashtags; keine Köderfragen («Wer kennt das?») |
| Fachbeitrag Gewerbeverein oder Verband | 2'500–4'000 Zeichen | informativ; der Tipp zuerst; das Produkt höchstens im letzten Absatz und im Kurzprofil. Redaktionen drucken keine Werbung als Fachbeitrag |
| Inserat oder Verzeichniseintrag | 250–400 Zeichen | Kurzprofil aus `business/angebot.md` als Grundlage; Preis nur, wenn Platz für «pro Monat, inklusive 300 Anfragen» ist |
| Fallstudie | eine Seite | Vorlage in `business/verkauf/nachrichten.md`; nur gemessene und vom Kunden freigegebene Zahlen; wörtliches Zitat mit Freigabe |
| Texte zum Demo-Video | Untertitel höchstens 42 Zeichen pro Zeile, zwei Zeilen | Drehbuch in `business/verkauf/demo-video.md`; zeigt nur Demo-Daten |

Für die Website auf Wunsch eine HTML-Fassung unter
`website/artikel/<thema>.html` anlegen, aufgebaut wie
`website/datenschutz.html` (gleicher Kopf, gleiche Fusszeile, `styles.css`).

## Schreibregeln

**Sprache und Form**

- Schweizer Rechtschreibung: immer «ss», nie «ß». Beträge als «CHF 119»,
  Tausender mit Apostroph («CHF 1'309»), Prozent mit Leerschlag («35 %»).
- Leser per Sie. Wörter aus dem Alltag der Branche: Offerte, Pikettdienst,
  Liegenschaft, Besichtigung, Büro. «Anfrage» statt «Lead».
- Absender ist der Markenname Anfrageklar. Kein erfundener Autor, kein
  KI-Gesicht, keine Aussagen über Teamgrösse, Erfahrung oder Kundenzahl, die
  nicht stimmen. Wo eine Person spricht, dann «ich».
- Bilder: eigene Bildschirmaufnahmen der Demo und Grafiken, nie echte
  Anfragen und nie KI-generierte Menschen.

**Konkret statt allgemein**

- Ersetze jede vage Behauptung durch die prüfbare Tatsache. Fehlt sie, mach
  daraus eine offene Frage. Erfinde keine Zahl, kein Zitat, keine Quelle und
  keinen Kunden.
- Beispielanfragen sind erfunden und als Beispiel erkennbar. Die drei aus
  `website/demo.js` darfst du wiederverwenden.
- Rechenbeispiele heissen so und nennen ihre Annahme.
- Jede Beschreibung des Ablaufs enthält die Grenze: Der Betrieb prüft und
  sendet jede Antwort selbst.

**Gegen den Maschinenklang**

- Kein Einstieg mit Weitwinkel («In der heutigen digitalen Welt …») und kein
  Schluss mit Floskel («Die Zukunft bleibt spannend»). Beginne beim Fall und
  höre beim letzten neuen Punkt auf.
- Zwischentitel benennen den Inhalt («Was der Entwurf enthält»), keine
  Teaser («Was das für Sie bedeutet»).
- Handelnde Person und Verb früh im Satz; Verben statt Substantivketten
  («prüft» statt «nimmt eine Prüfung vor»).
- Keine Dreierketten aus Adjektiven («schnell, einfach und effizient»).
- Keine Gegenüberstellung «nicht X, sondern Y», wenn niemand X behauptet hat.
- Keine Doppelpunkt-Pointen («Das Beste daran: …»).
- Keine Merksätze am Absatzende.
- Satzlängen mischen, ohne in Stakkato zu fallen.
- Gedankenstriche sparsam. Kein Ausrufezeichen ausser in einem Zitat.
- Meiden: «revolutionär», «nahtlos», «massgeschneidert», «Game-Changer»,
  «ganzheitlich», «innovativ», «spannend», «auf das nächste Level».

## Prüfliste vor der Übergabe

1. Jede Aussage über das Produkt steht in `references/fakten.md` oder ist im
   Code belegt.
2. Jede Zahl hat eine Quelle oder heisst Rechenbeispiel. Keine erfundene
   Kundenstimme.
3. Datenschutz nur in den Formulierungen aus `references/fakten.md`. Nichts
   deutet an, die KI laufe in der Schweiz.
4. Keine Wörter aus der Tabelle «Formulierungen, die nicht gehen». Kein
   Vergleich mit genannten Mitbewerbern.
5. Die Grenze «Sie prüfen und senden selbst» kommt vor, wenn der Ablauf
   beschrieben wird.
6. Bezahlte Platzierung ist als «Anzeige» oder «Publireportage» bezeichnet.
7. `grep -n "ß"` über die Datei findet nichts.
8. Länge im Rahmen des Formats; Titel und Zwischentitel benennen den Inhalt.
9. Kundennamen nur mit schriftlicher Freigabe; Bildschirmaufnahmen nur mit
   Demo-Daten.

## Verbreitung

Die Texte verteilt der Inhaber selbst. Dabei gilt:

- Massen-E-Mails und Newsletter nur an Personen, die eingewilligt haben (UWG
  Art. 3 Abs. 1 lit. o, auch zwischen Firmen).
- Keine gekauften Follower, Likes oder Bewertungen.
- Verbandsbeiträge nur nach Absprache mit der Redaktion.
- Ein Artikel darf auf mehreren Kanälen erscheinen. Die Kurzfassung verweist
  dann auf die lange.
