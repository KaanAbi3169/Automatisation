# Live gehen: ein Server für alle Kunden (Schweiz)

Ergebnis am Ende:

- `https://deine-domain.ch`: deine Website mit Demo und Anfrageformular
- `https://n8n.deine-domain.ch`: n8n verarbeitet die Anfragen aller Kunden
  (Formular-Adressen öffentlich, Editor hinter einem zusätzlichen Passwort)
- HTTPS automatisch, Firewall, Sicherheitsupdates, tägliche Sicherung
- Pro Kunde eigene Workflows, Zugangsdaten, Statistik und Formular-Adresse

```
Website Kunde A ──Formular──► https://n8n.deine-domain.ch/webhook/kunde-a-anfrage ──┐
info@kunde-b.ch ──Weiterleitung als Kopie──► KI-Postfach (IMAP) ─────────────────────┤
                                                                                     ▼
                       n8n: «01 KI-Posteingang (kunde-x)» ──► Claude API (Einordnung + Entwurf)
                                                                                     ▼
                     Freigabe-Mail an den Inhaber ──► er prüft, passt an und sendet selbst
```

Zeitaufwand beim ersten Mal: 2 bis 3 Stunden. Du brauchst einen Browser und ein
Terminal (Mac/Linux: «Terminal», Windows: «PowerShell»).

Laufende Kosten: Server ca. CHF 10–20, Domain und Mail einige Franken pro Monat,
Claude nach Verbrauch (ca. CHF 0.03 pro Anfrage mit `claude-opus-5-5`).

---

## Teil A: Vorbereitung

### 1. Domain

Bei einem Schweizer Anbieter eine `.ch`-Domain registrieren. Den Namen vorher
prüfen (Markenregister Swissreg, Websuche), siehe `website/README.md`.

### 2. Mail-Postfächer

Beim Mail-Anbieter deiner Domain (z. B. Infomaniak, Hostpoint, cyon) anlegen:

| Postfach | Wofür |
|---|---|
| `assistent@deine-domain.ch` | Absender aller Freigabe-Mails, Berichte und Alarme (SMTP) |
| `betrieb@deine-domain.ch` | Empfang von Alarmen, Hinweisen und Abrechnungen (kann auch dein normales Postfach sein) |
| `ki-<kunde>@deine-domain.ch` | Nur für Kunden mit E-Mail-Kanal: ein eigenes KI-Postfach pro Kunde (IMAP) |

Wichtig für die Zustellung: Beim Mail-Anbieter **SPF, DKIM und DMARC** für die
Domain einschalten (Anleitung des Anbieters, meist ein Klick oder drei DNS-Einträge).
Sonst landen Freigabe-Mails im Spam-Ordner der Inhaber.

KI-Postfächer ruft n8n nur mit **SSL** ab (IMAP, meist Port 993). STARTTLS
nimmt `kunde.py` für IMAP nicht an, weil n8n die Verbindung dann unverschlüsselt
aufbaut. In KI-Postfächern liegen Personendaten: Mails, die älter als 30 Tage
sind, löscht der Server jede Nacht (`kunde.py aufraeumen`, Zusage im AVV).

### 3. Claude-Konto

1. Auf `console.anthropic.com` ein Konto und eine Organisation anlegen,
   Zahlungsmittel hinterlegen. Abgerechnet wird in USD nach Verbrauch.
2. Unter *Workspaces* pro Kunde einen Workspace anlegen (z. B. `kunde-musterfirma`)
   und ein **monatliches Ausgabenlimit** setzen. Richtwert: USD 20 pro Kunde
   (300 Anfragen kosten etwa USD 10–15). So trifft ein Fehler bei einem Kunden
   nie die Kosten aller Kunden.
3. Im Workspace einen API-Schlüssel erstellen. `kunde.py` fragt ihn beim
   Ausrollen ab und speichert ihn verschlüsselt in n8n. Nirgends sonst ablegen.
4. Für deine eigene Website ebenfalls einen Workspace anlegen (`betreiber`).

Datenschutz: Anthropic ist Unterauftragsbearbeiter (USA). Die
Datenschutzvereinbarung (DPA) von Anthropic gilt mit den kommerziellen
Bedingungen. Als PDF für deine Unterlagen ablegen und im AVV mit jedem Kunden
nennen (`business/schweiz-checkliste.md`).

