# Kunden

Ein Ordner pro Kunde. Die Datei `konfig.json` ist die einzige Stelle, an der
etwas Kundenspezifisches steht. Alles andere wird daraus gebaut.

```
automation/kunden/<kunde>/
  konfig.json              ← von Hand gepflegt (Vorlage: beispiel/konfig.json)
  faelle.json              ← optional: eigene Testfälle für den Qualitätstest
  workflows/*.json         ← gebaut, nicht von Hand ändern
  build.json               ← gebaut: IDs, Zugangsdaten, Formular-Adresse
  formular-snippet.html    ← gebaut: Formular zum Einbauen in die Kunden-Website
  qualitaet/               ← Berichte des Qualitätstests
```

> **Datenschutz:** Das Repository ist öffentlich sichtbar. Echte Kundenordner
> sind deshalb in `.gitignore` ausgeschlossen; versioniert wird nur `beispiel/`.
> Kundenordner liegen auf deinem Rechner und auf dem Server und werden mit
> `deploy/backup.sh` gesichert. Empfehlung: Repository auf GitHub auf *privat*
> stellen (Settings → General → Danger Zone → Change visibility).

## Ablauf pro Kunde

| Schritt | Wer/womit | Ergebnis |
|---|---|---|
| 1. Onboarding-Fragebogen | Kunde füllt `business/vertraege/onboarding-fragebogen.md` aus | Angaben zu Betrieb, Leistungen, Ton, Kanälen |
| 2. Konfiguration | Claude-Code-Skill `/neuer-kunde` oder von Hand aus `beispiel/` | `konfig.json` |
| 3. Prüfen und bauen | `python3 automation/n8n/build_workflows.py --kunde <kunde>` | Workflows, Snippet |
| 4. Qualitätstest | `node automation/qualitaet/qualitaetstest.mjs --kunde <kunde>` | Bericht in `qualitaet/` |
| 5. Auf den Server kopieren | `scp -r automation/kunden/<kunde> root@SERVER:/opt/anfrageklar/automation/kunden/` | |
| 6. Einspielen | `sudo python3 deploy/kunde.py ausrollen <kunde>` | Live, Formular geprüft |
| 7. Live-Gang | siehe unten | Kunde nutzt es |

Kundennamen (Ordner) nur mit `a-z`, `0-9` und `-`, z. B. `muster-haustechnik`.

## Live-Gang (Checkliste)

1. Auftragsbearbeitungsvertrag unterschrieben (`business/vertraege/avv-vorlage.md`).
2. Qualitätstest bestanden, Bericht dem Kunden gezeigt.
3. Kanal eingerichtet:
   - **Formular:** `formular-snippet.html` in die Kunden-Website einbauen (oder
     an die Webagentur des Kunden schicken). Datenschutzerklärung des Kunden
     um den Textbaustein aus dem AVV ergänzen.
   - **E-Mail:** Beim Kunden eine **Weiterleitung als Kopie** von `info@…`
     an das KI-Postfach einrichten. Das Original bleibt unverändert im
     Postfach des Kunden. Nie das Hauptpostfach des Kunden direkt anbinden:
     n8n markiert abgerufene Mails als gelesen. Das KI-Postfach liegt auf der
     eigenen Domain (z. B. `ki-<kunde>@deine-domain.ch`) und wird nur mit SSL
     abgerufen. Mails darin, die älter als 30 Tage sind, löscht der Server
     jede Nacht. Postfächer ausserhalb der eigenen Domain fasst er nie an.
4. Testanfrage über jeden Kanal senden. Die Freigabe-Mail kommt beim Inhaber an,
   und **Antworten** im Mailprogramm geht an die anfragende Person.
5. Dem Inhaber zeigen, wie er freigibt: Entwurf prüfen, anpassen, senden.
6. In der Pipeline auf «Live» setzen. Der erste Monatsbericht kommt am 1. des Folgemonats.

## Ändern, pausieren, beenden

- **Ändern** (z. B. neue Leistung, anderer Ton): `konfig.json` anpassen,
  auf den Server kopieren, `sudo python3 deploy/kunde.py ausrollen <kunde>`.
  Das Formular ist dabei wenige Sekunden nicht erreichbar.
- **Passwort oder API-Schlüssel geändert:** `sudo python3 deploy/kunde.py zugangsdaten <kunde>`
- **Pausieren** (z. B. Zahlungsverzug): `sudo python3 deploy/kunde.py pausieren <kunde>`
- **Kündigung:** pausieren, dann in n8n die beiden Workflows, die
  Zugangsdaten (`… (<kunde>)`) und die Datentabelle `ki_statistik_<kunde>`
  (Bindestriche als `_`) löschen, den Claude-Workspace des Kunden archivieren,
  beim Mail-Anbieter das KI-Postfach des Kunden löschen, den Kundenordner auf
  Server und Rechner löschen. Löschung dem Kunden schriftlich bestätigen
  (Pflicht aus dem AVV).
- **Überblick:** `sudo python3 deploy/kunde.py status --formular`

## konfig.json – alle Felder

### `kunde`

