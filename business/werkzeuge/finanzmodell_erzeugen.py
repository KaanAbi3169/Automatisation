"""Erzeugt business/finanzmodell.xlsx: Annahmen, 24-Monats-Rechnung in drei Szenarien,
Übersicht mit Diagramm, Kundenwert und Kundennutzen-Rechner. Alle Ergebnisse sind Formeln.

Zahlen ändert man direkt in Excel (Blatt Annahmen, blaue Zellen). Dieses Skript braucht es
nur, wenn sich der Aufbau ändern soll (neue Zeilen, neue Blätter). Es überschreibt die Datei.

    python3 business/werkzeuge/finanzmodell_erzeugen.py business/finanzmodell.xlsx

Danach in Excel oder LibreOffice öffnen und speichern, damit die Werte berechnet sind.
"""
import sys
from openpyxl import Workbook
from openpyxl.chart import LineChart, Reference
from openpyxl.comments import Comment
from openpyxl.styles import Alignment, Border, Font, PatternFill, Side
from openpyxl.cell.cell import MergedCell
from openpyxl.utils import get_column_letter

ZIEL = sys.argv[1]

BLAU = "0000FF"
GRUEN = "008000"
SCHRIFT = "Arial"
GELB = PatternFill("solid", fgColor="FFFF00")
GRAU = PatternFill("solid", fgColor="EEF2F6")
LINIE = Border(bottom=Side(style="thin", color="9AA5B1"))

CHF = '#,##0;(#,##0);"-"'
CHF2 = '#,##0.00;(#,##0.00);"-"'
CHF3 = '0.000'
ANZ1 = '#,##0.0;(#,##0.0);"-"'
GANZ = '#,##0;(#,##0);"-"'
PROZ = '0.0%;(0.0%);"-"'
STD = '#,##0.0;(#,##0.0);"-"'
MAL = '0.0"x"'

wb = Workbook()


def zelle(ws, ref, wert, *, fmt=None, farbe=None, fett=False, fuellung=None, kursiv=False, groesse=10,
          umbruch=False, kommentar=None):
    c = ws[ref]
    c.value = wert
    c.font = Font(name=SCHRIFT, size=groesse, bold=fett, italic=kursiv, color=farbe)
    if fmt:
        c.number_format = fmt
    if fuellung:
        c.fill = fuellung
    if umbruch:
        c.alignment = Alignment(wrap_text=True, vertical="top")
    if kommentar:
        c.comment = Comment(kommentar, "Finanzmodell")
    return c


def titel(ws, text, unter=None):
    zelle(ws, "A1", text, fett=True, groesse=14)
    if unter:
        zelle(ws, "A2", unter, kursiv=True, farbe="5B6B7C")


# ------------------------------------------------------------------ Annahmen
an = wb.active
an.title = "Annahmen"
titel(an, "Annahmen", "Blau = Eingabe (ändern erlaubt). Gelb = wichtigste Annahmen. Schwarz = Formel (nicht überschreiben).")
an.column_dimensions["A"].width = 48
for col in "BCD":
    an.column_dimensions[col].width = 14
an.column_dimensions["E"].width = 22
an.column_dimensions["F"].width = 80

A = {}  # Name -> Zeile


def kopf(zeile, text, spalten=None):
    zelle(an, f"A{zeile}", text, fett=True, fuellung=GRAU)
    for col in "BCDEF":
        an[f"{col}{zeile}"].fill = GRAU
    if spalten:
        for col, t in zip("BCD", spalten):
            zelle(an, f"{col}{zeile}", t, fett=True, fuellung=GRAU)
            an[f"{col}{zeile}"].alignment = Alignment(horizontal="right")


def eingabe(zeile, name, text, wert, einheit, fmt, quelle, wichtig=False):
    A[name] = zeile
    zelle(an, f"A{zeile}", text)
    zelle(an, f"B{zeile}", wert, fmt=fmt, farbe=BLAU, fuellung=GELB if wichtig else None)
    zelle(an, f"E{zeile}", einheit, farbe="5B6B7C")
    zelle(an, f"F{zeile}", quelle, farbe="5B6B7C")


def szenario(zeile, name, text, werte, einheit, fmt, quelle, wichtig=True):
    A[name] = zeile
    zelle(an, f"A{zeile}", text)
    for col, w in zip("BCD", werte):
        zelle(an, f"{col}{zeile}", w, fmt=fmt, farbe=BLAU, fuellung=GELB if wichtig else None)
    zelle(an, f"E{zeile}", einheit, farbe="5B6B7C")
    zelle(an, f"F{zeile}", quelle, farbe="5B6B7C")


kopf(4, "Preise")
eingabe(5, "einr", "Einrichtung, Standardpreis", 890, "CHF einmalig", CHF, "Website und business/angebot.md", True)
eingabe(6, "einr_pilot", "Einrichtung, Pilotpreis", 490, "CHF einmalig", CHF, "Angebot für die ersten Kunden gegen Referenz (business/strategie.md)")
eingabe(7, "piloten", "Anzahl Pilotkunden", 3, "Kunden", GANZ, "Danach gilt der Standardpreis")
eingabe(8, "betrieb", "Betrieb pro Monat", 119, "CHF pro Monat", CHF, "Website: inkl. KI-Nutzung bis 300 Anfragen", True)
eingabe(9, "inkl", "Inklusive Anfragen pro Monat", 300, "Anfragen", GANZ, "Website")
eingabe(10, "mehr_preis", "Preis pro Mehranfrage", 0.10, "CHF", CHF2, "Website: CHF 0.10 pro weitere Anfrage; Spam und Werbung zählen nicht")
eingabe(11, "erw_preis", "Erweiterung (z. B. Belege, Bewertungen)", 490, "CHF einmalig", CHF, "Website: ab CHF 490")