### 4. Server mieten

Einen **VPS** bei einem Anbieter mit Rechenzentrum in der Schweiz mieten,
z. B. Infomaniak, Hostpoint, cyon oder Exoscale.

| Einstellung | Wert |
|---|---|
| Betriebssystem | **Ubuntu 24.04** (Debian 12 geht auch) |
| Arbeitsspeicher | **2 GB** für den Start, **4 GB** ab etwa 10 Kunden |
| Speicher | mind. 20 GB |
| Zugang | **SSH-Schlüssel** (nötig: `setup.sh` schaltet die Passwort-Anmeldung ab) |

Noch keinen SSH-Schlüssel? Auf deinem Rechner `ssh-keygen -t ed25519` ausführen
(geht auch in der Windows-PowerShell), eine Passphrase wählen und den Inhalt von
`~/.ssh/id_ed25519.pub` beim Bestellen als SSH-Schlüssel hinterlegen. Die Datei
ohne `.pub` ist der private Schlüssel: im Passwort-Manager sichern. Ohne ihn
kommst du nach Schritt 7 nur noch über die Konsole des Hosters auf den Server.

IP-Adresse notieren. Mit dem Anbieter den **Auftragsbearbeitungsvertrag**
abschliessen (meist im Kundenkonto).

### 5. DNS

Beim Domain-Anbieter drei **A-Einträge** auf die Server-IP setzen:

| Name | Typ | Wert |
|---|---|---|
| `@` (die Domain selbst) | A | Server-IP |
| `www` | A | Server-IP |
| `n8n` | A | Server-IP |

Das kann bis zu einer Stunde dauern. Die Mail-Einträge (MX, SPF, DKIM) bleiben unverändert.

---

## Teil B: Server einrichten

### 6. Projekt auf den Server holen

```bash
ssh root@SERVER-IP
```

**Variante A, mit git (empfohlen, Updates mit `git pull`).** Ist das Repository
privat, braucht der Server einen Lese-Schlüssel (Deploy Key):

```bash
apt-get install -y git
ssh-keygen -t ed25519 -f ~/.ssh/deploy_key -N "" -C "anfrageklar-server"
cat ~/.ssh/deploy_key.pub
# Auf GitHub: Repository → Settings → Deploy keys → Add deploy key.
# Den Schlüssel von oben einfügen, «Allow write access» NICHT ankreuzen.
GIT_SSH_COMMAND="ssh -i ~/.ssh/deploy_key" \
  git clone git@github.com:DEIN-GITHUB-NAME/Automatisation.git /opt/anfrageklar
cd /opt/anfrageklar
git config core.sshCommand "ssh -i ~/.ssh/deploy_key"
git checkout claude/clever-ramanujan-5l6djc   # oder main, sobald gemergt
```

**Variante B, als ZIP.** Auf GitHub den Branch wählen, *Code → Download ZIP*, dann:

```bash
# auf deinem Rechner:
scp Automatisation.zip root@SERVER-IP:/opt/
# auf dem Server:
apt-get install -y unzip && cd /opt && unzip Automatisation.zip && mv Automatisation-* anfrageklar
```

### 7. Einrichtungs-Skript

```bash
cd /opt/anfrageklar
sudo bash deploy/setup.sh deine-domain.ch deine@email.ch
```

Das Skript braucht ca. 5 Minuten und darf jederzeit erneut laufen. Es

- aktualisiert das System und schaltet automatische Sicherheitsupdates ein,
- installiert Docker aus der offiziellen Quelle,
- öffnet in der Firewall nur SSH, HTTP und HTTPS,
- schaltet die **Passwort-Anmeldung per SSH** ab, wenn du mit deinem Schlüssel
  angemeldet bist (sonst nur eine Warnung, damit du dich nicht aussperrst),
- erzeugt `deploy/.env` mit dem Schlüssel, der alle Zugangsdaten in n8n verschlüsselt,
- erzeugt das **Editor-Passwort** und zeigt es einmal an,
- verbindet deine Website mit deinem eigenen Posteingang (Kunde `betreiber`),
- prüft die DNS-Einträge und startet Website und n8n mit HTTPS,
- richtet die tägliche Sicherung ein (n8n-Daten, `.env`, Kundenordner) und das
  nächtliche Aufräumen der KI-Postfächer (Mails nach 30 Tagen löschen).

