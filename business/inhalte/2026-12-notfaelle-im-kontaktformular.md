---
stand: Entwurf
format: Fachartikel
kanal: Website, LinkedIn-Artikel; Verbandszeitschrift nur gekürzt und nach Absprache
thema: 1 (Themenplan)
quellen:
  - .claude/skills/inhalt/references/fakten.md, Produkt und Grenzen
  - automation/n8n/src/claude_anfrage.js (Dringlichkeit 1–5, Notfall-Hinweis nur bei Notfällen)
  - automation/n8n/src/antwort_auswerten.js («[DRINGEND]» ab Stufe 4, Vermerk ausserhalb der Geschäftszeit, Aufbau der Mail)
  - business/angebot.md (Preise, Kurzprofil)
offen:
  - Fall, Namen, Firma und Pikettnummer im Beispiel sind erfunden und im Text so bezeichnet
  - «[domain]» durch die echte Domain ersetzen, sobald sie feststeht
  - Für eine Verbandszeitschrift auf 2'500–4'000 Zeichen kürzen; Produkt nur im letzten Absatz und im Kurzprofil
  - Die Mailregel im letzten Abschnitt einmal selbst in Outlook und Gmail nachvollziehen, bevor der Artikel erscheint
---

# Notfälle im Kontaktformular erkennen

*Was ein Heizungs- und Sanitärbetrieb tun kann, damit eine dringende Anfrage
vom Freitagabend nicht bis Montag liegen bleibt.*

Am Freitag um 19.40 Uhr schreibt eine Mieterin in Winterthur ins
Kontaktformular eines Heizungsbetriebs, die Heizung laufe seit dem Nachmittag
nicht mehr und die Wohnung werde kalt; sie habe zwei kleine Kinder. Das Büro ist seit
zwei Stunden geschlossen, und ihre Nachricht landet im allgemeinen
Posteingang, zwischen einer Lieferantenofferte und der Bestätigung für eine
Besichtigung am Montag. (Das Beispiel ist erfunden.)

## Wo dringende Anfragen untergehen

Einen Anruf auf die Pikettnummer bemerkt man sofort. Eine Nachricht über das
Formular sieht dagegen aus wie jede andere, denn bei vielen Websites kommt
jede Formularmail mit demselben Absender und demselben Betreff an, etwa «Neue
Nachricht über das Kontaktformular». Ob eine Offertanfrage für ein neues Bad
dahintersteckt oder austretendes Wasser im Keller, zeigt erst der Text.

Diesen Text liest am Freitagabend vielleicht niemand. Wer Pikett hat, wartet
auf Anrufe und öffnet den Büroposteingang womöglich erst am Montag. Dann steht
die Nachricht irgendwo in einer langen Liste, und die Mieterin hat längst einen
anderen Betrieb angerufen oder zwei Nächte in einer kalten Wohnung verbracht.

## Was ohne Software hilft

Wer einen Wasserschaden hat, sollte die Pikettnummer finden, bevor er eine
Nachricht schreibt. Setzen Sie sie deshalb direkt neben das Kontaktformular und
auf die Seite, die nach dem Absenden erscheint, zum Beispiel so: «Bei Notfällen
ausserhalb der Geschäftszeit erreichen Sie unseren Pikettdienst unter …».

Legen Sie im Betrieb fest, was als Notfall gilt. In einem Heizungs- und
Sanitärbetrieb gehören zum Beispiel eine ausgefallene Heizung im Winter und
austretendes Wasser dazu, ein tropfender Wasserhahn eher nicht. Eine solche
Liste hilft dem Büro beim Sortieren und dem Pikettdienst beim Entscheid, ob er
noch am Abend ausrückt.

Klären Sie ausserdem, wer am Wochenende den Posteingang anschaut und wann.
Eine feste Regel, etwa Samstag und Sonntag um 10 und um 18 Uhr, gibt dem
Pikettdienst einen klaren Auftrag.

## Wie der KI-Posteingang einen Notfall markiert

