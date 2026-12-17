# Automation – Baustein 1: KI-Lead-Responder

Erster Baustein des Hauptstandbeins aus dem Bericht
(`reports/Faceless KI Business Automatisierung.md`): ein **gesichtsloser
KI-Automatisierungsdienst für kleine Firmen im DACH-Raum**.

Dieser Workflow ist gleichzeitig
1. **Demo** für Kundengespräche (ohne Gesicht: Bildschirmaufnahme + Text),
2. **Lieferobjekt** für den ersten Kunden (pro Kunde nur Konfiguration ändern),
3. **später verkaufbare Vorlage** (digitales Produkt, Standbein 3).

## Was er macht

```
Kontaktformular ─► Webhook ─► Eingabe prüfen (Einwilligung, Pflichtfelder)
                                  │ ungültig ─► HTTP 400 an Formular
                                  ▼ gültig
                         "Danke, eingegangen" an Formular (sofort)
                                  ▼
                 Claude ordnet ein + schreibt Antwort-Entwurf (JSON-Schema)
                                  ▼
             Auswertung (Fehler/Refusal/kaputtes JSON ─► Status "manuell")
                                  ▼
                 kein Spam ─► Freigabe-Mail an Inhaber (Mensch prüft & sendet)
```

Der Kunde des Betriebs bekommt **nie direkt** eine KI-Mail. Der Inhaber prüft
den Entwurf und sendet selbst. Das ist Absicht: weniger Haftungsrisiko, keine
falschen Zusagen, und KI-Kennzeichnung nach Art. 50 AI Act bleibt einfach
(menschliche redaktionelle Kontrolle).

## Einrichtung

**Für den echten Betrieb mit Website und HTTPS: `deploy/ANLEITUNG.md`.**
Die folgenden Schritte sind für einen lokalen Test auf deinem Rechner.

### Lokal (ca. 30 Minuten)

Voraussetzungen: Docker, ein Claude-API-Schlüssel (console.anthropic.com),
ein SMTP-Postfach zum Versenden.

```bash
cd automation/n8n
cp .env.example .env
# N8N_ENCRYPTION_KEY setzen:  openssl rand -hex 32
docker compose up -d
docker compose exec n8n n8n import:workflow --input=/workflows/01-ki-lead-responder.json
```

Dann in n8n (http://localhost:5678):

1. **Credentials → New → Header Auth**: Name `x-api-key`, Value = dein
   Claude-API-Schlüssel. Im Node „Claude analysiert“ auswählen.
2. **Credentials → New → SMTP**: Postfach-Zugang. Im Node
   „Freigabe-Mail an Inhaber“ auswählen und Absender (`fromEmail`) anpassen.
3. Im Node **„Eingabe prüfen“** den Block `KONFIG` anpassen
   (Firmenname, Branche, Leistungen, Ton, `inhaber_email`).
4. Workflow **veröffentlichen** („Publish“, ab n8n 2.x statt „Activate“).
   Per CLI: `docker compose exec n8n n8n publish:workflow --id=<ID>`;
   das geht erst, wenn alle Credentials gesetzt sind.

Testen:

```bash
./automation/scripts/test_anfrage.sh            # lokal, Production-URL
./automation/scripts/test_anfrage.sh test       # während "Test workflow" läuft
```

## Geprüft

End-to-End getestet mit n8n 2.50 (Node 24): Import, Publish, Webhook
(200 bei gültiger, 400 bei ungültiger Anfrage), Claude-Request mit korrekten
Headern/Body (gegen einen lokalen API-Mock), Freigabe-Mail per SMTP.
Ein echter Lauf gegen die Claude API steht noch aus (braucht deinen Schlüssel).

## Entwicklung

Die JavaScript-Logik der Code-Nodes liegt in `n8n/src/` und wird getestet,
ohne n8n und ohne API-Kosten:

```bash
node --test automation/n8n/tests/test_code_nodes.mjs
python3 automation/n8n/build_workflows.py   # JSON neu bauen nach Änderungen in src/
```

## Kosten

| Posten | Kosten |
|---|---|
| n8n Community Edition (selbst gehostet) | CHF 0 + Server ca. CHF 5–10/Monat (kleiner VPS, z. B. bei einem Schweizer Hoster) |
| Claude API, Modell `claude-opus-5-5`, effort `low` | grob 2–5 Cent pro Anfrage (≈1,5k Tokens rein, ≈1–2k raus inkl. Denken, bei 4 $/20 $ pro Mio.) |
| Günstiger: `claude-haiku-5-5` (0,10 $/0,50 $ pro Mio.) | Bruchteil eines Cents – in `KONFIG.modell` umstellen, vorher an echten Anfragen prüfen |

Bei 300 Anfragen im Monat sind das etwa CHF 6–15 API-Kosten (mit Haiku deutlich unter CHF 1).
Die Tokens stehen im Feld `tokens` der Auswertung – so lässt sich das real messen.

## Recht & Sicherheit (Schweiz, Kurzfassung, keine Rechtsberatung)

Ausführlich: `business/schweiz-checkliste.md`.

- **Datenschutz (DSG)**: Formular mit Einwilligungs-Checkbox (`einwilligung`)
  und Datenschutzerklärung, die die Übermittlung an Anthropic (USA) und die
  Garantie nennt (Standardvertragsklauseln mit Swiss Addendum im DPA von
  Anthropic). Mit jedem Kunden einen **Auftragsbearbeitungsvertrag**
  (DSG Art. 9). n8n speichert erfolgreiche Ausführungen nicht
  (`saveDataSuccessExecution: none`). Hosting in der Schweiz wählen.
- **Praxen** (Berufsgeheimnis, StGB 321): Patientendaten nicht ohne Abklärung
  über die US-API schicken – zum Start keine Praxen.
- **KI-Transparenz**: In der Schweiz noch keine KI-Gesetzespflicht; der
  Entwurf wird vom Inhaber geprüft und gesendet. Für Kunden in der EU gilt
  zusätzlich EU AI Act Art. 50 (bei direkt antwortenden Bots: KI-Hinweis).
- **Prompt-Injection**: Kundentext steht in `<anfrage>`-Tags und wird als Daten
  behandelt; das Modell darf keine Preise/Termine zusagen, und nichts geht
  ungeprüft raus.
- **Sicherheit**: n8n regelmässig updaten, Port nur lokal oder hinter
  HTTPS-Proxy, `.env` nie committen.

## Nächste Bausteine (geplant)

- 02 Rechnungs-/Beleg-Erfassung (E-Mail-Anhang → Daten → Tabelle)
- 03 Google-Bewertungen beantworten (Entwurf → Freigabe)
- 04 Content-Pipeline für den Erklärkanal (Recherche → Skript → Freigabe)