Meldet das Skript am Ende «Die Passwort-Anmeldung ist jetzt abgeschaltet»: in
einem **zweiten Terminal** `ssh root@SERVER-IP` testen, bevor du das erste
schliesst. Klappt es nicht, im ersten Terminal
`rm /etc/ssh/sshd_config.d/10-anfrageklar.conf && systemctl reload ssh`.

Danach sofort in den Passwort-Manager:

1. das angezeigte **Editor-Passwort** (Benutzer `betreiber`)
2. den Inhalt von `deploy/.env` (`cat /opt/anfrageklar/deploy/.env`).
   Ohne den `N8N_ENCRYPTION_KEY` darin lässt sich keine Sicherung wiederherstellen.

### 8. n8n: Owner-Konto und Zwei-Faktor-Anmeldung

1. `https://n8n.deine-domain.ch` öffnen. Der Browser fragt zuerst nach dem
   Editor-Passwort (Benutzer `betreiber`), danach kommt n8n.
2. Das **Owner-Konto** anlegen (eigenes, starkes Passwort).
3. In den persönlichen Einstellungen die **Zwei-Faktor-Anmeldung (MFA)** einschalten.

Workflows und Zugangsdaten legst du nicht im Browser an. Das erledigt `kunde.py`.

### 9. Eigener Posteingang (Kunde `betreiber`)

Die Anfragen über deine eigene Website laufen durch dasselbe System wie bei
Kunden. So nutzt du das Produkt jeden Tag selbst.

Auf **deinem Rechner** im Projektordner:

```bash
mkdir -p automation/kunden/betreiber
cp automation/kunden/beispiel/konfig.json automation/kunden/betreiber/
```

`automation/kunden/betreiber/konfig.json` anpassen (alle Felder: `automation/kunden/README.md`):

| Feld | Wert |
|---|---|
| `kunde.slug` | `betreiber` |
| `kunde.firmenname`, `branche`, `leistungen` | deine Firma, z. B. «KI-Automatisierung für KMU» |
| `kunde.websites` | `["https://deine-domain.ch", "https://www.deine-domain.ch"]` |
| `kunde.inhaber_email` | deine Adresse |
| `kunde.wissen` | Fakten aus deinem Angebot (Preise, Ablauf), nur Belegtes |
| `kunde.notfall_hinweis` | `""` |
| `kanaele.email` | `false` (nur Formular) |
| `abrechnung.an_betreiber` | `false` |
| `betreiber.*`, `server.domain` | deine Absenderadresse, Alarm-Adresse und Domain |

Dann bauen und auf den Server kopieren:

```bash
python3 automation/n8n/build_workflows.py --kunde betreiber
scp -r automation/kunden/betreiber root@SERVER-IP:/opt/anfrageklar/automation/kunden/
```

Auf dem **Server**:

```bash
cd /opt/anfrageklar
sudo python3 deploy/kunde.py ausrollen betreiber
```

`kunde.py` fragt den Claude-API-Schlüssel und die SMTP-Daten ab (unsichtbare
Eingabe), testet die Anmeldung, veröffentlicht die Workflows und prüft das
Formular. Am Ende steht «Formular …: bereit».

Test: `https://deine-domain.ch` öffnen und das Formular senden. Nach 10 bis 30
Sekunden kommt die Freigabe-Mail. Kommt sie nicht, siehe «Fehler beheben».

### 10. Überwachung von aussen

n8n meldet Fehler selbst (Alarm-, Hinweis- und Stille-Mails). Fällt aber der
ganze Server aus, kann er nichts mehr melden. Deshalb bei einem Uptime-Dienst
(die kostenlose Stufe genügt) zwei Prüfungen alle 5 Minuten anlegen, mit Alarm
per Mail und App:

| Adresse | Erwartet |
|---|---|
| `https://n8n.deine-domain.ch/healthz/readiness` | HTTP 200 (n8n läuft, Datenbank bereit) |
| `https://deine-domain.ch` | HTTP 200 |

---

## Teil C: Kunden einrichten

Ablauf, Live-Gang-Checkliste und alle Einstellungen stehen in
**`automation/kunden/README.md`**. Kurzfassung:

```bash
# auf deinem Rechner (Konfiguration mit dem Claude-Code-Skill /neuer-kunde oder von Hand)
python3 automation/n8n/build_workflows.py --kunde musterfirma
node automation/qualitaet/qualitaetstest.mjs --kunde musterfirma
scp -r automation/kunden/musterfirma root@SERVER-IP:/opt/anfrageklar/automation/kunden/
# auf dem Server
sudo python3 deploy/kunde.py ausrollen musterfirma
```

---

## Laufender Betrieb

Auf dem Server in `/opt/anfrageklar`:

| Aufgabe | Befehl |
|---|---|
| Alle Kunden prüfen | `sudo python3 deploy/kunde.py status --formular` |
| Dienste ansehen | `cd deploy && docker compose ps` |
| Protokoll | `cd deploy && docker compose logs -f --tail 100 n8n` |
| Zugangsdaten ändern (Passwort, API-Schlüssel) | `sudo python3 deploy/kunde.py zugangsdaten <kunde>` |
| Kunde pausieren | `sudo python3 deploy/kunde.py pausieren <kunde>` |
| KI-Postfächer: was die nächste Nacht löscht | `sudo python3 deploy/kunde.py aufraeumen --trocken` |
| Protokoll der Nacht (Sicherung, Aufräumen) | `tail -n 20 /var/log/anfrageklar-backup.log /var/log/anfrageklar-aufraeumen.log` |
| Sicherung von Hand | `sudo deploy/backup.sh` |
| Sicherungen holen (wöchentlich) | auf deinem Rechner: `scp -r root@SERVER-IP:/root/backups ./backups-server/` |
| Website ändern | Dateien in `website/` ersetzen, wirkt sofort |

Diese Mails kommen automatisch an `betreiber.alarm_email`:

| Betreff | Wann | Was tun |
|---|---|---|
| `[ALARM] …` | ein Workflow ist abgebrochen | Die Mail nennt Knoten, Meldung und Tipps |
| `[HINWEIS] … ohne KI zugestellt` | Claude-Aufruf fehlgeschlagen; der Inhaber hat die Anfrage trotzdem erhalten | Schlüssel, Ausgabenlimit, Guthaben prüfen |
| `[HINWEIS] … seit X Tagen keine Anfrage` | Formular oder Weiterleitung beim Kunden evtl. kaputt | Testanfrage: `automation/scripts/test_anfrage.sh <formular-adresse>` |
| `[ABRECHNUNG] …` | am 1. des Monats, pro Kunde | Mehranfragen verrechnen, KI-Kosten ansehen |

## Aktualisieren

**Monatlich** (Sicherheitsupdates für n8n 2.x und Caddy):

```bash
cd /opt/anfrageklar/deploy
sudo ./backup.sh
docker compose pull && docker compose up -d
sudo python3 kunde.py status --formular
tail -n 40 /var/log/anfrageklar-backup.log /var/log/anfrageklar-aufraeumen.log   # jede Nacht «ok», kein FEHLER?
```

**Neue Version dieses Projekts** (z. B. verbesserte Anweisungen an Claude):

```bash
cd /opt/anfrageklar && git pull     # Variante A
for k in automation/kunden/*/; do
  k=$(basename "$k"); [ "$k" = beispiel ] || sudo python3 deploy/kunde.py ausrollen "$k"
done
```

Kundenordner, `.env` und `config.js` sind nicht im Repository und bleiben bei
`git pull` unverändert. Das Formular ist pro Kunde für wenige Sekunden nicht erreichbar.

**Neue Hauptversion von n8n (z. B. 3.x):** Beide Compose-Dateien sind auf `n8n:2`
festgelegt, damit kein ungetesteter Versionssprung passiert. Wechsle erst nach
einem lokalen Test: Image-Tag in `automation/n8n/docker-compose.yml` ändern,
Beispielkunden lokal ausrollen, Testanfrage senden, Tests laufen lassen
(`automation/README.md`). Erst dann `deploy/docker-compose.yml` anpassen.

## Wiederherstellen

Nach einem Serververlust auf einem neuen Server die Schritte 4 bis 7 ausführen, dann:

```bash
cd /opt/anfrageklar/deploy
docker compose down
cp /PFAD/env_DATUM .env                                   # gleicher N8N_ENCRYPTION_KEY!
tar xzf /PFAD/kunden_DATUM.tar.gz -C ../automation
VOLUME=$(docker volume ls -q | grep n8n_data)
docker run --rm -v "$VOLUME":/daten -v /PFAD:/quelle alpine \
  sh -c 'rm -rf /daten/* /daten/.[!.]* ; tar xzf /quelle/n8n_DATUM.tar.gz -C /daten'
docker compose up -d
sudo python3 kunde.py status --formular
```