Anfrageklar richtet für Handwerksbetriebe einen KI-Posteingang ein. Sobald
jemand das Formular abschickt, liest die KI die Nachricht, ordnet sie in eine
von neun Kategorien ein, darunter «Notfall», und bewertet die Dringlichkeit von
1 (kann warten) bis 5 (sofort reagieren). Ab Stufe 4 steht «[DRINGEND]» vor dem
Betreff der Mail, die der Inhaber bekommt. Kommt die Anfrage ausserhalb der
hinterlegten Geschäftszeit, ist das beim Eingang vermerkt.

Für das Beispiel von oben könnte die Mail so aussehen (Namen, Firma und Nummer
erfunden):

> **Betreff:** [DRINGEND] Notfall: Sandra Beispiel – Heizung seit dem
> Nachmittag aus, zwei kleine Kinder
>
> **Antwort-Entwurf**
>
> Guten Abend Frau Beispiel
>
> Danke für Ihre Nachricht. Bei einem Heizungsausfall mit kleinen Kindern
> erreichen Sie unseren Pikettdienst unter 052 000 00 00. Bitte rufen Sie dort
> an, damit wir den Einsatz direkt besprechen können.
>
> Damit unser Monteur vorbereitet ist, senden Sie uns bitte Ihre genaue Adresse
> und, falls zur Hand, Hersteller und Modell der Heizung.
>
> Freundliche Grüsse
> Beispiel Haustechnik AG
>
> **Einordnung**
> Art: Notfall, Dringlichkeit: 5/5
> Fehlende Angaben: genaue Adresse; Heizungsmodell

Die Pikettnummer stammt aus dem Notfall-Hinweis, den der Betrieb bei der
Einrichtung hinterlegt. Die KI nimmt ihn nur bei Notfällen in den Entwurf auf,
bei einer Offertanfrage für ein Bad also nicht. Preise, Termine oder Zusagen,
die der Betrieb nicht hinterlegt hat, nennt der Entwurf nicht; er fragt
stattdessen nach den fehlenden Angaben, hier nach Adresse und Heizungsmodell.

## Was der KI-Posteingang nicht tut

Der Entwurf geht nicht von selbst hinaus. Der Inhaber prüft ihn, passt ihn an
und sendet ihn aus seinem eigenen Mailprogramm; ein Klick öffnet die Antwort.
Der KI-Posteingang nimmt keine Anrufe entgegen, ruft niemanden an und
verschickt keine SMS. Er sorgt dafür, dass die Mail auffällt und die Antwort
bereitliegt. Ob jemand sie am Freitagabend liest, hängt vom Betrieb ab.

Die KI kann sich irren. Deshalb laufen vor dem Live-Gang Testanfragen durch
genau den Code, den der Server später ausführt, darunter die Anfragen, die der
Betrieb im Fragebogen als dringend nennt. Klappt bei einer Anfrage technisch
etwas nicht, kommt sie trotzdem an, mit dem Vermerk «manuell prüfen».

## Dringende Mails aufs Telefon holen

Damit «[DRINGEND]» am Freitagabend gesehen wird, braucht es eine Regel im
Mailprogramm. Sie markiert Mails mit diesem Wort im Betreff und löst eine
eigene Mitteilung auf dem Telefon aus. Wie das geht, hängt vom Mailprogramm und
vom Telefon ab; Outlook und Gmail etwa kennen Regeln oder Filter nach Betreff.
Schicken Sie sich danach eine Testmail mit «[DRINGEND]» im Betreff und prüfen
Sie, ob die Mitteilung ankommt, bevor sich der Pikettdienst darauf verlässt.

Öffnen Sie heute Abend Ihre eigene Website auf dem Telefon und schauen Sie, was
jemand mit einem Wasserschaden dort findet. Fehlt die Pikettnummer neben dem
Formular, ist das die erste Änderung für die nächste Woche.

---

*Anfrageklar ordnet Anfragen aus Kontaktformular und E-Mail ein, markiert
Notfälle und legt einen Antwortentwurf in Ihrem Ton bereit. Sie prüfen und
senden selbst. Läuft auf einem Server in der Schweiz. Einrichtung CHF 890,
Betrieb CHF 119 pro Monat inklusive 300 Anfragen. Die Demo zeigt drei
Beispielanfragen, darunter einen Heizungsausfall, ohne Anmeldung:
[domain]/#demo*
