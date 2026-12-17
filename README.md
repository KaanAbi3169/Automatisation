# Automatisation

Gesichtsloses KI-Business für die Schweiz: ein KI-Posteingang für KMU
(Handwerk, Garagen, Hausverwaltungen), betrieben auf einem eigenen Server.
Recherche, Strategie, Produkt, Website, Verkauf und Betrieb in einem Repository.

| Ordner | Inhalt |
|---|---|
| `reports/` | Recherche-Bericht (Geschäftsmodelle, Tools, Recht, Budget) |
| `research_notes/` | Quellen-Notizen zum Bericht |
| `business/` | Angebot, 90-Tage-Plan, Checkliste Schweiz |
| `automation/` | Das Produkt: n8n-Workflows pro Kunde, Tests, Qualitätstest |
| `automation/kunden/` | Ein Ordner pro Kunde (nur `beispiel/` ist versioniert) |
| `website/` | Landingpage mit Demo und Anfrageformular |
| `deploy/` | Server einrichten (`setup.sh`), Kunden verwalten (`kunde.py`), Sicherung |

Einstieg:

- Server live bringen: `deploy/ANLEITUNG.md`
- Kunden einrichten: `automation/kunden/README.md`
- Wie das Produkt funktioniert: `automation/README.md`
- Recht und Steuern Schweiz: `business/schweiz-checkliste.md`

> **Datenschutz:** Echte Kundenordner und die Verkaufs-Pipeline sind per
> `.gitignore` ausgeschlossen. Trotzdem das Repository auf GitHub auf **privat**
> stellen: Es enthält dein ganzes Geschäftsmodell.