kopf(13, "KI-Kosten")
eingabe(14, "tok_ein", "Tokens Eingabe pro Anfrage", 3000, "Tokens", GANZ, "Schätzung: Anweisung, Firmenwissen, Anfrage. Gemessener Wert steht im Qualitätstest-Bericht")
eingabe(15, "tok_aus", "Tokens Ausgabe pro Anfrage (inkl. Denken)", 1500, "Tokens", GANZ, "Schätzung: Einordnung und Entwurf (max. 165 Wörter)")
eingabe(16, "usd_ein", "Preis Eingabe claude-opus-5-5", 4, "USD pro Mio. Tokens", CHF2, "Anthropic-Preisliste (Stand November 2026)")
eingabe(17, "usd_aus", "Preis Ausgabe claude-opus-5-5", 20, "USD pro Mio. Tokens", CHF2, "Anthropic-Preisliste (Stand November 2026)")
eingabe(18, "kurs", "Wechselkurs", 0.80, "CHF pro USD", CHF2, "Annahme, aktuellen Kurs einsetzen")
A["ki"] = 19
zelle(an, "A19", "KI-Kosten pro Anfrage")
zelle(an, "B19", f"=(B{A['tok_ein']}*B{A['usd_ein']}+B{A['tok_aus']}*B{A['usd_aus']})/1000000*B{A['kurs']}", fmt=CHF3)
zelle(an, "E19", "CHF", farbe="5B6B7C")
zelle(an, "F19", "Formel. Sobald gemessen: durch den Wert aus der [ABRECHNUNG]-Mail ersetzen (KI-Kosten pro Anfrage)", farbe="5B6B7C")

kopf(21, "Betriebskosten")
eingabe(22, "server", "Server, Grundkosten", 15, "CHF pro Monat", CHF, "VPS mit 2 GB in der Schweiz; Offerte des Anbieters einsetzen")
eingabe(23, "server_10", "Server, zusätzlich je 10 Kunden", 10, "CHF pro Monat", CHF, "Grösserer Server ab ca. 10 Kunden (deploy/ANLEITUNG.md)")
eingabe(24, "domain", "Domain, Mail, Uptime-Dienst", 10, "CHF pro Monat", CHF, "Annahme")
eingabe(25, "postfach", "KI-Postfach pro Kunde mit E-Mail-Kanal", 2, "CHF pro Monat", CHF2, "Annahme; je nach Mail-Anbieter")
eingabe(26, "anteil_mail", "Anteil Kunden mit E-Mail-Kanal", 0.5, "der Kunden", PROZ, "Annahme")
eingabe(27, "werkzeuge", "Werkzeuge (Claude-Abo, Buchhaltung)", 40, "CHF pro Monat", CHF, "Annahme")
eingabe(28, "haftpflicht", "Berufshaftpflicht", 45, "CHF pro Monat", CHF, "Annahme; Offerte einholen")
eingabe(29, "treuhand", "Treuhand und Steuererklärung", 50, "CHF pro Monat", CHF, "Annahme")
eingabe(30, "marketing", "Marketing fix (Verband, Anlässe, Briefe)", 80, "CHF pro Monat", CHF, "Annahme")
eingabe(31, "provision", "Provision pro Kunde über einen Partner", 150, "CHF einmalig", CHF, "Partnerprogramm (business/verkauf/partnerprogramm.md)")
eingabe(32, "start", "Startkosten (einmalig in Monat 1)", 1500, "CHF", CHF, "Annahme: Treuhand-Erstberatung, rechtliche Prüfung der Vorlagen, optional Markeneintrag")

kopf(34, "Zeitaufwand")
eingabe(35, "h_einr", "Einrichtung pro Neukunde", 6, "Stunden", STD, "Annahme: Fragebogen, Konfiguration, Qualitätstest, Live-Gang")
eingabe(36, "h_betr", "Betreuung pro Kunde und Monat", 0.5, "Stunden", STD, "Annahme: Fragen, kleine Anpassungen, Bericht ansehen")
eingabe(37, "h_gespr", "Erstgespräch inkl. Vorbereitung und Nachfassen", 1.5, "Stunden", STD, "Annahme")
eingabe(38, "h_mark", "Marketing pro Monat (fix)", 8, "Stunden", STD, "Annahme: Inhalte, Briefe, Partnerpflege")
eingabe(39, "h_ops", "Betrieb pro Monat (Updates, Sicherungen)", 2, "Stunden", STD, "deploy/ANLEITUNG.md, Abschnitt Aktualisieren")
eingabe(40, "h_erw", "Erweiterung umsetzen", 5, "Stunden", STD, "Annahme")

kopf(42, "Abgaben (vereinfacht)")
eingabe(43, "ahv", "AHV-Rückstellung", 0.10, "vom Gewinn", PROZ, "Selbständige: sinkende Skala bis 10 % (business/schweiz-checkliste.md). Einkommenssteuer nicht berücksichtigt")
eingabe(44, "mwst", "MWST-Schwelle", 100000, "CHF Umsatz pro Jahr", CHF, "MWST-Pflicht ab CHF 100'000 Umsatz (business/schweiz-checkliste.md)")

