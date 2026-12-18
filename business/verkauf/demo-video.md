# Demo-Video: Drehbuch und Produktion

Zwei Fassungen, beide ohne Gesicht: Bildschirmaufnahme, Text auf dem Bild und
eine Stimme aus dem Off.

| Fassung | Länge | Einsatz | Format |
|---|---|---|---|
| Lang | 90 Sekunden | Website, Brief (QR-Code), Mail nach dem Erstgespräch, Partner | 1920 × 1080, quer |
| Kurz | 30 Sekunden | LinkedIn, Verbandsnewsletter, Messe-Bildschirm | 1080 × 1920 hochkant und 1080 × 1080 |

Gezeigt werden nur Beispieldaten des fiktiven Betriebs «Musterfirma
Haustechnik GmbH», nie echte Anfragen oder Kundendaten.

## Demo-Umgebung

Ein eigener Demo-Kunde auf dem Server liefert echte E-Mails für Video und
Live-Demo:

```bash
cp -r automation/kunden/beispiel automation/kunden/demo
# In automation/kunden/demo/konfig.json ändern:
#   kunde.slug            "demo"
#   kunde.inhaber_email   eigenes Demo-Postfach, z. B. demo@[domain]
#   kunde.websites        eigene Website (für die Live-Demo im Browser)
#   kanaele.email         false
#   bericht.monatsbericht false, bericht.stille_alarm_tage 0
#   abrechnung.an_betreiber false
#   betreiber, server     wie beim Kunden «betreiber»
python3 automation/n8n/build_workflows.py --kunde demo
scp -r automation/kunden/demo root@SERVER-IP:/opt/anfrageklar/automation/kunden/
# auf dem Server:
sudo python3 deploy/kunde.py ausrollen demo
```

Für den Demo-Kunden einen eigenen Claude-Workspace mit Ausgabenlimit von
USD 5 anlegen. Eine Demo-Anfrage kostet rund 3 Rappen.

Anfragen schicken:

```bash
NACHRICHT="Wasser tropft aus der Decke im Bad, bitte dringend!" NAME="Erika Muster" \
  automation/scripts/test_anfrage.sh https://n8n.[domain]/webhook/demo-anfrage
```

## Lange Fassung (90 Sekunden)

| Zeit | Bild | Sprecher | Text auf dem Bild |
|---|---|---|---|
| 0–6 s | Postfach mit sieben ungelesenen Mails, Uhrzeit 14:12 | Mittwoch, 14 Uhr 12. Sie stehen auf der Baustelle, und im Postfach liegen sieben neue Anfragen. | «7 ungelesen» |
| 6–16 s | Kontaktformular der Musterfirma; jemand tippt «Wasser tropft aus der Decke im Bad, bitte dringend!» und sendet | Eine davon ist ein Wasserschaden. Ohne Hilfe sehen Sie ihn heute Abend. | – |
| 16–30 s | Neue Mail beim Betrieb, Betreff `[DRINGEND] Notfall: Erika Muster – Wasser tropft aus der Decke`; Hervorhebung der Dringlichkeit 5/5 | Der KI-Posteingang hat die Anfrage gelesen, als Notfall erkannt und mit höchster Dringlichkeit markiert. | «Notfall · Dringlichkeit 5/5» |
| 30–48 s | Mail nach unten scrollen: Zusammenfassung, fehlende Angaben (Adresse), Antwortentwurf mit Pikettnummer | Darunter: eine Zusammenfassung, was noch fehlt, und ein Antwortentwurf in Ihrem Ton, mit Ihrer Pikettnummer. | «Entwurf zur Freigabe» |
| 48–60 s | Auf «Antworten» klicken, einen Satz anpassen, senden | Sie lesen, passen an und senden aus Ihrem eigenen Postfach. Ohne Sie geht keine Antwort hinaus. | «Sie geben frei» |
| 60–72 s | Zweite Mail mit Betreff `Werbung/Lieferant: …`; danach der Monatsbericht | Werbung ist markiert, Spam wird aussortiert. Am Monatsersten zeigt ein Bericht, wie viele Anfragen kamen und wie viel Zeit Sie gespart haben. | «Monatsbericht am 1.» |
| 72–84 s | Ruhige Folie mit den Preisen | Einrichtung 890 Franken, Betrieb 119 Franken im Monat, Server in der Schweiz, monatlich kündbar. An Ihrer Website müssen Sie nichts ändern. | «CHF 890 einmalig · CHF 119 pro Monat» |
| 84–90 s | Logo, Webadresse, QR-Code | Probieren Sie die Demo auf [domain] aus, oder vereinbaren Sie ein Gespräch von 20 Minuten. | «[domain]» |

Rund 130 gesprochene Wörter. Bei ruhigem Tempo bleibt Zeit für kurze Pausen, in denen nur das Bild wirkt.

## Kurze Fassung (30 Sekunden)

| Zeit | Bild | Text auf dem Bild (ohne Ton verständlich) |
|---|---|---|
| 0–4 s | Formular, «Wasser tropft aus der Decke» wird gesendet | «14:12 – Wasserschaden per Kontaktformular» |
| 4–12 s | Mail mit `[DRINGEND] Notfall` und Entwurf | «Sofort erkannt. Entwurf liegt bereit.» |
| 12–22 s | Entwurf anpassen, senden | «Sie prüfen und senden selbst.» |
| 22–30 s | Preis, Webadresse | «CHF 119 pro Monat · Server in der Schweiz · [domain]» |

Die kurze Fassung muss ohne Ton funktionieren; Musik ist optional.

## Produktion

- **Aufnahme:** OBS Studio (kostenlos) oder die Bildschirmaufnahme des
  Betriebssystems. Browser im Vollbild, Lesezeichenleiste ausblenden,
  Benachrichtigungen aus, Zoom auf 125 %, damit Text auf dem Handy lesbar ist.
- **Stimme:** Die eigene Stimme wirkt am glaubwürdigsten, auch ohne Gesicht.
  Aufnahme mit dem Handy in einem Raum mit Vorhängen und Teppich, Text vorher
  dreimal laut lesen. Wer eine synthetische Stimme verwendet, schreibt das in
  die Videobeschreibung.
- **Schnitt:** Untertitel immer einblenden (viele schauen ohne Ton), Pausen
  kürzen, Mauszeiger vergrössern. Musik nur lizenzfrei und leise.
- **Export:** MP4 (H.264), lange Fassung unter 50 MB für die Website.
- **Prüfen vor Veröffentlichung:** keine echten Namen, Adressen oder
  Telefonnummern im Bild; Preise wie in `business/angebot.md`; Rechtschreibung
  mit «ss».
- **Ablage:** Video auf der Website selbst einbetten oder als nicht
  gelistetes Video verlinken; der QR-Code im Brief zeigt auf die
  Website-Seite, nicht direkt auf eine Plattform.
