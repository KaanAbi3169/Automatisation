# Automation: KI-Posteingang für Schweizer KMU

Das Produkt hinter der Website: Anfragen aus dem Kontaktformular oder dem
E-Mail-Postfach eines Betriebs werden von Claude eingeordnet (Art, Dringlichkeit,
Spam) und mit einem fertigen Antwort-Entwurf an den Inhaber geschickt. Der
Inhaber prüft und sendet selbst. Ein Server und ein n8n bedienen alle Kunden;
was kundenspezifisch ist, steht in einer einzigen Datei (`konfig.json`).

```
Formular (Webhook) ─┐                                          ┌─► Freigabe-Mail an Inhaber
                    ├─► prüfen ─► Claude (JSON-Schema) ─► auswerten ─┤   («Antworten» geht an die anfragende Person)
E-Mail (IMAP) ──────┘                                          ├─► Spam: nur gezählt
                                                               └─► KI-Problem: Anfrage trotzdem an Inhaber
                                                                   + [HINWEIS] an Betreiber
Jeden Morgen: Statistik ─► Monatsbericht an Inhaber, Abrechnung an Betreiber, Stille-Hinweis
Jeder Fehler: Fehler-Workflow ─► [ALARM] an Betreiber
```

Nichts geht ungeprüft an Kunden des Betriebs. Das ist Absicht: keine falschen
Zusagen (Preise, Termine), weniger Haftung, und die Verantwortung für jede
Antwort bleibt beim Menschen.

## Ordner

| Pfad | Inhalt |
|---|---|
| `kunden/README.md` | **Ablauf pro Kunde**, Live-Gang-Checkliste, alle Felder der `konfig.json` |
| `kunden/beispiel/` | Beispielkunde (Sanitär): Konfiguration, Testfälle, gebaute Workflows |
| `n8n/build_workflows.py` | Baut aus `konfig.json` + `n8n/src/` die Workflows eines Kunden |
| `n8n/src/` | Logik der Code-Knoten (JavaScript), getestet ohne n8n |
| `n8n/lib/code_ausfuehren.mjs` | Führt Code-Knoten wie n8n aus (für Tests und Qualitätstest) |
| `n8n/tests/` | Unit-Tests aller Code-Knoten und des Builds |
| `n8n/vorlagen/` | Vorlage für das Formular-Snippet |
| `n8n/docker-compose.yml` | n8n lokal zum Ausprobieren |
| `qualitaet/` | Qualitätstest mit echten Claude-Aufrufen vor jedem Live-Gang |
| `scripts/test_anfrage.sh` | Testanfrage an eine Formular-Adresse senden |
| `../deploy/kunde.py` | Kunden auf dem Server einspielen, Zugangsdaten setzen, Status, pausieren, KI-Postfächer aufräumen |

## Workflows pro Kunde

| Workflow | Auslöser | Aufgabe |
|---|---|---|
| `00 Fehler-Alarm (<kunde>)` | Fehler in einem Workflow des Kunden | `[ALARM]`-Mail mit Knoten, Meldung und Tipps |
| `01 KI-Posteingang (<kunde>)` | Formular-Webhook, IMAP-Postfach, jeden Morgen 07:05 | Anfragen verarbeiten, Statistik schreiben, Bericht und Abrechnung |

Die Statistik liegt in einer n8n-Datentabelle `ki_statistik_<kunde>`: eine Zeile
pro Anfrage mit Monat, Kanal, Kategorie, Status, Dringlichkeit und Tokens,
**ohne Namen, Adressen oder Text**.

## Lokal ausprobieren (ca. 20 Minuten)

Voraussetzungen: Docker, Python 3, Node.js 20 oder neuer.

```bash
cd automation/n8n
cp .env.example .env                       # N8N_ENCRYPTION_KEY setzen: openssl rand -hex 32
docker compose up -d                       # http://localhost:5678: Owner-Konto anlegen
python3 ../../deploy/kunde.py --compose docker-compose.yml --basis-url http://localhost:5678 \
  ausrollen beispiel --platzhalter-ok      # fragt Claude-Schlüssel, SMTP und IMAP ab
../scripts/test_anfrage.sh beispiel        # Testanfrage; Freigabe-Mail geht an inhaber_email
```