kopf(46, "Szenarien", ["Konservativ", "Basis", "Optimistisch"])
szenario(47, "g1", "Erstgespräche pro Monat, Monate 1–3", [2, 4, 6], "Gespräche", ANZ1, "Annahme. Nach 3 Monaten mit eigenen Zahlen aus der Pipeline ersetzen")
szenario(48, "g2", "Erstgespräche pro Monat, Monate 4–12", [3, 6, 10], "Gespräche", ANZ1, "Annahme: Partner und Empfehlungen kommen dazu")
szenario(49, "g3", "Erstgespräche pro Monat, Monate 13–24", [4, 8, 12], "Gespräche", ANZ1, "Annahme")
szenario(50, "quote", "Abschlussquote (Erstgespräch → Kunde)", [0.15, 0.25, 0.35], "", PROZ, "Annahme. Erstgespräch = qualifiziertes Gespräch mit Demo, kein Erstkontakt")
szenario(51, "churn", "Kündigungsrate pro Monat", [0.03, 0.02, 0.015], "", PROZ, "Annahme. 2 % pro Monat = Ø Kundendauer 50 Monate")
szenario(52, "anfragen", "Ø Anfragen pro Kunde und Monat", [40, 60, 90], "Anfragen", GANZ, "Annahme. Echte Werte liefert der Monatsbericht")
szenario(53, "erw", "Anteil Kunden mit Erweiterung pro Jahr", [0.10, 0.20, 0.30], "", PROZ, "Annahme")
szenario(54, "partner", "Anteil Neukunden über Partner", [0.20, 0.30, 0.40], "", PROZ, "Annahme. Auslöser für Provisionen")

SZ = {"Konservativ": "B", "Basis": "C", "Optimistisch": "D"}


def ref(name, spalte="B"):
    return f"Annahmen!${spalte}${A[name]}"


# ------------------------------------------------------------------ Monate
mo = wb.create_sheet("Monate")
titel(mo, "Monatsrechnung über 24 Monate", "Erwartungswerte: Kundenzahlen mit Kommastellen sind Durchschnitte, keine halben Kunden.")
mo.column_dimensions["A"].width = 46
MONATE = 24
SP = [get_column_letter(2 + i) for i in range(MONATE)]  # B..Y
for s in SP:
    mo.column_dimensions[s].width = 9.5
mo.freeze_panes = "B4"

ZEILEN = [
    ("monat", "Monat", GANZ),
    ("gespr", "Erstgespräche", ANZ1),
    ("neu", "Neukunden", ANZ1),
    ("anfang", "Kunden am Monatsanfang", ANZ1),
    ("kuend", "Kündigungen", ANZ1),
    ("ende", "Kunden am Monatsende", ANZ1),
    ("kum_neu", "Neukunden kumuliert", ANZ1),
    ("pilot", "davon zum Pilotpreis", ANZ1),
    ("u_einr", "Umsatz Einrichtung (CHF)", CHF),
    ("u_betr", "Umsatz Betrieb (CHF)", CHF),
    ("u_mehr", "Umsatz Mehranfragen (CHF)", CHF),
    ("u_erw", "Umsatz Erweiterungen (CHF)", CHF),
    ("umsatz", "Umsatz total (CHF)", CHF),
    ("k_ki", "KI-Kosten (CHF)", CHF),
    ("k_post", "KI-Postfächer (CHF)", CHF),
    ("k_server", "Server (CHF)", CHF),
    ("k_fix", "Übrige Fixkosten (CHF)", CHF),
    ("k_prov", "Partnerprovisionen (CHF)", CHF),
    ("k_start", "Startkosten (CHF)", CHF),
    ("kosten", "Kosten total (CHF)", CHF),
    ("erg", "Ergebnis vor AHV und Steuern (CHF)", CHF),
    ("ahv", "AHV-Rückstellung (CHF)", CHF),
    ("erg_n", "Ergebnis nach AHV (CHF)", CHF),
    ("kum", "Ergebnis kumuliert, nach AHV (CHF)", CHF),
    ("mrr", "Wiederkehrender Umsatz am Monatsende (CHF)", CHF),
    ("std", "Arbeitsstunden", STD),
    ("pro_std", "Ergebnis pro Stunde vor AHV (CHF)", CHF),
    ("u12", "Umsatz der letzten 12 Monate (CHF)", CHF),
    ("mwst", "MWST-Hinweis", None),
    ("h_be", "Hilfszeile: Monat, wenn kumuliert ≥ 0", GANZ),
    ("h_mwst", "Hilfszeile: Monat, wenn MWST-Schwelle erreicht", GANZ),
]
FETT = {"umsatz", "kosten", "erg", "kum", "ende", "mrr"}