| Feld | Bedeutung |
|---|---|
| `slug` | Kundenname = Ordnername. Steht in Workflow-Namen, Webhook-Pfad und Tabellenname |
| `firmenname` | So wie er in Mails und Berichten erscheinen soll |
| `branche` | Kurz, z. B. «Sanitär- und Heizungsbetrieb». Geht in die Anweisung an Claude |
| `leistungen` | Liste der Leistungen. Claude ordnet Anfragen danach ein |
| `einsatzgebiet` | Z. B. «Stadt Zürich und Agglomeration» |
| `ton` | Z. B. «freundlich, klar, per Sie» |
| `unterschrift` | Grussformel am Ende jedes Entwurfs, Zeilen mit `\n` trennen |
| `inhaber_email` | Hierhin gehen die Freigabe-Mails und der Monatsbericht |
| `websites` | `https://`-Adressen, von denen das Formular senden darf (CORS). Pflicht, wenn `kanaele.formular` aktiv ist |
| `wissen` | Gesicherte Fakten, die Claude verwenden darf (z. B. «Offerten sind kostenlos»). Nur Belegtes eintragen: alles andere sagt Claude nicht zu |
| `notfall_hinweis` | Satz, den Claude nur bei Notfällen in den Entwurf aufnimmt. Leer lassen, wenn es keinen Notdienst gibt |

### `kanaele`

| Feld | Bedeutung |
|---|---|
| `formular` | `true`: Webhook für das Website-Formular |
| `formular_pfad` | Teil der Adresse: `https://n8n.<domain>/webhook/<kunde>-<pfad>` |
| `email` | `true`: Postfach per IMAP abrufen (Weiterleitung als Kopie, siehe oben) |
| `email_postfach` | Ordner im KI-Postfach, meist `INBOX` |

### `geschaeftszeiten`

`tage` (1 = Montag bis 7 = Sonntag), `von`, `bis` (Format `HH:MM`, Zeitzone
Zürich). Anfragen ausserhalb werden im Monatsbericht gezählt: Das ist das
stärkste Argument im Verlängerungsgespräch («23 % kamen abends und am Wochenende»).

### `ki`

| Feld | Bedeutung |
|---|---|
| `modell` | `claude-opus-5-5` (Standard). Günstiger: `claude-haiku-5-5`, vorher mit dem Qualitätstest vergleichen |
| `aufwand` | `low` reicht für Einordnung und kurze Entwürfe. `medium` bei komplexen Anfragen. Vor einem Wechsel mit `qualitaetstest.mjs --aufwand` vergleichen |
| `preis_usd_pro_mio_tokens` | Für die Kostenschätzung im Monatsbericht (Opus 5.5: 4 / 20) |

### `bericht`

| Feld | Bedeutung |
|---|---|
| `monatsbericht` | Bericht am 1. jedes Monats an den Inhaber (nur Zahlen, keine Kundendaten) |
| `minuten_pro_anfrage` | Annahme für «gesparte Zeit» im Bericht (6 Minuten ist vorsichtig) |
| `kosten_anzeigen` | KI-Kosten auch im Bericht des Kunden zeigen. Standard `false`: Die KI-Nutzung ist im Monatspreis enthalten |
| `usd_chf` | Wechselkurs für die Kostenschätzung |
| `stille_alarm_tage` | Hinweis an dich, wenn so viele Tage keine Anfrage kam (0 = aus). Fängt kaputte Formulare ab |

### `abrechnung`

Am 1. jedes Monats bekommst du pro Kunde eine Mail `[ABRECHNUNG] …` mit den
Zahlen für die Rechnung, den KI-Kosten (deine Marge) und dem Bericht, den der
Kunde erhalten hat.

| Feld | Bedeutung |
|---|---|
| `an_betreiber` | Abrechnungs-Mail an `betreiber.alarm_email` senden |
| `inklusive_anfragen` | Im Monatspreis enthaltene Anfragen (Angebot: 300) |
| `preis_mehranfrage_chf` | Preis pro weitere Anfrage (Angebot: 0.10). Spam und Werbung zählen nicht |

### `betreiber` und `server`

| Feld | Bedeutung |
|---|---|
| `betreiber.name` | Dein Firmenname (Fusszeile der Mails) |
| `betreiber.absender` | Absender der Freigabe-Mails, z. B. `KI-Posteingang <assistent@deine-domain.ch>`. Muss zum SMTP-Zugang passen |
| `betreiber.alarm_email` | Hierhin gehen Fehler-Alarme, Hinweise und Stille-Meldungen |
| `server.domain` | Domain deines Servers ohne `n8n.`, z. B. `deine-domain.ch` |

`deploy/kunde.py ausrollen` bricht ab, solange noch Platzhalter aus der
Vorlage (`example.ch`, `Musterfirma`, `000 00 00`) in der Konfiguration stehen.

## Dein eigener Posteingang

Die Anfragen über deine eigene Website laufen durch dasselbe Produkt: Lege
einen Kunden mit dem Namen **`betreiber`** an (deine Firma, deine Leistungen,
`websites: ["https://deine-domain.ch"]`). `deploy/setup.sh` verbindet das
Formular der Website mit `https://n8n.<domain>/webhook/betreiber-anfrage`.
