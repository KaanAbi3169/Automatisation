# Live gehen: Website + n8n auf eigenem Server (Schweiz)

Ergebnis am Ende:

- `https://deine-domain.ch` → Website mit Demo und Formular
- `https://n8n.deine-domain.ch` → n8n, das die Anfragen verarbeitet
- HTTPS automatisch, Firewall, Sicherheitsupdates, tägliche Sicherung

Zeitaufwand: ca. 1–2 Stunden beim ersten Mal. Du brauchst nur einen Browser
und ein Terminal (Mac/Linux: „Terminal“, Windows: „PowerShell“).

---

## 1. Domain kaufen

Bei einem Schweizer Domain-Anbieter eine `.ch`-Domain registrieren
(Name vorher prüfen, siehe `website/README.md`). Kosten: einige Franken pro Jahr.

## 2. Server mieten

Einen **VPS** (virtueller Server) bei einem Anbieter mit Rechenzentrum in der
Schweiz mieten, z. B. Infomaniak, Hostpoint, cyon oder Exoscale.
Preise und Angebote auf der Anbieterseite vergleichen.

Wähle:

| Einstellung | Wert |
|---|---|
| Betriebssystem | **Ubuntu 24.04** |
| Arbeitsspeicher | mind. **2 GB** |
| Speicher | mind. 20 GB |
| Zugang | SSH-Schlüssel (empfohlen) oder Passwort |

Notiere die **IP-Adresse** des Servers.
Schliesse mit dem Anbieter den **Auftragsbearbeitungsvertrag** ab (meist im Kundenkonto).

## 3. DNS einstellen

Beim Domain-Anbieter drei **A-Einträge** auf die Server-IP setzen:

| Name | Typ | Wert |
|---|---|---|
| `@` (die Domain selbst) | A | Server-IP |
| `www` | A | Server-IP |
| `n8n` | A | Server-IP |

Es kann bis zu einer Stunde dauern, bis das wirkt.

## 4. Auf den Server verbinden und Projekt hochladen

```bash
ssh root@SERVER-IP
```

Projekt auf den Server holen (das Repository ist privat). Einfachster Weg:
auf GitHub den Branch `claude/clever-ramanujan-5l6djc` wählen (oder vorher nach
`main` mergen) und über *Code → Download ZIP* herunterladen, dann

```bash
# auf deinem Rechner:
scp Automatisation.zip root@SERVER-IP:/opt/
# auf dem Server:
apt-get install -y unzip && cd /opt && unzip Automatisation.zip && mv Automatisation-* anfrageklar
```

## 5. Einrichtungs-Skript starten

```bash
cd /opt/anfrageklar
sudo bash deploy/setup.sh deine-domain.ch deine@email.ch
```

Das Skript (ca. 5 Minuten):

- aktualisiert das System und schaltet automatische Sicherheitsupdates ein
- installiert Docker aus der offiziellen Quelle
- öffnet in der Firewall nur SSH, HTTP und HTTPS
- erzeugt `deploy/.env` mit einem geheimen Schlüssel
- verbindet die Website mit n8n und erlaubt Anfragen nur von deiner Domain
- prüft die DNS-Einträge, startet Website + n8n mit HTTPS
- importiert den Workflow und richtet eine tägliche Sicherung ein

**Sichere danach `deploy/.env`** an einem zweiten Ort (Passwort-Manager):
`cat /opt/anfrageklar/deploy/.env`

## 6. n8n einrichten (im Browser)

1. `https://n8n.deine-domain.ch` öffnen und das **Owner-Konto** anlegen
   (starkes Passwort, ggf. Zwei-Faktor-Anmeldung in den Einstellungen aktivieren).
2. **Claude-API-Schlüssel**: auf console.anthropic.com ein Konto anlegen,
   Zahlungsmittel hinterlegen, ein **monatliches Ausgabenlimit** setzen
   (z. B. 20 USD zum Start; abgerechnet wird in USD), API-Schlüssel erstellen.
   In n8n: *Credentials → Add credential → Header Auth*
   - Name: `x-api-key`
   - Value: der API-Schlüssel
3. **E-Mail-Versand (SMTP)**: Zugangsdaten deines Mail-Postfachs
   (stehen beim Mail-Anbieter, meist „SMTP-Server, Port 465 oder 587“).
   In n8n: *Credentials → Add credential → SMTP*.
4. Workflow **„01 KI-Lead-Responder“** öffnen:
   - Node **„Claude analysiert“** → Credential `x-api-key` auswählen
   - Node **„Freigabe-Mail an Inhaber“** → SMTP-Credential auswählen,
     `From Email` auf deine Absenderadresse ändern
   - Node **„Eingabe pruefen“** → im Block `KONFIG` für deine eigene Website:
     `firmenname: 'Anfrageklar'`, `branche: 'KI-Automatisierung für KMU'`,
     `leistungen: …`, `inhaber_email: 'deine@email.ch'`
5. Oben rechts **Publish** (Veröffentlichen).

## 7. Testen

1. `https://deine-domain.ch` öffnen, Demo ausprobieren.
2. Formular ausfüllen und senden → „Anfrage gesendet“ erscheint.
3. Nach ca. 10–30 Sekunden kommt die Freigabe-Mail in dein Postfach.
4. In n8n unter *Executions* siehst du Fehlläufe (erfolgreiche werden aus
   Datenschutzgründen nicht gespeichert).

Klappt etwas nicht: siehe „Fehler beheben“ unten.

## Laufender Betrieb

| Aufgabe | Befehl (auf dem Server in `/opt/anfrageklar/deploy`) |
|---|---|
| Status ansehen | `docker compose ps` |
| Protokoll ansehen | `docker compose logs -f --tail 100` |
| n8n und Caddy aktualisieren (monatlich) | `docker compose pull && docker compose up -d` |
| Sicherung von Hand | `sudo ./backup.sh` |
| Sicherungen | liegen in `/root/backups` – regelmässig auf deinen Rechner kopieren: `scp root@SERVER-IP:/root/backups/* ./backups/` |
| Website ändern | Dateien in `/opt/anfrageklar/website` ersetzen – wirkt sofort |

## Fehler beheben

| Problem | Ursache / Lösung |
|---|---|
| Browser meldet Zertifikatsfehler | DNS zeigt noch nicht auf den Server. Warten, dann `docker compose restart caddy`. Protokoll: `docker compose logs caddy` |
| Formular: „keine Verbindung zum Server“ | n8n nicht erreichbar oder Domain in `deploy/config.js` falsch. `cat deploy/config.js` prüfen |
| Formular: Fehler 404 „webhook not registered“ | Workflow in n8n nicht veröffentlicht (Schritt 6.5) |
| Keine Freigabe-Mail | In n8n unter *Executions* den Fehlerlauf öffnen. Meist SMTP-Zugang oder Absenderadresse falsch |
| Betreff beginnt mit `[MANUELL]` | Claude-Aufruf fehlgeschlagen: API-Schlüssel, Guthaben oder Ausgabenlimit prüfen |

## Für Kundenprojekte

Für jeden Kunden entweder einen eigenen kleinen Server mit diesem Setup
(sauber getrennt, Kunde besitzt alles) oder einen weiteren Workflow in deinem
n8n mit eigenem Webhook-Pfad. Für den Start empfohlen: **eigener Server pro
Kunde** – einfacher für Datenschutz, Auftragsbearbeitungsvertrag und Ausstieg.