BLOCK = {}
r0 = 4
for name_sz, s in SZ.items():
    R = {key: r0 + 1 + i for i, (key, _, _) in enumerate(ZEILEN)}
    BLOCK[name_sz] = R
    zelle(mo, f"A{r0}", f"Szenario {name_sz}", fett=True, groesse=12, fuellung=GRAU)
    for col in SP:
        mo[f"{col}{r0}"].fill = GRAU
    for key, text, fmt in ZEILEN:
        r = R[key]
        zelle(mo, f"A{r}", text, fett=key in FETT, kursiv=key.startswith("h_"), farbe="5B6B7C" if key.startswith("h_") else None)
        for i, c in enumerate(SP):
            m = i + 1
            p = SP[i - 1] if i > 0 else None
            M = f"{c}${R['monat']}"
            if key == "monat":
                f = m
            elif key == "gespr":
                f = f"=IF({M}<=3,{ref('g1', s)},IF({M}<=12,{ref('g2', s)},{ref('g3', s)}))"
            elif key == "neu":
                f = f"={c}{R['gespr']}*{ref('quote', s)}"
            elif key == "anfang":
                f = "=0" if m == 1 else f"={p}{R['ende']}"
            elif key == "kuend":
                f = f"={c}{R['anfang']}*{ref('churn', s)}"
            elif key == "ende":
                f = f"={c}{R['anfang']}+{c}{R['neu']}-{c}{R['kuend']}"
            elif key == "kum_neu":
                f = f"={c}{R['neu']}" if m == 1 else f"={p}{R['kum_neu']}+{c}{R['neu']}"
            elif key == "pilot":
                f = (f"=MIN({c}{R['neu']},{ref('piloten')})" if m == 1
                     else f"=MIN({c}{R['neu']},MAX(0,{ref('piloten')}-{p}{R['kum_neu']}))")
            elif key == "u_einr":
                f = f"={c}{R['pilot']}*{ref('einr_pilot')}+({c}{R['neu']}-{c}{R['pilot']})*{ref('einr')}"
            elif key == "u_betr":
                f = f"={c}{R['anfang']}*{ref('betrieb')}"
            elif key == "u_mehr":
                f = f"={c}{R['anfang']}*MAX(0,{ref('anfragen', s)}-{ref('inkl')})*{ref('mehr_preis')}"
            elif key == "u_erw":
                f = f"={c}{R['anfang']}*{ref('erw', s)}/12*{ref('erw_preis')}"
            elif key == "umsatz":
                f = f"=SUM({c}{R['u_einr']}:{c}{R['u_erw']})"
            elif key == "k_ki":
                f = f"={c}{R['anfang']}*{ref('anfragen', s)}*{ref('ki')}"
            elif key == "k_post":
                f = f"={c}{R['anfang']}*{ref('anteil_mail')}*{ref('postfach')}"
            elif key == "k_server":
                f = f"={ref('server')}+INT({c}{R['ende']}/10)*{ref('server_10')}"
            elif key == "k_fix":
                f = f"={ref('domain')}+{ref('werkzeuge')}+{ref('haftpflicht')}+{ref('treuhand')}+{ref('marketing')}"
            elif key == "k_prov":
                f = f"={c}{R['neu']}*{ref('partner', s)}*{ref('provision')}"
            elif key == "k_start":
                f = f"=IF({M}=1,{ref('start')},0)"
            elif key == "kosten":
                f = f"=SUM({c}{R['k_ki']}:{c}{R['k_start']})"
            elif key == "erg":
                f = f"={c}{R['umsatz']}-{c}{R['kosten']}"
            elif key == "ahv":
                f = f"=MAX(0,{c}{R['erg']})*{ref('ahv')}"
            elif key == "erg_n":
                f = f"={c}{R['erg']}-{c}{R['ahv']}"
            elif key == "kum":
                f = f"={c}{R['erg_n']}" if m == 1 else f"={p}{R['kum']}+{c}{R['erg_n']}"
            elif key == "mrr":
                f = f"={c}{R['ende']}*{ref('betrieb')}"
            elif key == "std":
                f = (f"={c}{R['neu']}*{ref('h_einr')}+{c}{R['anfang']}*{ref('h_betr')}"
                     f"+{c}{R['gespr']}*{ref('h_gespr')}+{ref('h_mark')}+{ref('h_ops')}"
                     f"+{c}{R['anfang']}*{ref('erw', s)}/12*{ref('h_erw')}")
            elif key == "pro_std":
                f = f"=IF({c}{R['std']}>0,{c}{R['erg']}/{c}{R['std']},0)"
            elif key == "u12":
                start = SP[max(0, i - 11)]
                f = f"=SUM({start}{R['umsatz']}:{c}{R['umsatz']})"
            elif key == "mwst":
                f = f'=IF({c}{R["u12"]}>={ref("mwst")},"prüfen","")'
            elif key == "h_be":
                f = f"=IF({c}{R['kum']}>=0,{M},999)"
            elif key == "h_mwst":
                f = f"=IF({c}{R['u12']}>={ref('mwst')},{M},999)"
            gruen = isinstance(f, str) and "Annahmen!" in f and key in {"k_fix", "k_start"}
            zelle(mo, f"{c}{r}", f, fmt=fmt, fett=key in FETT or key == "monat",
                  farbe=GRUEN if gruen else ("5B6B7C" if key.startswith("h_") else None))
        if key in {"umsatz", "kosten", "kum"}:
            for c in ["A", *SP]:
                mo[f"{c}{r}"].border = LINIE
    r0 = R[ZEILEN[-1][0]] + 3

# ------------------------------------------------------------------ Kundenwert
kw = wb.create_sheet("Kundenwert")
titel(kw, "Kundenwert pro Kunde", "Pro Kunde und Monat, nach Szenario. Alle Werte sind Formeln aus dem Blatt Annahmen.")
kw.column_dimensions["A"].width = 52
for col in "BCD":
    kw.column_dimensions[col].width = 15
kw.column_dimensions["E"].width = 60
for col, t in zip("ABCDE", ["Kennzahl", "Konservativ", "Basis", "Optimistisch", "Erklärung"]):
    zelle(kw, f"{col}4", t, fett=True, fuellung=GRAU)
    if col in "BCD":
        kw[f"{col}4"].alignment = Alignment(horizontal="right")
