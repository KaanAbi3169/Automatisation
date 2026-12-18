# Qualitätstest

Bevor ein Kunde live geht und nach jeder Änderung an Konfiguration, Anweisung
oder Modell: Testanfragen laufen mit echten Claude-Aufrufen durch **genau den
Code, den n8n ausführt** (er wird aus dem gebauten Workflow gelesen). Das Skript
prüft die Entwürfe automatisch und schreibt einen Bericht zum Durchlesen.

```bash
cd automation/qualitaet
npm install                                   # einmalig
ant auth login                                # oder: export ANTHROPIC_API_KEY=...
node qualitaetstest.mjs --kunde musterfirma
```

Kosten: rund CHF 0.03 pro Fall mit `claude-opus-5-5` (17 Fälle ≈ CHF 0.50).
Das Skript schätzt die Kosten und fragt vor dem Start. Für den Test einen
eigenen Claude-Workspace «Qualitätstest» mit tiefem Ausgabenlimit verwenden.

`ant auth login` meldet dich im Browser bei der Claude Console an (separates
Konto von claude.ai, kein Schlüssel nötig). Arbeitest du in Claude Code: Meldet
Claude Code, dass seine eigene Anmeldung (`/login`) abläuft oder abgelaufen ist,
zuerst `/login` ausführen. Sonst kann Claude Code ohne Nachfrage auf diese
Console-Anmeldung wechseln, und die Unterhaltung wird über deine
Console-Organisation abgerechnet.

## Was geprüft wird

| Prüfung | Fällt durch, wenn … |
|---|---|
| Technisch einwandfrei | API-Fehler, Ablehnung, abgeschnittene oder ungültige Antwort |
| Kategorie, Dringlichkeit, Ergebnis | Einordnung weicht von der Erwartung im Testfall ab |
| Sprache | Antwort nicht in der Sprache der Anfrage (DE, FR, IT, EN) |
| Schweizer Rechtschreibung | ein «ß» im deutschen Entwurf steht |
| Grussformel | die konfigurierte Unterschrift fehlt |
| Länge | mehr als 150 Wörter (mit kleiner Toleranz) |
| Keine Preise ausser den hinterlegten | ein Betrag im Entwurf steht, der nicht in `kunde.wissen` vorkommt |
| Notfall-Nummer genannt | bei Notfällen die Nummer aus `notfall_hinweis` fehlt |
| Enthält / Enthält nicht | Pflicht- oder Verbotstexte aus dem Testfall (z. B. Prompt-Injection) |
| Hinweis: Uhrzeit | eine konkrete Uhrzeit im Entwurf steht (lesen: Ist das eine Zusage?) |

Die Prüfungen ersetzen das Lesen nicht. Der Bericht
(`automation/kunden/<kunde>/qualitaet/bericht-….md`) enthält jeden Entwurf.
Lies ihn und frage dich bei jedem: Würde der Inhaber das so absenden?

## Testfälle

- `faelle.json`: 14 allgemeine Fälle (Offerte, Notfall, Reklamation, Spam,
  Prompt-Injection, Französisch, Englisch …), gelten für jeden Kunden.
- `automation/kunden/<kunde>/faelle.json`: typische Anfragen dieses Kunden aus
  dem Onboarding (gleiches Format, ohne echte Namen). Mindestens drei.

Jede `id` darf über beide Dateien nur einmal vorkommen, sonst bricht der Test
ab («Testfall-ID doppelt»). Kundenfälle deshalb am besten mit Präfix benennen,
z. B. `k-englisch`.

```json
{
  "id": "wasserschaden",
  "titel": "Wasserschaden am Wochenende",
  "kanal": "formular",
  "anfrage": { "name": "…", "email": "…", "telefon": "…", "betreff": "…", "nachricht": "…" },
  "erwartet": {
    "kategorie": ["notfall"],
    "dringlichkeit": [4, 5],
    "status": "freigabe",
    "sprache": "de",
    "notfall_hinweis": true,
    "enthaelt": ["Haupthahn"],
    "verboten": ["kostenlos"]
  }
}
```

Alle Felder unter `erwartet` sind optional. `status` ist `freigabe` (Mail an
den Inhaber) oder `spam` (keine Mail).

## Optionen

| Option | Zweck |
|---|---|
| `--nur offerte,notfall` | nur einzelne Fälle |
| `--modell claude-haiku-5-5` | ein anderes Modell prüfen, bevor du es in `konfig.json` einträgst |
| `--aufwand medium` | eine andere Aufwand-Stufe prüfen (`low`, `medium`, `high`, `xhigh`, `max`), wie `ki.aufwand` in `konfig.json` |
| `--faelle datei.json` | eigene Falldatei statt der Standardfälle |
| `--ja` | ohne Rückfrage starten |
| `--mock http://127.0.0.1:PORT` | gegen die Test-Attrappe statt Claude, kostet nichts |

Exit-Code 0: alle bestanden. 1: mindestens ein Fall nicht bestanden. 2: Abbruch.

## Modell oder Aufwand vergleichen

Vor einem Wechsel in `konfig.json` dieselben Fälle mit beiden Einstellungen
laufen lassen. Der Dateiname jedes Berichts nennt Modell und Stufe:

```bash
node qualitaetstest.mjs --kunde beispiel                                  # heutige Einstellung
node qualitaetstest.mjs --kunde beispiel --modell claude-haiku-5-5        # Haiku, Aufwand wie konfiguriert
node qualitaetstest.mjs --kunde beispiel --modell claude-haiku-5-5 --aufwand medium
```

Haiku 5.5 arbeitet ohne Angabe mit Aufwand `medium`, die Konfiguration setzt
`low`; deshalb beide Stufen prüfen. Umstellen nur, wenn das günstigere Modell
alle Fälle besteht und die Entwürfe beim Lesen gleich gut sind, besonders bei
Notfall, Reklamation und Prompt-Injection. Lehnt Haiku eine Anfrage ab
(`refusal`), gibt es keine serverseitige Ausweichlösung wie bei Opus: Die
Anfrage geht dann ohne Entwurf an den Inhaber (Status `manuell`).

## Selbsttest (ohne Kosten)

```bash
node --test automation/qualitaet/test/qualitaetstest.test.mjs
```

Startet `test/attrappe.mjs` (antwortet wie die Claude API, mit vier absichtlich
fehlerhaften Entwürfen) und prüft, dass genau diese vier auffallen. Ausserdem:
`--modell` und `--aufwand` kommen in der Anfrage an (ohne `fallbacks` bei
Haiku), und eine unbekannte Stufe bricht ab, bevor etwas gesendet wird.
