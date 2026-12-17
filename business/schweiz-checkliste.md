# Checkliste Schweiz: Start als Selbständige/r mit KI-Automatisierung

Stand Dezember 2026. Quellen und Belege: `research_notes/Faceless KI Business Automatisierung/schweiz_recht_steuern.md`.
**Keine Rechts- oder Steuerberatung**: Status und Steuern vor dem Start mit einer Treuhänderin/einem Treuhänder klären (oft 1–2 Stunden, gut investiert).

## Vor dem ersten Auftrag

- [ ] **Arbeitsvertrag prüfen** (falls angestellt): Bewilligungspflicht für Nebenbeschäftigung? Treuepflicht (OR 321a): Arbeitgeber nicht konkurrenzieren. Nichts mit Firmenlaptop/-zeit bauen (OR 332: Arbeitsergebnisse gehören sonst dem Arbeitgeber).
- [ ] **AHV-Anmeldung als Selbständigerwerbende/r** bei der Ausgleichskasse des Wohnkantons (Formular 318.747 oder online). Sie entscheidet über den Status; braucht Belege, dass die Tätigkeit läuft (z. B. Offerte, erste Rechnung, Website). Mehrere Auftraggeber stärken den Selbständigen-Status.
  - Nebenerwerb bis **CHF 2'500/Jahr**: Beiträge nur auf Wunsch.
  - Darüber: sinkende Skala, Mindestbeitrag CHF 530 (2027: CHF 541), voll 10 % ab CHF 60'500. Wer angestellt ist und nebenbei < CHF 10'100 verdient, kann den tiefsten Satz (5,371 %) statt Mindestbeitrag verlangen.
  - Rückstellung bilden: grob 10 % des Gewinns für AHV, dazu Einkommenssteuer.
- [ ] **Handelsregister**: erst Pflicht ab CHF 100'000 Umsatz/Jahr. Freiwillig möglich (CHF 80). Öffentlich wird Name, Heimatort, Wohngemeinde (nicht die Strasse). c/o-Domizil erlaubt.
- [ ] **MWST**: erst Pflicht ab CHF 100'000 Umsatz/Jahr (Inland + Ausland zusammen). Bis dahin keine MWST auf Rechnungen. Claude API, n8n, Hosting lösen bei Nicht-Registrierten keine Bezugsteuer aus (elektronische Dienstleistungen ausgenommen).
- [ ] **Geschäftskonto** (getrennt vom Privatkonto), **QR-Rechnung** als Rechnungsformat.
- [ ] **Buchhaltung**: einfache Einnahmen-/Ausgabenrechnung genügt (< CHF 500'000 Umsatz). Belege 10 Jahre aufbewahren.
- [ ] **Säule 3a**: Als Selbständige/r ohne Pensionskasse bis 20 % des Nettoeinkommens (max. CHF 36'288 2026) abziehbar.

## Website und Formular

- [ ] **Impressum** (UWG Art. 3 Abs. 1 lit. s): Name, echte Postadresse, E-Mail. Ein Postfach genügt in der Regel nicht. Ohne Privatadresse: Geschäfts-/Domiziladresse (z. B. Coworking mit Domizilvertrag). Ganz anonym geht es nicht.
- [ ] **Datenschutzerklärung** nach DSG Art. 19 (Vorlage: `website/datenschutz.html`): Zweck, Empfänger, Übermittlung in die USA (Anthropic) mit Garantie (Standardvertragsklauseln + Swiss Addendum).
- [ ] **Datenverarbeitungsvertrag** mit Anthropic (gilt über deren Commercial Terms/DPA) und mit dem Hoster; mit jedem Kunden einen **Auftragsbearbeitungsvertrag** (DSG Art. 9).
- [ ] Hosting in der Schweiz wählen (Website und n8n).
- [ ] Keine Tracking-Cookies (die Seite hat keine) – dann entfällt das Cookie-Thema.

## Kundengewinnung – erlaubt und nicht erlaubt

| Weg | Schweiz | Deutschland |
|---|---|---|
| Massen-E-Mail ohne Einwilligung | ❌ unlauter (UWG lit. o), auch B2B | ❌ unzulässig (§ 7 UWG) |
| Einzelne, individuell geschriebene E-Mail | ⚠️ Grauzone | ❌ |
| Kaltanruf | ⚠️ nur Nummern im Verzeichnis **ohne Stern**, mit angezeigter Nummer | ⚠️ riskant |
| Website, Demo-Video, Marktplätze, Empfehlungen, Partner | ✅ | ✅ |
| Gewerbeverband, Branchenanlässe, Netzwerk | ✅ | ✅ |

## Besondere Kundengruppen

- **Arzt-, Zahnarzt-, Therapiepraxen**: Berufsgeheimnis (StGB 321). Patientendaten nicht ohne Abklärung über eine US-KI schicken. **Zum Start meiden** – lieber Handwerk, Garagen, Hausverwaltungen und andere lokale Dienstleister.
- **Kunden in Deutschland/Österreich**: zusätzlich DSGVO (aktives Angebot), ggf. EU-Vertreter (Art. 27), AV-Vertrag nach Art. 28, EU AI Act Art. 50 bei Chatbots. Rechnung ohne MWST mit Vermerk «Steuerschuldnerschaft des Leistungsempfängers», USt-IdNr. des Kunden speichern. **Empfehlung: zuerst nur Schweiz.**

## KI-Regeln

- Schweiz: noch kein KI-Gesetz (Bundesrat: sektorielle Regulierung, KI-Konvention des Europarats unterzeichnet, Vernehmlassung ca. 2027). EDÖB erwartet: Chatbots als Maschine erkennbar.
- Der Lead-Responder ist unkritisch: Der Inhaber prüft und sendet selbst.
