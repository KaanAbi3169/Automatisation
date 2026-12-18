# Website «Anfrageklar» (Arbeitstitel)

Statische Landingpage mit interaktiver Demo und Anfrageformular. Das Formular
sendet an deinen eigenen KI-Posteingang (Kunde `betreiber`, siehe
`deploy/ANLEITUNG.md`, Schritt 9). Du nutzt also selbst, was du verkaufst.

Kein Build-Schritt, kein Framework, keine Cookies, kein Tracking, keine externen
Server (Schrift selbst gehostet, daher keine Datenübermittlung an Google und
kein Cookie-Banner).

| Datei | Zweck |
|---|---|
| `index.html` | Seite: Einstieg mit Demo in drei Schritten, Kontrolle mit Beispiel-Monatsbericht, Preise, Fragen, Formular |
| `demo.js` | Demo mit 3 vorbereiteten Beispielen (Notfall, Angebotsanfrage, Spam) im echten Format der Freigabe-Mail, dazu der Formular-Versand |
| `config.js` | Platzhalter für lokal. Auf dem Server erzeugt `setup.sh` die echte Datei `deploy/config.js` |
| `styles.css` | Gestaltung, siehe unten |
| `impressum.html`, `datenschutz.html` | **Vorlagen**: gelb markierte Platzhalter ersetzen und prüfen lassen |
| `fonts/` | Archivo (SIL Open Font License, Lizenz liegt bei), gekürzt, siehe «Schrift» unten |
| `og-bild.png` | Vorschaubild beim Teilen der Seite (1200 × 630), siehe «Vorschau beim Teilen» |
| `werkzeug/` | Vorlage und Skript für `og-bild.png`. Caddy liefert den Ordner nicht aus |

## Gestaltung

Die Seite sieht aus wie ein Durchschreibeblock auf dem Werkstatttisch:

- **Farben:** Gelb `#f5e07a` als Fläche, Tintenblau `#1d2650` für Text,
  Kugelschreiberblau `#2b4fb0` für Aktionen, Stempelrot `#c8102e` nur für
  Dringendes. Alle Werte stehen oben in `styles.css` unter `:root`.
- **Schrift:** nur Archivo. Überschriften und Preise in breiter Laufweite
  (`font-stretch`), Fliesstext normal.
- **Bild der Seite:** Die Demo ist das Titelbild. Eine Anfrage liegt als
  Zettel mit Lochrand auf dem Tisch, die KI drückt einen Stempel darauf
  (Notfall rot, Spam grau, alles andere blau), rechts erscheint die
  Freigabe-Mail.
- **Formen:** flache, harte Schatten statt weicher Schatten; Wellenkante
  zwischen gelben und weissen Bereichen.
- **Bewegung:** nur der Stempel bewegt sich, und nur ohne die
  Systemeinstellung «Bewegung reduzieren».

Die Demo-Texte folgen den Regeln des echten Prompts (Schweizer Schreibweise,
keine Preise oder Termine, die nicht im Wissen des Betriebs stehen). Wer sie
ändert, prüft Betreff und Etikett gegen `automation/n8n/src/antwort_auswerten.js`.

## Schrift

`fonts/archivo-variable.woff2` ist die lateinische Archivo mit variabler
Stärke (100–900) und Breite (62–125 %). Entfernt sind nur Zahlen-Varianten,
welche die Seite nicht benutzt (Bruchziffern, Tabellen- und
Proportionalziffern): 83 statt 90 KB, im Pixelvergleich aller Seiten
unverändert. So entsteht die Datei aus der ungekürzten Archivo:

```bash
python3 -m venv /tmp/schrift && /tmp/schrift/bin/pip install fonttools brotli
/tmp/schrift/bin/pyftsubset archivo-original.woff2 --unicodes='*' \
  --layout-features='ccmp,kern,liga,locl,mark,mkmk,rvrn' \
  --flavor=woff2 --output-file=website/fonts/archivo-variable.woff2
```

Braucht die Seite später Bruch- oder Tabellenziffern
(`font-variant-numeric`), von der ungekürzten Datei ausgehen und `frac`,
`numr`, `dnom` bzw. `tnum` in die Liste aufnehmen. Den Bereich von Stärke
und Breite nicht einschränken: Das spart nur wenige KB und verändert die
Darstellung leicht.

## Vorschau beim Teilen

Wer die Seite in WhatsApp, LinkedIn, Facebook, Slack oder iMessage teilt,
sieht Titel, Beschreibung und `og-bild.png`: links Marke und Titel der Seite,
rechts der Zettel mit dem roten Notfall-Stempel aus der Demo. Die Tags stehen
im `<head>` von `index.html`.

Diese Dienste verlangen absolute Adressen. Weil die Domain erst auf dem
Server feststeht, steht in `index.html` `https://{{.Host}}/…`. Caddy setzt
beim Ausliefern der Startseite die Domain ein (`templates` im
`deploy/Caddyfile`), alle anderen Dateien gehen unverändert hinaus. Lokal und
in der Vorschau bleibt der Platzhalter stehen; sichtbar ist er nicht.

Bild neu erzeugen, etwa nach einer Namensänderung (Text in
`werkzeug/og-bild.html` anpassen):

```bash
node website/werkzeug/og-bild.cjs   # braucht Playwright mit Chromium
```

Nach dem Live-Gang einmal mit dem Post Inspector von LinkedIn oder dem
Sharing Debugger von Facebook prüfen. Beide zeigen das Bild und laden es bei
Bedarf neu.

## Vor dem Veröffentlichen

1. **Name prüfen:** «Anfrageklar» ist ein Arbeitstitel. Im Markenregister
   (Swissreg, und bei Kunden in Deutschland zusätzlich DPMA) und per Websuche
   auf Kollisionen prüfen, Domain sichern. Der Name steht in allen HTML-Dateien
   (`grep -rl Anfrageklar website`) und im Vorschaubild (danach
   `node website/werkzeug/og-bild.cjs`).
2. **Impressum und Datenschutz** ausfüllen und rechtlich prüfen lassen.
3. **Preise** in `index.html` und `business/angebot.md` gleich halten. Ab
   MWST-Pflicht (CHF 100'000 Umsatz) Preise «exkl. MWST» kennzeichnen.
4. **Formular:** Die Adresse setzt `setup.sh` automatisch
   (`https://n8n.DOMAIN/webhook/betreiber-anfrage`). Erlaubte Absender-Domains
   (CORS) stehen in `automation/kunden/betreiber/konfig.json` unter `kunde.websites`.
5. Die Beispiel-Signatur «Musterfirma» in der Demo darf bleiben (sie zeigt einen
   Kundenbetrieb). Echte Referenzkunden nur mit schriftlicher Erlaubnis zeigen.

## Hosten

Auf dem eigenen Server liefert Caddy die Website mit aus (`deploy/`). Jeder
statische Webspace geht auch: Ordner hochladen und `config.js` mit der
Formular-Adresse füllen.

Lokal ansehen:

```bash
python3 -m http.server 8099 -d website
# http://localhost:8099
```

## Geprüft

- Desktop (1400 px), Tablet (700 px) und Handy (390 und 360 px) per
  Screenshot: kein seitliches Scrollen, keine Konsolenfehler.
- Demo per Klicktest: Stempel, Betreff, Etikett, Wechsel per Pfeiltasten,
  Spam ohne Mail.
- Formular im Browser → n8n-Webhook → Claude-Aufruf → Freigabe-Mail (lokal mit
  Mail- und API-Attrappe). Pflichtfelder, Einwilligung und Spam-Falle (Honeypot)
  greifen.