KW = {}
KW_ZEILEN = [
    ("umsatz", "Umsatz pro Kunde und Monat (CHF)", CHF2,
     lambda s: f"={ref('betrieb')}+MAX(0,{ref('anfragen', s)}-{ref('inkl')})*{ref('mehr_preis')}+{ref('erw', s)}/12*{ref('erw_preis')}",
     "Betrieb + Mehranfragen + anteilige Erweiterungen"),
    ("ki", "KI-Kosten pro Kunde und Monat (CHF)", CHF2, lambda s: f"={ref('anfragen', s)}*{ref('ki')}", "Ø Anfragen × KI-Kosten pro Anfrage"),
    ("post", "KI-Postfach pro Kunde und Monat, Durchschnitt (CHF)", CHF2, lambda s: f"={ref('anteil_mail')}*{ref('postfach')}", ""),
    ("db", "Deckungsbeitrag pro Kunde und Monat (CHF)", CHF2, lambda s: "={c}{umsatz}-{c}{ki}-{c}{post}", "Vor Fixkosten und Arbeitszeit"),
    ("marge", "Bruttomarge", PROZ, lambda s: "=IF({c}{umsatz}>0,{c}{db}/{c}{umsatz},0)", ""),
    ("dauer", "Erwartete Kundendauer (Monate)", STD, lambda s: f"=IF({ref('churn', s)}>0,1/{ref('churn', s)},0)", "1 / Kündigungsrate"),
    ("ltv", "Kundenwert über die Dauer (CHF)", CHF,
     lambda s: f"={{c}}{{db}}*{{c}}{{dauer}}+{ref('einr')}-{ref('partner', s)}*{ref('provision')}",
     "Deckungsbeitrag × Dauer + Einrichtung − erwartete Partnerprovision"),
    ("akq", "Akquisezeit pro Neukunde, nur Erstgespräche (Stunden)", STD,
     lambda s: f"=IF({ref('quote', s)}>0,{ref('h_gespr')}/{ref('quote', s)},0)", "Stunden pro Erstgespräch / Abschlussquote"),
    ("zeit", "Arbeitszeit über die Kundendauer (Stunden)", STD,
     lambda s: f"={{c}}{{akq}}+{ref('h_einr')}+{ref('h_betr')}*{{c}}{{dauer}}", "Akquise + Einrichtung + Betreuung"),
    ("pro_h", "Kundenwert pro Arbeitsstunde (CHF)", CHF, lambda s: "=IF({c}{zeit}>0,{c}{ltv}/{c}{zeit},0)", "Ohne Fixkosten und fixe Marketingzeit"),
]
for i, (key, *_rest) in enumerate(KW_ZEILEN):
    KW[key] = 5 + i
for key, text, fmt, formel, erkl in KW_ZEILEN:
    r = KW[key]
    zelle(kw, f"A{r}", text, fett=key in {"db", "ltv", "pro_h"})
    zelle(kw, f"E{r}", erkl, farbe="5B6B7C")
    for s in "BCD":
        f = formel(s).replace("{c}", s)
        for k2, r2 in KW.items():
            f = f.replace("{" + k2 + "}", str(r2))
        zelle(kw, f"{s}{r}", f, fmt=fmt, fett=key in {"db", "ltv", "pro_h"})

# ------------------------------------------------------------------ Übersicht
ub = wb.create_sheet("Übersicht", 0)
titel(ub, "Übersicht: drei Szenarien über 24 Monate",
      "Szenarien sind Rechnungen mit Annahmen, keine Prognose und kein Versprechen. Annahmen im Blatt Annahmen ändern.")
ub.column_dimensions["A"].width = 56
for col in "BCD":
    ub.column_dimensions[col].width = 18
ub.column_dimensions["E"].width = 44
for col, t in zip("ABCDE", ["Kennzahl", "Konservativ", "Basis", "Optimistisch", "Hinweis"]):
    zelle(ub, f"{col}4", t, fett=True, fuellung=GRAU)
    if col in "BCD":
        ub[f"{col}4"].alignment = Alignment(horizontal="right")

