# Website «Anfrageklar» (Arbeitstitel)

Statische Landingpage mit interaktiver Demo und Anfrageformular. Das Formular
sendet an deinen eigenen KI-Posteingang (Kunde `betreiber`, siehe
`deploy/ANLEITUNG.md`, Schritt 9). Du nutzt also selbst, was du verkaufst.

Kein Build-Schritt, kein Framework, keine Cookies, kein Tracking, keine externen
Server (Schrift selbst gehostet, daher keine Datenübermittlung an Google und
kein Cookie-Banner).

| Datei | Zweck |
|---|---|
| `index.html` | Seite: Einstieg, Demo, Ablauf, Kontrolle, Preise, Fragen, Formular |
| `demo.js` | Demo mit 3 vorbereiteten Beispielen und Formular-Versand |
| `config.js` | Platzhalter für lokal. Auf dem Server erzeugt `setup.sh` die echte Datei `deploy/config.js` |
| `styles.css` | Gestaltung (Durchschlagzettel und Freigabe-Stempel) |
| `impressum.html`, `datenschutz.html` | **Vorlagen**: gelb markierte Platzhalter ersetzen und prüfen lassen |
| `fonts/` | Archivo (SIL Open Font License, Lizenz liegt bei) |

## Vor dem Veröffentlichen

1. **Name prüfen:** «Anfrageklar» ist ein Arbeitstitel. Im Markenregister
   (Swissreg, und bei Kunden in Deutschland zusätzlich DPMA) und per Websuche
   auf Kollisionen prüfen, Domain sichern. Der Name steht in allen HTML-Dateien
   (`grep -rl Anfrageklar website`).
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

- Desktop (1400 px) und Handy (390 px) per Screenshot, keine Konsolenfehler.
- Formular im Browser → n8n-Webhook → Claude-Aufruf → Freigabe-Mail (lokal mit
  Mail- und API-Attrappe). Pflichtfelder, Einwilligung und Spam-Falle (Honeypot)
  greifen.
