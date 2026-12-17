# Website „Anfrageklar“ (Arbeitstitel)

Statische Landingpage mit interaktiver Demo und Kontaktformular, das an den
n8n-Workflow `01 KI-Lead-Responder` sendet. Kein Build-Schritt, kein Framework,
keine Cookies, kein Tracking, keine externen Server (Schrift selbst gehostet,
daher keine Datenübermittlung an Google; Cookie-Banner entfällt).

| Datei | Zweck |
|---|---|
| `index.html` | Seite: Einstieg, Demo, Ablauf, Kontrolle, Preise, Fragen, Formular |
| `demo.js` | Demo mit 3 vorbereiteten Beispielen + Formular-Versand |
| `config.js` | `WEBHOOK_URL` des n8n-Workflows eintragen |
| `styles.css` | Gestaltung (Durchschlagzettel + Freigabe-Stempel) |
| `impressum.html`, `datenschutz.html` | **Vorlagen** – gelbe Platzhalter ersetzen und prüfen lassen |
| `fonts/` | Archivo (SIL Open Font License, Lizenz liegt bei) |

## Vor dem Veröffentlichen

1. **Name prüfen**: „Anfrageklar“ ist ein Arbeitstitel. Im Markenregister
   (Swissreg, www.swissreg.ch, und bei Kunden in DE zusätzlich DPMA) und per Websuche auf Marken-Kollisionen prüfen, Domain
   sichern. Name kommt in allen HTML-Dateien vor (`grep -rl Anfrageklar`).
2. **Impressum/Datenschutz** ausfüllen, rechtlich prüfen lassen.
3. **Preise** in `index.html` anpassen. Ab MWST-Pflicht (CHF 100'000 Umsatz)
   Preise «exkl. MWST» kennzeichnen.
4. **`config.js`**: `WEBHOOK_URL` = öffentliche HTTPS-URL deines n8n-Webhooks.
   n8n muss dafür öffentlich erreichbar sein (Reverse-Proxy mit HTTPS).
5. **CORS**: Im Webhook-Node „Anfrage eingehend“ unter Options
   „Allowed Origins“ `*` durch deine Domain ersetzen.
6. Beispiel-Signatur „Musterfirma GmbH“ in der Demo darf bleiben (sie zeigt
   einen Kundenbetrieb), oder durch einen echten Referenzkunden ersetzen –
   nur mit dessen Erlaubnis.

## Hosten

Jeder statische Webspace reicht (Ordner hochladen). Am einfachsten für den
Datenschutz: Hoster mit Servern in der Schweiz, Auftragsbearbeitungsvertrag abschliessen.

Lokal ansehen:

```bash
python3 -m http.server 8099 -d website
# http://localhost:8099
```

## Geprüft

- Desktop (1400 px) und Handy (390 px) per Screenshot, keine Konsolenfehler.
- End-to-End: Formular im Browser → n8n 2.50 Webhook → Claude-Request
  (lokaler API-Mock) → Freigabe-Mail (lokaler SMTP-Mock). Pflichtfeld- und
  Einwilligungsprüfung im Formular greifen.