J1 = (SP[0], SP[11])
J2 = (SP[12], SP[23])
UB_ZEILEN = [
    ("Kunden nach 12 Monaten", ANZ1, lambda R: f"=Monate!{SP[11]}{R['ende']}", "Erwartungswert"),
    ("Kunden nach 24 Monaten", ANZ1, lambda R: f"=Monate!{SP[23]}{R['ende']}", ""),
    ("Wiederkehrender Umsatz pro Monat nach 12 Monaten (CHF)", CHF, lambda R: f"=Monate!{SP[11]}{R['mrr']}", "Kunden × Betriebspreis"),
    ("Wiederkehrender Umsatz pro Monat nach 24 Monaten (CHF)", CHF, lambda R: f"=Monate!{SP[23]}{R['mrr']}", ""),
    ("Umsatz Jahr 1 (CHF)", CHF, lambda R: f"=SUM(Monate!{J1[0]}{R['umsatz']}:{J1[1]}{R['umsatz']})", ""),
    ("Umsatz Jahr 2 (CHF)", CHF, lambda R: f"=SUM(Monate!{J2[0]}{R['umsatz']}:{J2[1]}{R['umsatz']})", ""),
    ("Kosten Jahr 1 (CHF)", CHF, lambda R: f"=SUM(Monate!{J1[0]}{R['kosten']}:{J1[1]}{R['kosten']})", "inkl. Startkosten"),
    ("Kosten Jahr 2 (CHF)", CHF, lambda R: f"=SUM(Monate!{J2[0]}{R['kosten']}:{J2[1]}{R['kosten']})", ""),
    ("Ergebnis vor AHV und Steuern, Jahr 1 (CHF)", CHF, lambda R: f"=SUM(Monate!{J1[0]}{R['erg']}:{J1[1]}{R['erg']})", ""),
    ("Ergebnis vor AHV und Steuern, Jahr 2 (CHF)", CHF, lambda R: f"=SUM(Monate!{J2[0]}{R['erg']}:{J2[1]}{R['erg']})", ""),
    ("Ergebnis nach AHV, Jahr 2 (CHF)", CHF, lambda R: f"=SUM(Monate!{J2[0]}{R['erg_n']}:{J2[1]}{R['erg_n']})", "vor Einkommenssteuer"),
    ("Arbeitsstunden Jahr 1", STD, lambda R: f"=SUM(Monate!{J1[0]}{R['std']}:{J1[1]}{R['std']})", ""),
    ("Arbeitsstunden Jahr 2", STD, lambda R: f"=SUM(Monate!{J2[0]}{R['std']}:{J2[1]}{R['std']})", ""),
    ("Stunden pro Woche im Jahr 2", STD, lambda R: f"=SUM(Monate!{J2[0]}{R['std']}:{J2[1]}{R['std']})/52", "Nebenerwerb: Wochenbudget prüfen"),
    ("Ergebnis pro Stunde, Jahr 1 (CHF)", CHF, None, "vor AHV"),
    ("Ergebnis pro Stunde, Jahr 2 (CHF)", CHF, None, "vor AHV"),
    ("Kumuliert im Plus ab", None,
     lambda R: f'=IF(MIN(Monate!{SP[0]}{R["h_be"]}:{SP[23]}{R["h_be"]})=999,"nicht in 24 Monaten","Monat "&MIN(Monate!{SP[0]}{R["h_be"]}:{SP[23]}{R["h_be"]}))',
     "Monat, in dem das kumulierte Ergebnis nach AHV erstmals ≥ 0 ist"),
    ("Grösster kumulierter Verlust (CHF)", CHF, lambda R: f"=MIN(0,MIN(Monate!{SP[0]}{R['kum']}:{SP[23]}{R['kum']}))", "So viel Reserve braucht der Start"),
    ("MWST-Schwelle erreicht", None,
     lambda R: f'=IF(MIN(Monate!{SP[0]}{R["h_mwst"]}:{SP[23]}{R["h_mwst"]})=999,"nicht in 24 Monaten","Monat "&MIN(Monate!{SP[0]}{R["h_mwst"]}:{SP[23]}{R["h_mwst"]}))',
     "Umsatz der letzten 12 Monate ≥ Schwelle: Treuhand fragen"),
]
UB = {}
for i, (text, fmt, formel, hinweis) in enumerate(UB_ZEILEN):
    r = 5 + i
    UB[text] = r
    zelle(ub, f"A{r}", text)
    zelle(ub, f"E{r}", hinweis, farbe="5B6B7C")
    for name_sz, s in SZ.items():
        R = BLOCK[name_sz]
        if formel is None:
            jahr = "1" if "Jahr 1" in text else "2"
            erg = UB[f"Ergebnis vor AHV und Steuern, Jahr {jahr} (CHF)"]
            std = UB[f"Arbeitsstunden Jahr {jahr}"]
            f = f"=IF({s}{std}>0,{s}{erg}/{s}{std},0)"
            farbe = None
        else:
            f = formel(R)
            farbe = GRUEN
        c = zelle(ub, f"{s}{r}", f, fmt=fmt, farbe=farbe, fett=text.startswith(("Kunden nach 24", "Ergebnis vor AHV und Steuern, Jahr 2")))
        if fmt is None:
            c.alignment = Alignment(horizontal="right")

r_kw = 5 + len(UB_ZEILEN)
zelle(ub, f"A{r_kw}", "Kundenwert über die Kundendauer (CHF)")
zelle(ub, f"E{r_kw}", "Blatt Kundenwert", farbe="5B6B7C")
for s in "BCD":
    zelle(ub, f"{s}{r_kw}", f"=Kundenwert!{s}{KW['ltv']}", fmt=CHF, farbe=GRUEN)

# Diagramm: Kunden am Monatsende
diag = LineChart()
diag.title = "Kunden am Monatsende"
diag.y_axis.title = "Kunden"
diag.y_axis.numFmt = "0"
diag.x_axis.title = "Monat"
diag.height = 9
diag.width = 22
for name_sz in SZ:
    R = BLOCK[name_sz]
    daten = Reference(mo, min_col=2, max_col=1 + MONATE, min_row=R["ende"], max_row=R["ende"])
    diag.add_data(daten, from_rows=True, titles_from_data=False)
    diag.series[-1].tx = None
from openpyxl.chart.series import SeriesLabel  # noqa: E402
for serie, name_sz in zip(diag.series, SZ):
    serie.tx = SeriesLabel(v=name_sz)
    serie.smooth = False
kategorien = Reference(mo, min_col=2, max_col=1 + MONATE, min_row=BLOCK["Basis"]["monat"], max_row=BLOCK["Basis"]["monat"])
diag.set_categories(kategorien)
diag.roundedCorners = False
diag.legend.position = "b"
diag.legend.overlay = False
diag.title.overlay = False
diag.x_axis.title.overlay = False
diag.y_axis.title.overlay = False
diag.x_axis.delete = False
diag.y_axis.delete = False
ub.add_chart(diag, f"A{r_kw + 3}")