Einmal im Quartal üben, z. B. auf einem kleinen Test-Server. Eine Sicherung,
die nie zurückgespielt wurde, ist nicht geprüft.

## Fehler beheben

| Problem | Ursache / Lösung |
|---|---|
| Browser meldet Zertifikatsfehler | DNS zeigt noch nicht auf den Server. Warten, dann `docker compose restart caddy`. Protokoll: `docker compose logs caddy` |
| Browser fragt nach Benutzer und Passwort | Das ist das Editor-Passwort aus Schritt 7. Vergessen: Zeile `EDITOR_PASSWORT_HASH=` in `deploy/.env` leeren, `setup.sh` erneut starten |
| n8n-Editor meldet «Verbindung verloren» | Seite neu laden. Bleibt es: `docker compose logs caddy n8n` |
| Formular: «keine Verbindung zum Server» | Domain in `deploy/config.js` falsch, oder die Website-Adresse fehlt in `kunde.websites` (CORS). Danach `kunde.py ausrollen <kunde>` |
| Formular-Adresse liefert 404 | Workflow nicht veröffentlicht: `kunde.py status`, dann `kunde.py ausrollen <kunde>` |
| Betreff beginnt mit `[MANUELL PRÜFEN]` | Claude-Aufruf fehlgeschlagen. Die `[HINWEIS]`-Mail nennt den Grund: Schlüssel (`kunde.py zugangsdaten`), Ausgabenlimit oder Guthaben |
| Keine Freigabe-Mail | Spam-Ordner des Inhabers prüfen (SPF/DKIM, Schritt 2). Sonst in n8n unter *Executions* den Fehllauf öffnen |
| E-Mail-Kanal holt nichts ab | Ist die Weiterleitung beim Kunden aktiv? IMAP-Passwort geändert: `kunde.py zugangsdaten <kunde>` |
| `kunde.py`: «n8n ist nicht bereit» | `docker compose ps`. Startet n8n gerade neu, eine Minute warten |
| Aufräumen: «übersprungen … nicht auf deiner Domain» | Im IMAP-Zugang steht ein Postfach des Kunden statt des KI-Postfachs. Solche Postfächer leert der Server nie. Mit `kunde.py zugangsdaten <kunde>` das KI-Postfach `ki-<kunde>@deine-domain.ch` eintragen |
| Aufräumen: «Zugang ohne SSL» | Der IMAP-Zugang ist unverschlüsselt gespeichert. Mit `kunde.py zugangsdaten <kunde>` neu setzen (SSL, Port 993) |
| SSH: «Permission denied (publickey)» | Die Passwort-Anmeldung ist abgeschaltet (Schritt 7). Mit dem Schlüssel anmelden. Ohne Schlüssel über die Konsole des Hosters: `rm /etc/ssh/sshd_config.d/10-anfrageklar.conf && systemctl reload ssh` |

## Sicherheit (Kurzfassung)

- Öffentlich sind nur die Formular-Adressen (`/webhook/…`) und der Gesundheitscheck.
  Editor und API liegen hinter Editor-Passwort, n8n-Login und Zwei-Faktor-Anmeldung.
- Zugangsdaten liegen nur verschlüsselt in n8n. `.env` und Kundenordner nie ins Repository.
- Das GitHub-Repository auf **privat** stellen (Settings → General → Danger Zone).
- SSH nur mit Schlüssel (`setup.sh` schaltet Passwörter ab), Updates monatlich
  (siehe oben), Sicherungen ausser Haus.
- Mail-Verbindungen nur verschlüsselt: IMAP mit SSL, SMTP mit SSL oder STARTTLS.
  Mails in den KI-Postfächern löscht der Server nach 30 Tagen; Postfächer
  ausserhalb deiner Domain fasst er nicht an.
- Erfolgreiche Ausführungen speichert n8n nicht (`saveDataSuccessExecution: none`).
  Fehlgeschlagene bleiben zur Fehlersuche 14 Tage gespeichert und werden dann
  automatisch gelöscht (`EXECUTIONS_DATA_MAX_AGE=336`).
