# Automatisation

Gesichtsloses KI-Business für die Schweiz: ein KI-Posteingang für KMU
(Handwerk, Garagen, Hausverwaltungen), betrieben auf einem eigenen Server.
Recherche, Strategie, Produkt, Website, Verkauf und Betrieb in einem Repository.

| Ordner | Inhalt |
|---|---|
| `reports/` | Recherche-Bericht (Geschäftsmodelle, Tools, Recht, Budget) |
| `research_notes/` | Quellen-Notizen zum Bericht |
| `business/` | Businessplan, Finanzmodell, 90-Tage-Plan, Verkauf, Verträge, Partnerprogramm, Pipeline-Vorlage, Themenplan |
| `automation/` | Das Produkt: n8n-Workflows pro Kunde, Tests, Qualitätstest |
| `automation/kunden/` | Ein Ordner pro Kunde (nur `beispiel/` ist versioniert) |
| `website/` | Landingpage mit Demo und Anfrageformular |
| `deploy/` | Server einrichten und absichern (`setup.sh`, `ssh_absichern.sh`), Kunden verwalten und KI-Postfächer aufräumen (`kunde.py`), Sicherung |
| `.claude/skills/` | Skills für Claude Code: `neuer-kunde`, `inhalt`, `wochenreview` |

Einstieg:

- Server live bringen: `deploy/ANLEITUNG.md`
- Kunden einrichten: `automation/kunden/README.md`
- Wie das Produkt funktioniert: `automation/README.md`
- Geschäft, Verkauf und Verträge: `business/README.md`
- Recht und Steuern Schweiz: `business/schweiz-checkliste.md`

> **Datenschutz:** Echte Kundenordner und die Verkaufs-Pipeline sind per
> `.gitignore` ausgeschlossen. Trotzdem das Repository auf GitHub auf **privat**
> stellen: Es enthält dein ganzes Geschäftsmodell.