# ------------------------------------------------------------------ Kundennutzen
kn = wb.create_sheet("Kundennutzen")
titel(kn, "Kundennutzen: Rechner fürs Verkaufsgespräch",
      "Werte des Betriebs im Gespräch erfragen und in die blauen Zellen eintragen. Die Beispielwerte sind Annahmen.")
kn.column_dimensions["A"].width = 58
kn.column_dimensions["B"].width = 14
kn.column_dimensions["C"].width = 16
kn.column_dimensions["D"].width = 70
zelle(kn, "A4", "Eingaben", fett=True, fuellung=GRAU)
for col in "BCD":
    kn[f"{col}4"].fill = GRAU
KN = {}
EIN = [
    ("anfragen", "Anfragen pro Monat (Formular und E-Mail)", 40, GANZ, "Anfragen", "Den Betrieb fragen oder im Postfach zählen"),
    ("min_heute", "Minuten pro Anfrage heute (lesen, einordnen, antworten)", 10, GANZ, "Minuten", "Annahme; im Gespräch gemeinsam schätzen"),
    ("min_ki", "Minuten pro Anfrage mit KI-Posteingang (prüfen, anpassen, senden)", 3, GANZ, "Minuten", "Annahme"),
    ("satz", "Interner Stundenansatz (Inhaber oder Büro)", 90, CHF, "CHF pro Stunde", "Annahme; den Ansatz des Betriebs erfragen"),
    ("auftraege", "Zusätzliche Aufträge pro Jahr dank schneller Antwort", 2, ANZ1, "Aufträge", "Annahme, bewusst tief"),
    ("db_auftrag", "Ø Deckungsbeitrag pro Auftrag", 600, CHF, "CHF", "Den Betrieb fragen"),
    ("verteilung", "Einrichtung verteilt auf", 24, GANZ, "Monate", "Annahme für den Vergleich"),
]
for i, (key, text, wert, fmt, einheit, notiz) in enumerate(EIN):
    r = 5 + i
    KN[key] = r
    zelle(kn, f"A{r}", text)
    zelle(kn, f"B{r}", wert, fmt=fmt, farbe=BLAU, fuellung=GELB if key in {"anfragen", "satz"} else None)
    zelle(kn, f"C{r}", einheit, farbe="5B6B7C")
    zelle(kn, f"D{r}", notiz, farbe="5B6B7C")
r = 5 + len(EIN)
KN["betrieb"] = r
zelle(kn, f"A{r}", "Preis Betrieb pro Monat")
zelle(kn, f"B{r}", f"={ref('betrieb')}", fmt=CHF, farbe=GRUEN)
zelle(kn, f"C{r}", "CHF pro Monat", farbe="5B6B7C")
KN["einr"] = r + 1
zelle(kn, f"A{r + 1}", "Preis Einrichtung")
zelle(kn, f"B{r + 1}", f"={ref('einr')}", fmt=CHF, farbe=GRUEN)
zelle(kn, f"C{r + 1}", "CHF einmalig", farbe="5B6B7C")

r = r + 3
zelle(kn, f"A{r}", "Ergebnis", fett=True, fuellung=GRAU)
for col in "BCD":
    kn[f"{col}{r}"].fill = GRAU
B = lambda k: f"B{KN[k]}"  # noqa: E731
AUS = [
    ("std", "Gesparte Stunden pro Monat", f"={B('anfragen')}*({B('min_heute')}-{B('min_ki')})/60", STD, "Stunden"),
    ("zeitwert", "Wert der gesparten Zeit pro Monat", None, CHF, "CHF"),
    ("zusatz", "Zusätzlicher Deckungsbeitrag pro Monat", f"={B('auftraege')}*{B('db_auftrag')}/12", CHF, "CHF"),
    ("nutzen", "Nutzen pro Monat", None, CHF, "CHF"),
    ("kosten", "Kosten pro Monat (Betrieb + Einrichtung verteilt)", f"={B('betrieb')}+{B('einr')}/{B('verteilung')}", CHF, "CHF"),
    ("netto", "Nettonutzen pro Monat", None, CHF, "CHF"),
    ("faktor", "Nutzen pro eingesetztem Franken", None, MAL, ""),
    ("amort", "Einrichtung bezahlt sich zurück nach", None, ANZ1, "Monaten"),
]
for i, (key, *_r) in enumerate(AUS):
    KN[key] = r + 1 + i
for key, text, formel, fmt, einheit in AUS:
    rr = KN[key]
    if key == "zeitwert":
        formel = f"={B('std')}*{B('satz')}"
    elif key == "nutzen":
        formel = f"={B('zeitwert')}+{B('zusatz')}"
    elif key == "netto":
        formel = f"={B('nutzen')}-{B('kosten')}"
    elif key == "faktor":
        formel = f"=IF({B('kosten')}>0,{B('nutzen')}/{B('kosten')},0)"
    elif key == "amort":
        formel = f'=IF({B("nutzen")}-{B("betrieb")}>0,{B("einr")}/({B("nutzen")}-{B("betrieb")}),"nie")'
    zelle(kn, f"A{rr}", text, fett=key in {"nutzen", "netto", "faktor"})
    zelle(kn, f"B{rr}", formel, fmt=fmt, fett=key in {"nutzen", "netto", "faktor"})
    zelle(kn, f"C{rr}", einheit, farbe="5B6B7C")