Für einen echten Test vorher in `kunden/beispiel/konfig.json` die Adressen
(`inhaber_email`, `betreiber.*`) auf eigene Postfächer ändern und, ohne
E-Mail-Postfach, `kanaele.email` auf `false` setzen.

## Entwicklung

```bash
node --test automation/n8n/tests/test_code_nodes.mjs        # Code-Knoten und Build, ohne n8n, ohne Kosten
python3 automation/n8n/build_workflows.py --alle            # nach Änderungen in src/ oder konfig.json
python3 automation/n8n/build_workflows.py --alle --pruefen  # sind alle Builds aktuell?
node --test automation/qualitaet/test/qualitaetstest.test.mjs   # Qualitätstest gegen eine Attrappe
python3 deploy/test_kunde.py                                # kunde.py: Aufräumen und Verschlüsselung, ohne n8n
```

Regeln:

- Logik nur in `n8n/src/` ändern, nie in den gebauten Workflow-Dateien.
- Jede Änderung an den Anweisungen für Claude (`src/claude_anfrage.js`) vor dem
  Ausrollen mit dem Qualitätstest an mindestens einem Kunden prüfen.
- IDs sind stabil (aus Kunde und Name berechnet): Neu ausrollen ersetzt die
  Workflows, statt Kopien anzulegen.

## Kosten pro Kunde

| Posten | Kosten |
|---|---|
| n8n Community Edition | CHF 0 (selbst gehostet, ein Server für alle Kunden) |
| Claude `claude-opus-5-5`, Aufwand `low` | Schätzung USD 0.02–0.05 pro Anfrage (2–5k Tokens rein, 1–2k raus inkl. Denken, bei USD 4/20 pro Mio.) |
| bei 300 Anfragen im Monat | ca. CHF 8–12 |
| günstiger: `claude-haiku-5-5` (USD 0.10/0.50 pro Mio.) | ein Bruchteil davon; nur nach bestandenem Qualitätstest umstellen |

Gemessene Werte: Der Qualitätstest zeigt die Kosten pro Fall, die
`[ABRECHNUNG]`-Mail die tatsächlichen Kosten pro Kunde und Monat.

## Recht und Sicherheit (Schweiz, Kurzfassung, keine Rechtsberatung)

Ausführlich: `business/schweiz-checkliste.md`.

- **Datenschutz (DSG):** Das Formular holt die Einwilligung ein; die
  Datenschutzerklärung des Kunden nennt die Übermittlung an Anthropic (USA)
  und die Garantie (Standardvertragsklauseln). Mit jedem Kunden einen
  **Auftragsbearbeitungsvertrag** (DSG Art. 9). Anfragen werden nach der
  Verarbeitung nicht gespeichert, die Statistik enthält nur Zahlen.
- **Praxen** (Berufsgeheimnis, StGB 321): keine Patientendaten über die US-API,
  zum Start keine Arzt-, Therapie- oder Anwaltskunden.
- **KI-Transparenz:** In der Schweiz besteht noch keine KI-Gesetzespflicht;
  der Inhaber prüft und sendet jede Antwort selbst. Für Kunden in der EU gilt
  zusätzlich der EU AI Act (Art. 50 bei direkt antwortenden Bots).
- **Prompt-Injection:** Der Anfragetext steht in eigenen Tags und gilt als Daten.
  Versuche, die Regeln auszuhebeln, werden als Spam eingeordnet (Qualitätstest
  prüft das mit dem Fall `injection`). Nichts geht ungeprüft raus.
- **Betrieb:** Editor nur mit Zusatzpasswort und Zwei-Faktor-Anmeldung,
  Zugangsdaten verschlüsselt in n8n, n8n auf Hauptversion 2 festgelegt,
  monatliche Updates (`deploy/ANLEITUNG.md`).

## Nächste Bausteine (Erweiterungen ab CHF 490)

- Belege erfassen (Mail-Anhang → Daten → Tabelle für die Buchhaltung)
- Google-Bewertungen beantworten (Entwurf → Freigabe)
- Terminbestätigungen und Erinnerungen