rr = KN["amort"] + 2
zelle(kn, f"A{rr}", "Einordnung", fett=True)
zelle(kn, f"A{rr + 1}", ("Die Studie «The Short Life of Online Sales Leads» (Oldroyd, McElheran, Elkington; Harvard Business Review, März 2011) "
                         "fand bei US-Firmen: Wer innert einer Stunde auf eine Web-Anfrage reagierte, qualifizierte den Kontakt deutlich häufiger "
                         "als wer später reagierte. Die Faktoren aus der Studie lassen sich nicht auf Schweizer Handwerksbetriebe übertragen. "
                         "Deshalb rechnet dieses Blatt nur mit einer eigenen, tiefen Annahme für zusätzliche Aufträge."),
      umbruch=True, farbe="5B6B7C")
kn.merge_cells(f"A{rr + 1}:D{rr + 1}")
kn.row_dimensions[rr + 1].height = 64

# ------------------------------------------------------------------ Anleitung
info = wb.create_sheet("Anleitung", 0)
titel(info, "Finanzmodell KI-Posteingang (Stand Dezember 2026)")
info.column_dimensions["A"].width = 26
info.column_dimensions["B"].width = 100
TEXT = [
    ("Zweck", "Rechnet, was das Geschäft unter klar benannten Annahmen bringt und kostet: Kunden, Umsatz, Ergebnis, Arbeitszeit, Finanzbedarf. "
              "Szenarien sind keine Prognose. Einkommen ist nicht garantiert; die Zahlen zeigen, welche Annahmen eintreffen müssen."),
    ("So benutzen", "1. Im Blatt Annahmen die blauen Zahlen anpassen (gelb = die wichtigsten). 2. Im Blatt Übersicht die Wirkung ansehen. "
                    "3. Nach 3 Monaten die Szenario-Annahmen durch eigene Zahlen ersetzen (Erstgespräche, Abschlussquote, Anfragen pro Kunde)."),
    ("Farben", "Blau = Eingabe. Gelb hinterlegt = wichtigste Annahme. Schwarz = Formel. Grün = Verweis auf ein anderes Blatt. Formeln nicht überschreiben."),
    ("Übersicht", "Drei Szenarien nebeneinander, Diagramm der Kundenzahl."),
    ("Annahmen", "Alle Eingaben mit Einheit und Quelle bzw. Begründung."),
    ("Monate", "24-Monats-Rechnung je Szenario: Kunden, Umsatz, Kosten, Ergebnis, Stunden, MWST-Hinweis."),
    ("Kundenwert", "Deckungsbeitrag, Kundendauer, Kundenwert und Kundenwert pro Arbeitsstunde."),
    ("Kundennutzen", "Rechner fürs Verkaufsgespräch: Was bringt der KI-Posteingang dem Betrieb pro Monat?"),
    ("Vereinfachungen", "Kundenzahlen sind Erwartungswerte. Betrieb wird ab dem Monat nach der Einrichtung verrechnet. AHV pauschal, keine "
                        "Einkommenssteuer, keine MWST (unter der Schwelle). Eigene Arbeitszeit ist nicht als Kosten eingerechnet, sondern als Stunden ausgewiesen."),
    ("Quellen", "Preise Claude: Anthropic-Preisliste (Stand November 2026). Schweizer Abgaben und Schwellen: business/schweiz-checkliste.md. "
                "Marktzahlen und Studien: business/strategie.md, Abschnitt Markt."),
]
for i, (k, t) in enumerate(TEXT):
    r = 3 + i
    zelle(info, f"A{r}", k, fett=True).alignment = Alignment(vertical="top")
    zelle(info, f"B{r}", t, umbruch=True)
    zeilen = max(1, -(-len(t) // 95))
    info.row_dimensions[r].height = 14 * zeilen + 4

# Abstand zwischen Zahlen und Hinweistexten
for ws, spalten in ((ub, "E"), (kw, "E"), (an, "EF"), (kn, "CD")):
    for row in ws.iter_rows(min_row=4, max_row=ws.max_row):
        for c in row:
            if isinstance(c, MergedCell):
                continue
            if c.column_letter in spalten and c.value is not None and not isinstance(c.value, (int, float)):
                c.alignment = Alignment(indent=1, wrap_text=c.alignment.wrap_text, vertical=c.alignment.vertical)

for ws in wb.worksheets:
    ws.sheet_view.showGridLines = False
    ws.page_setup.orientation = "landscape"
    ws.page_setup.paperSize = ws.PAPERSIZE_A4
    ws.page_setup.fitToWidth = 1
    ws.page_setup.fitToHeight = 0
    ws.sheet_properties.pageSetUpPr.fitToPage = True
    ws.print_options.horizontalCentered = False
    ws.page_margins.left = ws.page_margins.right = 0.5
    ws.oddFooter.left.text = "&A"
    ws.oddFooter.right.text = "Seite &P von &N"

# Monatsrechnung: zwei Seiten breit (Monate 1–12 und 13–24), Spalte A auf jeder Seite
from openpyxl.worksheet.pagebreak import Break  # noqa: E402
mo.page_setup.fitToWidth = 2
mo.print_title_cols = "A:A"
mo.col_breaks.append(Break(id=13))
ub.row_breaks.append(Break(id=r_kw + 1))
an.row_breaks.append(Break(id=45))

wb.save(ZIEL)
print("gespeichert:", ZIEL)
print("Blöcke:", {k: (v["monat"], v["ende"], v["umsatz"]) for k, v in BLOCK.items()})
