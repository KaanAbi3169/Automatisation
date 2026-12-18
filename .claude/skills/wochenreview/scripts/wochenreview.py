#!/usr/bin/env python3
"""Wochenauswertung: Pipeline, Stunden und Kundenstatus gegen das Finanzmodell.

Aufruf im Repository:

  python3 .claude/skills/wochenreview/scripts/wochenreview.py
  python3 .claude/skills/wochenreview/scripts/wochenreview.py --stichtag 2027-03-14
  python3 .claude/skills/wochenreview/scripts/wochenreview.py --status status.txt --json

Liest (nur Standardbibliothek, keine Zusatzpakete):

  business/pipeline.csv          Pflicht. Vorlage: business/pipeline-vorlage.csv
  business/privat/stunden.csv    optional: datum;stunden;bereich;notiz
  business/finanzmodell.xlsx     optional: Szenarien; sonst Standardwerte aus business/strategie.md
  --status DATEI                 optional: Ausgabe von «sudo python3 deploy/kunde.py status --formular»

Spalten und Werte sind in business/README.md beschrieben. Das Skript rechnet nur;
Einordnung und Empfehlungen schreibt der Skill «wochenreview».
"""

from __future__ import annotations

import argparse
import calendar
import csv
import io
import json
import re
import sys
import zipfile
import xml.etree.ElementTree as ET
from collections import Counter
from datetime import date, datetime, timedelta
from pathlib import Path

REPO = Path(__file__).resolve().parents[4]

SPALTEN = [
    "firma", "ort", "branche", "kontaktperson", "telefon_email", "quelle", "kanal",
    "sterneintrag", "erstkontakt", "erstgespraech", "abschluss", "status",
    "letzter_kontakt", "naechster_schritt", "faellig", "partner", "anfragen_pro_monat", "notizen",
]
DATUMSFELDER = ["erstkontakt", "erstgespraech", "abschluss", "letzter_kontakt", "faellig"]
VERGANGENHEIT = ["erstkontakt", "erstgespraech", "abschluss", "letzter_kontakt"]
STATUS = ["neu", "kontaktiert", "erstgespraech", "offerte", "gewonnen", "live", "verloren", "gekuendigt"]
BRAUCHT_TERMIN = {"kontaktiert", "erstgespraech", "offerte", "gewonnen"}
NACH_GESPRAECH = {"erstgespraech", "offerte", "gewonnen", "live", "gekuendigt"}
ABGESCHLOSSEN = {"gewonnen", "live", "gekuendigt"}
ERLEDIGT = {"live", "verloren", "gekuendigt"}
KANAELE = ["brief", "telefon", "partner", "website", "verband", "empfehlung", "artikel"]
WERBEKANAELE = {"brief", "telefon"}  # Sterneintrag schliesst Werbung aus (UWG Art. 3 Abs. 1 lit. u)
STERN = {"ja", "nein", "ungeprueft"}
BEREICHE = ["akquise", "einrichtung", "betreuung", "betrieb", "admin", "lernen"]
SZENARIEN = ["Konservativ", "Basis", "Optimistisch"]
INTERNE_SLUGS = {"betreiber", "demo", "beispiel"}
PROVISION_CHF = 150

# Standardwerte, falls finanzmodell.xlsx fehlt oder keine berechneten Werte enthält
# (business/strategie.md, Abschnitt «Szenarien»; Stunden ohne Erweiterungen).
STANDARD = {
    "Konservativ": {"gespraeche": (2, 3, 4), "quote": 0.15, "kuendigung": 0.03},
    "Basis": {"gespraeche": (4, 6, 8), "quote": 0.25, "kuendigung": 0.02},
    "Optimistisch": {"gespraeche": (6, 10, 12), "quote": 0.35, "kuendigung": 0.015},
}
STUNDEN_ANNAHMEN = {"einrichtung": 6, "betreuung": 0.5, "gespraech": 1.5, "fix": 8 + 2}

# Prüfpunkte aus business/strategie.md: (Monat, Messgrösse, unter konservativ, ab Basis)
PRUEFPUNKTE = [
    (3, "Erstgespräche seit Start", 6, 12),
    (3, "Abschlüsse seit Start", None, 3),
    (6, "Zahlende Kunden (Status live)", 2, 7),
    (12, "Zahlende Kunden (Status live)", 4, 15),
]
# Kennzahlen an Tag 90 aus business/90-tage-plan.md: (Kennzahl, mindestens, Ziel)
ZIELE_90 = [
    ("Erstgespräche seit Start", 6, 12),
    ("Unterschriebene Pilotkunden", 1, 3),
    ("Aktive Partner", 1, 3),
]


class Abbruch(Exception):
    pass


# ------------------------------------------------------------------ Einlesen

def datum_lesen(text: str):
    """JJJJ-MM-TT oder TT.MM.JJJJ (Excel mit Schweizer Einstellungen). Rückgabe: date, None oder 'ungueltig'."""
    text = (text or "").strip()
    if not text:
        return None
    for muster in ("%Y-%m-%d", "%d.%m.%Y", "%d.%m.%y"):
        try:
            return datetime.strptime(text, muster).date()
        except ValueError:
            pass
    return "ungueltig"


def csv_lesen(pfad: Path, standard=()):
    """Liest eine CSV-Datei, wie Excel sie speichert: UTF-8 mit oder ohne BOM, sonst Windows-1252; Semikolon oder Komma."""
    roh = pfad.read_bytes()
    try:
        text, kodierung = roh.decode("utf-8-sig"), "utf-8"
    except UnicodeDecodeError:
        text, kodierung = roh.decode("cp1252", errors="replace"), "cp1252"
    erste = text.splitlines()[0] if text.strip() else ""
    trenner = ";" if erste.count(";") >= erste.count(",") else ","
    leser = csv.DictReader(io.StringIO(text, newline=""), delimiter=trenner)
    roh_spalten = leser.fieldnames or []
    spalten = [s.strip().lower() for s in roh_spalten]
    zeilen = []
    for nr, roh_zeile in enumerate(leser, start=2):
        zeile = {s: "" for s in standard}
        for alt, neu in zip(roh_spalten, spalten):
            zeile[neu] = (roh_zeile.get(alt) or "").strip()
        zeile["_zeile"] = nr
        zeilen.append(zeile)
    return spalten, zeilen, kodierung


def pipeline_laden(pfad: Path):
    if not pfad.exists():
        raise Abbruch(f"{pfad} fehlt. Vorlage kopieren: cp business/pipeline-vorlage.csv business/pipeline.csv")
    spalten, alle, kodierung = csv_lesen(pfad, SPALTEN)
    beispiele = [z["_zeile"] for z in alle if "BEISPIELZEILE" in z["notizen"].upper()]
    zeilen = [z for z in alle if z["firma"] and "BEISPIELZEILE" not in z["notizen"].upper()]
    for z in zeilen:
        z["status"] = z["status"].lower()
        z["kanal"] = z["kanal"].lower()
        z["sterneintrag"] = z["sterneintrag"].lower()
        for feld in DATUMSFELDER:
            z["_" + feld] = datum_lesen(z[feld])
    return spalten, zeilen, beispiele, kodierung


def stunden_laden(pfad: Path):
    if not pfad.exists():
        return None, []
    _, zeilen, _ = csv_lesen(pfad, ("datum", "stunden", "bereich", "notiz"))
    eintraege, meldungen = [], []
    for z in zeilen:
        roh = {k: z.get(k, "") for k in ("datum", "stunden", "bereich")}
        if not any(roh.values()):
            continue
        tag = datum_lesen(roh["datum"])
        try:
            wert = float(roh["stunden"].replace(",", ".")) if roh["stunden"] else None
        except ValueError:
            wert = None
        bereich = roh["bereich"].lower()
        if not isinstance(tag, date) or wert is None:
            meldungen.append(f"stunden.csv Zeile {z['_zeile']}: Datum oder Stunden nicht lesbar")
            continue
        if bereich not in BEREICHE:
            meldungen.append(f"stunden.csv Zeile {z['_zeile']}: Bereich «{bereich}» unbekannt ({', '.join(BEREICHE)})")
        eintraege.append((tag, wert, bereich))
    return eintraege, meldungen


STATUS_ZEILE = re.compile(r"^(\S+)\s+(\d+)/(\d+) aktiv\s+(\d+)/(\d+)\s*(.*)$")


def status_laden(pfad: Path):
    kunden = []
    for zeile in pfad.read_text(encoding="utf-8", errors="replace").splitlines():
        treffer = STATUS_ZEILE.match(zeile.strip())
        if not treffer:
            continue
        slug, wf_ja, wf_alle, zu_ja, zu_alle, formular = treffer.groups()
        formular = formular.strip()
        if formular.startswith("bereit"):
            formular_ok = True
        elif formular in ("", "-") or formular.startswith("http"):
            formular_ok = None  # nicht geprüft oder kein Formular
        else:
            formular_ok = False
        kunden.append({
            "slug": slug,
            "workflows": f"{wf_ja}/{wf_alle}",
            "zugangsdaten": f"{zu_ja}/{zu_alle}",
            "formular": formular or "-",
            "intern": slug in INTERNE_SLUGS,
            "ok": int(wf_ja) == int(wf_alle) and int(zu_ja) == int(zu_alle) and formular_ok is not False,
        })
    return kunden


# ------------------------------------------------------------------ Finanzmodell

NS = "{http://schemas.openxmlformats.org/spreadsheetml/2006/main}"
NS_R = "{http://schemas.openxmlformats.org/officeDocument/2006/relationships}"


def xlsx_blatt(pfad: Path, blatt: str) -> dict:
    """Liest die gespeicherten Werte eines Blatts (keine Formeln) direkt aus der xlsx-Datei."""
    with zipfile.ZipFile(pfad) as z:
        mappe = ET.fromstring(z.read("xl/workbook.xml"))
        rels = ET.fromstring(z.read("xl/_rels/workbook.xml.rels"))
        rid = next(s.get(NS_R + "id") for s in mappe.iter(NS + "sheet") if s.get("name") == blatt)
        ziel = next(r.get("Target") for r in rels if r.get("Id") == rid).lstrip("/")
        ziel = ziel if ziel.startswith("xl/") else "xl/" + ziel
        texte = []
        if "xl/sharedStrings.xml" in z.namelist():
            for si in ET.fromstring(z.read("xl/sharedStrings.xml")).iter(NS + "si"):
                texte.append("".join(t.text or "" for t in si.iter(NS + "t")))
        zellen = {}
        for c in ET.fromstring(z.read(ziel)).iter(NS + "c"):
            typ, v = c.get("t"), c.find(NS + "v")
            if typ == "inlineStr":
                wert = "".join(t.text or "" for t in c.iter(NS + "t"))
            elif v is None or v.text is None:
                wert = None
            elif typ == "s":
                wert = texte[int(v.text)]
            elif typ in ("str", "e"):
                wert = v.text
            elif typ == "b":
                wert = v.text == "1"
            else:
                wert = float(v.text)
            zellen[c.get("r")] = wert
    return zellen


def spalte(nr: int) -> str:
    name = ""
    while nr:
        nr, rest = divmod(nr - 1, 26)
        name = chr(65 + rest) + name
    return name


def modell_aus_xlsx(pfad: Path):
    zellen = xlsx_blatt(pfad, "Monate")
    zeilen = sorted({int(re.sub(r"[A-Z]+", "", ref)) for ref in zellen})
    gesucht = {"Erstgespräche": "gespraeche", "Neukunden kumuliert": "neu_kum",
               "Kunden am Monatsende": "kunden", "Arbeitsstunden": "stunden"}
    modell, aktuell = {}, None
    for r in zeilen:
        titel = zellen.get(f"A{r}")
        if isinstance(titel, str) and titel.startswith("Szenario "):
            aktuell = titel.removeprefix("Szenario ").strip()
            modell[aktuell] = {}
        elif aktuell and titel in gesucht:
            werte = [zellen.get(f"{spalte(c)}{r}") for c in range(2, 26)]
            if any(not isinstance(w, (int, float)) for w in werte):
                raise ValueError(f"keine berechneten Werte in Zeile {r} ({titel})")
            modell[aktuell][gesucht[titel]] = [float(w) for w in werte]
    for name in SZENARIEN:
        if name not in modell or set(modell[name]) != set(gesucht.values()):
            raise ValueError(f"Szenario {name} unvollständig")
    return modell


def modell_standard():
    modell = {}
    for name, a in STANDARD.items():
        g = [a["gespraeche"][0]] * 3 + [a["gespraeche"][1]] * 9 + [a["gespraeche"][2]] * 12
        neu = [x * a["quote"] for x in g]
        kunden, stunden, bestand, kum, neu_kum = [], [], 0.0, 0.0, []
        for m in range(24):
            anfang = bestand
            bestand = anfang - anfang * a["kuendigung"] + neu[m]
            kum += neu[m]
            kunden.append(bestand)
            neu_kum.append(kum)
            stunden.append(neu[m] * STUNDEN_ANNAHMEN["einrichtung"] + anfang * STUNDEN_ANNAHMEN["betreuung"]
                           + g[m] * STUNDEN_ANNAHMEN["gespraech"] + STUNDEN_ANNAHMEN["fix"])
        modell[name] = {"gespraeche": [float(x) for x in g], "neu_kum": neu_kum, "kunden": kunden, "stunden": stunden}
    return modell


def modell_laden(pfad: Path):
    if pfad.exists():
        try:
            return modell_aus_xlsx(pfad), f"{pfad.relative_to(REPO) if pfad.is_relative_to(REPO) else pfad}"
        except (KeyError, StopIteration, ValueError, zipfile.BadZipFile, ET.ParseError) as fehler:
            return modell_standard(), f"Standardwerte aus business/strategie.md (finanzmodell.xlsx nicht lesbar: {fehler})"
    return modell_standard(), "Standardwerte aus business/strategie.md (finanzmodell.xlsx fehlt)"


# ------------------------------------------------------------------ Rechnen

def monate_addieren(tag: date, anzahl: int) -> date:
    jahr, monat = divmod(tag.month - 1 + anzahl, 12)
    jahr, monat = tag.year + jahr, monat + 1
    return date(jahr, monat, min(tag.day, calendar.monthrange(jahr, monat)[1]))


def modellmonat(start: date, stichtag: date):
    """Monat 1 beginnt am Starttag. Rückgabe: (Monat, Anteil des Monats bis und mit Stichtag, Monatsbeginn)."""
    m = 0
    while monate_addieren(start, m + 1) <= stichtag:
        m += 1
    beginn, ende = monate_addieren(start, m), monate_addieren(start, m + 1)
    anteil = ((stichtag - beginn).days + 1) / (ende - beginn).days
    return m + 1, anteil, beginn


def soll(reihe, monat, anteil, kumuliert=False):
    """Erwartungswert am Stichtag. reihe: Monatswerte (Monat 1 bis 24); kumuliert: Reihe ist schon aufsummiert."""
    werte = list(reihe)
    if kumuliert:  # Reihe ist schon kumuliert: zwischen Vormonat und Monat interpolieren
        vorher = werte[monat - 2] if monat >= 2 else 0.0
        return vorher + (werte[monat - 1] - vorher) * anteil
    return sum(werte[: monat - 1]) + werte[monat - 1] * anteil


def einordnen(ist, k, b, o):
    if b < 1:  # weniger als ein Ereignis erwartet: jede Abweichung ist Zufall
        return "zu früh für eine Einordnung"
    if ist < k:
        return "unter konservativ"
    if ist < b:
        return "zwischen konservativ und Basis"
    if ist < o:
        return "Basis erreicht"
    return "optimistisch erreicht"


def im(tag, von, bis):
    return isinstance(tag, date) and von <= tag <= bis


def pruefen(spalten, zeilen, stichtag):
    meldungen = []

    def melden(z, text):
        meldungen.append({"zeile": z["_zeile"], "firma": z["firma"], "meldung": text})

    for s in ("erstgespraech", "abschluss"):
        if s not in spalten:
            meldungen.append({"zeile": 1, "firma": "", "meldung":
                              f"Spalte «{s}» fehlt: aus business/pipeline-vorlage.csv übernehmen, sonst fehlen Gespräche und Abschlüsse"})
    gesehen = {}
    for z in zeilen:
        status, stern, kanal = z["status"], z["sterneintrag"], z["kanal"]
        if status not in STATUS:
            melden(z, f"Status «{status}» unbekannt ({', '.join(STATUS)})")
        if kanal and kanal not in KANAELE:
            melden(z, f"Kanal «{kanal}» unbekannt ({', '.join(KANAELE)})")
        if stern not in STERN:
            melden(z, "Sterneintrag leer oder unbekannt (ja, nein, ungeprueft)")
        for feld in DATUMSFELDER:
            if z["_" + feld] == "ungueltig":
                melden(z, f"{feld}: «{z[feld]}» ist kein Datum (JJJJ-MM-TT)")
        for feld in VERGANGENHEIT:
            if isinstance(z["_" + feld], date) and z["_" + feld] > stichtag:
                melden(z, f"{feld} liegt in der Zukunft ({z[feld]})")
        kontaktiert = status not in ("neu", "")
        if kontaktiert and not z["quelle"]:
            melden(z, "Quelle fehlt (Nachweis, woher der Kontakt stammt)")
        if kontaktiert and not z["_erstkontakt"]:
            melden(z, "Datum in «erstkontakt» fehlt")
        if kontaktiert and kanal in WERBEKANAELE:
            if stern == "ja":
                melden(z, "Sterneintrag, trotzdem per Brief oder Telefon kontaktiert (UWG Art. 3 Abs. 1 lit. u)")
            elif stern != "nein":
                melden(z, "per Brief oder Telefon kontaktiert, Sterneintrag aber nicht geprüft")
        if status in BRAUCHT_TERMIN and not z["_faellig"]:
            melden(z, "kein Termin in «faellig»")
        if "erstgespraech" in spalten and status in NACH_GESPRAECH and not z["_erstgespraech"]:
            melden(z, "Datum in «erstgespraech» fehlt")
        if "abschluss" in spalten and status in ABGESCHLOSSEN and not z["_abschluss"]:
            melden(z, "Datum in «abschluss» fehlt")
        if isinstance(z["_erstkontakt"], date) and isinstance(z["_erstgespraech"], date) \
                and z["_erstgespraech"] < z["_erstkontakt"]:
            melden(z, "Erstgespräch liegt vor dem Erstkontakt")
        offen = status in BRAUCHT_TERMIN or (isinstance(z["_faellig"], date) and z["_faellig"] >= stichtag
                                             and status not in ERLEDIGT)
        if "kein kontakt" in z["notizen"].lower() and offen:
            melden(z, "«kein Kontakt mehr» vermerkt, aber ein Schritt ist offen")
        schluessel = (z["firma"].lower(), z["ort"].lower())
        if schluessel in gesehen:
            melden(z, f"doppelt (auch Zeile {gesehen[schluessel]})")
        gesehen.setdefault(schluessel, z["_zeile"])
    return meldungen


def zaehlen(zeilen, von, bis):
    nach_kanal = {}
    for z in zeilen:
        k = z["kanal"] or "ohne Kanal"
        e = nach_kanal.setdefault(k, {"kontakte": 0, "gespraeche": 0, "abschluesse": 0})
        e["kontakte"] += im(z["_erstkontakt"], von, bis)
        e["gespraeche"] += im(z["_erstgespraech"], von, bis)
        e["abschluesse"] += im(z["_abschluss"], von, bis)
    summe = {s: sum(e[s] for e in nach_kanal.values()) for s in ("kontakte", "gespraeche", "abschluesse")}
    return {"nach_kanal": {k: v for k, v in nach_kanal.items() if any(v.values())}, "summe": summe}


def trichter(zeilen):
    """Kohorte seit Start: Wie viele kontaktierte Betriebe kamen zum Gespräch, wie viele Gespräche zum Abschluss?"""
    ergebnis = {}
    for z in zeilen:
        if not isinstance(z["_erstkontakt"], date) and not isinstance(z["_erstgespraech"], date):
            continue
        k = z["kanal"] or "ohne Kanal"
        e = ergebnis.setdefault(k, {"kontakte": 0, "gespraeche": 0, "abschluesse": 0})
        e["kontakte"] += 1
        e["gespraeche"] += isinstance(z["_erstgespraech"], date)
        e["abschluesse"] += isinstance(z["_abschluss"], date)
    for e in ergebnis.values():
        e["gespraech_pro_kontakt"] = e["gespraeche"] / e["kontakte"] if e["kontakte"] else None
        e["abschluss_pro_gespraech"] = e["abschluesse"] / e["gespraeche"] if e["gespraeche"] else None
    return dict(sorted(ergebnis.items(), key=lambda kv: -kv[1]["kontakte"]))


def auswerten(spalten, zeilen, stichtag, start, modell, modellquelle, stunden, stunden_meldungen, kunden):
    montag = stichtag - timedelta(days=stichtag.weekday())
    sonntag = montag + timedelta(days=6)
    vier = stichtag - timedelta(days=27)
    monat, anteil, monatsbeginn = modellmonat(start, stichtag)
    horizont = monat > 24
    m_modell, a_modell = (24, 1.0) if horizont else (monat, anteil)

    abschluesse_seit_start = sum(isinstance(z["_abschluss"], date) for z in zeilen)
    gespraeche_seit_start = sum(isinstance(z["_erstgespraech"], date) for z in zeilen)
    status = Counter(z["status"] for z in zeilen)
    zahlend = status.get("live", 0)
    unter_vertrag = status.get("gewonnen", 0) + zahlend

    # Abschlussquote der letzten 90 Tage, gemessen an den Gesprächen in diesem Zeitraum
    kohorte = [z for z in zeilen if im(z["_erstgespraech"], stichtag - timedelta(days=89), stichtag)]
    quote = {
        "gespraeche": len(kohorte),
        "abgeschlossen": sum(isinstance(z["_abschluss"], date) for z in kohorte),
        "verloren": sum(z["status"] == "verloren" and not isinstance(z["_abschluss"], date) for z in kohorte),
    }
    quote["offen"] = quote["gespraeche"] - quote["abgeschlossen"] - quote["verloren"]
    quote["quote"] = quote["abgeschlossen"] / quote["gespraeche"] if quote["gespraeche"] else None

    def eintrag(z):
        return {"zeile": z["_zeile"], "firma": z["firma"], "ort": z["ort"], "status": z["status"],
                "naechster_schritt": z["naechster_schritt"], "faellig": z["faellig"],
                "tage": (stichtag - z["_faellig"]).days}

    terminiert = [z for z in zeilen if isinstance(z["_faellig"], date) and z["status"] not in ERLEDIGT]
    ueberfaellig = sorted((eintrag(z) for z in terminiert if z["_faellig"] < stichtag), key=lambda e: -e["tage"])
    naechste = sorted((eintrag(z) for z in terminiert if stichtag <= z["_faellig"] <= stichtag + timedelta(days=7)),
                      key=lambda e: e["faellig"])

    partner = {}
    for z in zeilen:
        name = z["partner"]
        if not name:
            continue
        p = partner.setdefault(name, {"gemeldet": 0, "gespraeche": 0, "abschluesse": 0, "letzte_meldung": None,
                                      "provision_offen": []})
        p["gemeldet"] += 1
        p["gespraeche"] += isinstance(z["_erstgespraech"], date)
        p["abschluesse"] += isinstance(z["_abschluss"], date)
        if isinstance(z["_erstkontakt"], date) and (p["letzte_meldung"] is None or z["_erstkontakt"] > p["letzte_meldung"]):
            p["letzte_meldung"] = z["_erstkontakt"]
        if z["status"] == "live" and "provision bezahlt" not in z["notizen"].lower():
            p["provision_offen"].append(z["firma"])
    for p in partner.values():
        p["aktiv"] = p["letzte_meldung"] is not None and p["letzte_meldung"] >= stichtag - timedelta(days=89)
        p["letzte_meldung"] = p["letzte_meldung"].isoformat() if p["letzte_meldung"] else None
    aktive_partner = sum(p["aktiv"] for p in partner.values())

    vergleich = []
    for titel, ist, reihe, kumuliert in [
        ("Erstgespräche seit Start", gespraeche_seit_start, "gespraeche", False),
        ("Abschlüsse seit Start", abschluesse_seit_start, "neu_kum", True),
        ("Kunden unter Vertrag (gewonnen + live)", unter_vertrag, "kunden", True),
    ]:
        werte = [soll(modell[s][reihe], m_modell, a_modell, kumuliert) for s in SZENARIEN]
        vergleich.append({"kennzahl": titel, "ist": ist, "soll": dict(zip(SZENARIEN, werte)),
                          "einordnung": einordnen(ist, *werte)})
    gespraeche_monat = sum(im(z["_erstgespraech"], monatsbeginn, stichtag) for z in zeilen)
    werte = [modell[s]["gespraeche"][m_modell - 1] * anteil for s in SZENARIEN]
    vergleich.append({"kennzahl": f"Erstgespräche im laufenden Modellmonat {monat} (anteilig)",
                      "ist": gespraeche_monat, "soll": dict(zip(SZENARIEN, werte)), "einordnung": einordnen(gespraeche_monat, *werte)})

    pruefpunkte = []
    for m, groesse, unter, ab in PRUEFPUNKTE:
        ist = {"Erstgespräche seit Start": gespraeche_seit_start, "Abschlüsse seit Start": abschluesse_seit_start}.get(groesse, zahlend)
        tag = monate_addieren(start, m)
        if groesse == "Abschlüsse seit Start":
            regel = "0 bei mindestens 6 Gesprächen: Angebot, Demo oder Segment ändern; ab 3: Pilotphase abschliessen"
            stand = ("Warnung" if ist == 0 and gespraeche_seit_start >= 6 else "Basis erreicht" if ist >= ab else "dazwischen")
        else:
            regel = f"unter {unter}: umsteuern; ab {ab}: weiter nach Plan"
            stand = "unter konservativ" if ist < unter else "Basis erreicht" if ist >= ab else "dazwischen"
        if tag > stichtag:
            fehlt = [f"noch {unter - ist} bis zur Mindestmarke"] if unter is not None and ist < unter else []
            fehlt += [f"noch {ab - ist} bis Basis"] if ist < ab else ["Basis schon erreicht"]
            stand = "offen: " + ", ".join(fehlt)
        pruefpunkte.append({"monat": m, "datum": tag.isoformat(), "in_tagen": (tag - stichtag).days,
                            "messgroesse": groesse, "ist": ist, "regel": regel, "stand": stand})

    ziele_90 = None
    if (stichtag - start).days <= 120:
        ist = {"Erstgespräche seit Start": gespraeche_seit_start, "Unterschriebene Pilotkunden": abschluesse_seit_start,
               "Aktive Partner": aktive_partner}
        ziele_90 = {"tag": (stichtag - start).days + 1,
                    "zeilen": [{"kennzahl": k, "ist": ist[k], "mindestens": mi, "ziel": zi} for k, mi, zi in ZIELE_90]}

    stunden_info = None
    if stunden is not None:
        woche = [e for e in stunden if montag <= e[0] <= sonntag]
        nach_bereich = Counter()
        for _, wert, bereich in woche:
            nach_bereich[bereich] += wert
        vier_wochen = sum(w for t, w, _ in stunden if vier <= t <= stichtag)
        einrichtung = sum(w for t, w, b in stunden if b == "einrichtung")
        budget = {s: modell[s]["stunden"][m_modell - 1] * 12 / 52 for s in SZENARIEN}
        stunden_info = {
            "woche": round(sum(w for _, w, _ in woche), 2),
            "woche_nach_bereich": {k: round(v, 2) for k, v in nach_bereich.most_common()},
            "schnitt_4_wochen": round(vier_wochen / 4, 2),
            "seit_start": round(sum(w for t, w, _ in stunden if start <= t <= stichtag), 2),
            "budget_pro_woche": {s: round(v, 1) for s, v in budget.items()},
            "pro_einrichtung": round(einrichtung / abschluesse_seit_start, 1) if abschluesse_seit_start else None,
            "meldungen": stunden_meldungen,
        }

    betrieb = None
    if kunden is not None:
        extern = [k for k in kunden if not k["intern"]]
        betrieb = {"kunden": kunden, "anzahl": len(extern), "vollstaendig_aktiv": sum(k["ok"] for k in extern),
                   "probleme": [k for k in kunden if not k["ok"]], "pipeline_live": zahlend}

    return {
        "stichtag": stichtag.isoformat(),
        "woche": {"kw": stichtag.isocalendar()[1], "jahr": stichtag.isocalendar()[0],
                  "von": montag.isoformat(), "bis": sonntag.isoformat()},
        "start": start.isoformat(),
        "modellmonat": monat,
        "tag_seit_start": (stichtag - start).days + 1,
        "betriebe": len(zeilen),
        "status": {s: status.get(s, 0) for s in STATUS if status.get(s)},
        "diese_woche": zaehlen(zeilen, montag, sonntag),
        "letzte_4_wochen": zaehlen(zeilen, vier, stichtag),
        "trichter_seit_start": trichter(zeilen),
        "abschlussquote_90_tage": quote,
        "ueberfaellig": ueberfaellig,
        "naechste_7_tage": naechste,
        "partner": partner,
        "aktive_partner": aktive_partner,
        "vergleich_modell": vergleich,
        "modellquelle": modellquelle + (" Das Modell endet nach 24 Monaten: verglichen wird mit Monat 24."
                                        if horizont else ""),
        "pruefpunkte": pruefpunkte,
        "ziele_90_tage": ziele_90,
        "stunden": stunden_info,
        "kundenbetrieb": betrieb,
        "datenqualitaet": pruefen(spalten, zeilen, stichtag),
    }


# ------------------------------------------------------------------ Ausgabe

def anzahl(n, einzahl, mehrzahl):
    return f"{n} {einzahl if n == 1 else mehrzahl}"


def prozent(wert):
    return "–" if wert is None else f"{wert * 100:.0f} %"


def zahl(wert):
    return f"{wert:.1f}" if isinstance(wert, float) else str(wert)


def tabelle(kopf, zeilen):
    rechts = [i for i, k in enumerate(kopf) if k.endswith(":")]
    kopf = [k.rstrip(":") for k in kopf]
    trenner = ["---:" if i in rechts else "---" for i in range(len(kopf))]
    teile = ["| " + " | ".join(kopf) + " |", "| " + " | ".join(trenner) + " |"]
    teile += ["| " + " | ".join(str(x) for x in z) + " |" for z in zeilen]
    return "\n".join(teile)


def markdown(d):
    w = d["woche"]
    von = datetime.fromisoformat(w["von"]).strftime("%d.%m.")
    bis = datetime.fromisoformat(w["bis"]).strftime("%d.%m.%Y")
    aus = [f"# Wochenauswertung KW {w['kw']}/{w['jahr']} ({von}–{bis})", ""]
    aus.append(f"Stichtag {d['stichtag']}, Start {d['start']} (Tag {d['tag_seit_start']}, Modellmonat "
               f"{d['modellmonat']}). {d['betriebe']} Betriebe in der Pipeline.")
    if d["status"]:
        aus.append("Status: " + ", ".join(f"{s} {n}" for s, n in d["status"].items()) + ".")
    aus.append("")

    aus.append("## Diese Woche")
    dw = d["diese_woche"]
    if dw["nach_kanal"]:
        zeilen = [[k, e["kontakte"], e["gespraeche"], e["abschluesse"]] for k, e in dw["nach_kanal"].items()]
        zeilen.append(["**Total**", dw["summe"]["kontakte"], dw["summe"]["gespraeche"], dw["summe"]["abschluesse"]])
        aus.append(tabelle(["Kanal", "Erstkontakte:", "Erstgespräche:", "Abschlüsse:"], zeilen))
    else:
        aus.append("Keine Erstkontakte, Gespräche oder Abschlüsse mit Datum in dieser Woche.")
    v4 = d["letzte_4_wochen"]["summe"]
    aus.append(f"\nLetzte 4 Wochen: {anzahl(v4['kontakte'], 'Erstkontakt', 'Erstkontakte')}, "
               f"{anzahl(v4['gespraeche'], 'Erstgespräch', 'Erstgespräche')}, "
               f"{anzahl(v4['abschluesse'], 'Abschluss', 'Abschlüsse')}.\n")

    aus.append("## Fällig")
    if d["ueberfaellig"]:
        aus.append("Überfällig:\n")
        aus.append(tabelle(["Firma", "Ort", "Status", "Nächster Schritt", "Fällig", "Tage:"],
                           [[e["firma"], e["ort"], e["status"], e["naechster_schritt"], e["faellig"], e["tage"]]
                            for e in d["ueberfaellig"]]))
    else:
        aus.append("Nichts überfällig.")
    if d["naechste_7_tage"]:
        aus.append("\nNächste 7 Tage:\n")
        aus.append(tabelle(["Firma", "Ort", "Status", "Nächster Schritt", "Fällig"],
                           [[e["firma"], e["ort"], e["status"], e["naechster_schritt"], e["faellig"]]
                            for e in d["naechste_7_tage"]]))
    aus.append("")

    aus.append("## Trichter seit Start")
    if d["trichter_seit_start"]:
        aus.append(tabelle(["Kanal", "Kontakte:", "Gespräche:", "Abschlüsse:", "Gespräch pro Kontakt:", "Abschluss pro Gespräch:"],
                           [[k, e["kontakte"], e["gespraeche"], e["abschluesse"], prozent(e["gespraech_pro_kontakt"]),
                             prozent(e["abschluss_pro_gespraech"])] for k, e in d["trichter_seit_start"].items()]))
    else:
        aus.append("Noch keine Kontakte mit Datum.")
    q = d["abschlussquote_90_tage"]
    aus.append(f"\nAbschlussquote, Gespräche der letzten 90 Tage: {q['abgeschlossen']} von {q['gespraeche']} "
               f"abgeschlossen ({prozent(q['quote'])}), {q['verloren']} verloren, {q['offen']} offen. Ziel Basis: 25 %.\n")

    aus.append("## Vergleich mit dem Finanzmodell")
    aus.append(tabelle(["Kennzahl", "Ist:", "Konservativ:", "Basis:", "Optimistisch:", "Einordnung"],
                       [[v["kennzahl"], v["ist"], *(f"{v['soll'][s]:.1f}" for s in SZENARIEN), v["einordnung"]]
                        for v in d["vergleich_modell"]]))
    aus.append(f"\nQuelle: {d['modellquelle']}. Erwartungswerte am Stichtag, anteilig im laufenden Monat; "
               "in den ersten Wochen wenig aussagekräftig.\n")

    aus.append("## Prüfpunkte")
    aus.append(tabelle(["Monat:", "Datum", "In Tagen:", "Messgrösse", "Ist:", "Regel", "Stand"],
                       [[p["monat"], p["datum"], p["in_tagen"], p["messgroesse"], p["ist"], p["regel"], p["stand"]]
                        for p in d["pruefpunkte"]]))
    aus.append("")

    if d["ziele_90_tage"]:
        z = d["ziele_90_tage"]
        aus.append(f"## 90-Tage-Ziele (Tag {z['tag']})")
        aus.append(tabelle(["Kennzahl", "Ist:", "Mindestens:", "Ziel:"],
                           [[r["kennzahl"], r["ist"], r["mindestens"], r["ziel"]] for r in z["zeilen"]]))
        aus.append("\nFallstudien und laufende Kosten stehen nicht in der Pipeline: separat nachführen.\n")

    aus.append("## Partner")
    if d["partner"]:
        aus.append(tabelle(["Partner", "Gemeldet:", "Gespräche:", "Abschlüsse:", "Letzte Meldung", "Aktiv", "Provision offen"],
                           [[n, p["gemeldet"], p["gespraeche"], p["abschluesse"], p["letzte_meldung"] or "–",
                             "ja" if p["aktiv"] else "nein",
                             ", ".join(p["provision_offen"]) or "–"] for n, p in d["partner"].items()]))
        offen = sum(len(p["provision_offen"]) for p in d["partner"].values())
        if offen:
            aus.append(f"\nProvision offen: {offen} × CHF {PROVISION_CHF}, fällig nach Abnahme und Zahlung der "
                       "Einrichtungsrechnung. Nach der Zahlung in «notizen» «Provision bezahlt JJJJ-MM-TT» eintragen.")
    else:
        aus.append("Noch keine Meldungen von Partnern.")
    aus.append(f"\nAktive Partner (Meldung in den letzten 90 Tagen): {d['aktive_partner']}.\n")

    aus.append("## Stunden")
    s = d["stunden"]
    if s is None:
        aus.append("Keine Datei business/privat/stunden.csv. Stunden dieser Woche beim Inhaber erfragen.\n")
    else:
        bereiche = ", ".join(f"{b} {zahl(v)}" for b, v in s["woche_nach_bereich"].items()) or "keine Einträge"
        aus.append(f"Diese Woche {zahl(s['woche'])} Stunden ({bereiche}). Schnitt der letzten 4 Wochen: "
                   f"{zahl(s['schnitt_4_wochen'])} pro Woche. Seit Start: {zahl(s['seit_start'])}.")
        aus.append("Modell pro Woche in diesem Monat: " + ", ".join(f"{k} {zahl(v)}" for k, v in s["budget_pro_woche"].items()) + ".")
        if s["pro_einrichtung"] is not None:
            aus.append(f"Stunden pro Einrichtung: {zahl(s['pro_einrichtung'])} (Annahme: 6).")
        for m in s["meldungen"]:
            aus.append(f"- {m}")
        aus.append("")

    b = d["kundenbetrieb"]
    if b is not None:
        aus.append("## Kundenbetrieb")
        aus.append(f"{b['vollstaendig_aktiv']} von {b['anzahl']} Kunden vollständig aktiv (ohne betreiber und demo). "
                   f"In der Pipeline auf «live»: {b['pipeline_live']}.")
        if b["probleme"]:
            aus.append("")
            aus.append(tabelle(["Kunde", "Workflows", "Zugangsdaten", "Formular"],
                               [[k["slug"], k["workflows"], k["zugangsdaten"], k["formular"]] for k in b["probleme"]]))
        aus.append("")

    aus.append("## Datenqualität")
    if d["datenqualitaet"]:
        aus.append(tabelle(["Zeile:", "Firma", "Meldung"],
                           [[m["zeile"], m["firma"], m["meldung"]] for m in d["datenqualitaet"]]))
    else:
        aus.append("Keine Auffälligkeiten.")
    return "\n".join(aus) + "\n"


# ------------------------------------------------------------------ Start

def main(argv=None) -> int:
    parser = argparse.ArgumentParser(description="Wochenauswertung aus Pipeline, Stunden und Kundenstatus.")
    parser.add_argument("--pipeline", type=Path, default=REPO / "business" / "pipeline.csv")
    parser.add_argument("--stunden", type=Path, default=REPO / "business" / "privat" / "stunden.csv")
    parser.add_argument("--modell", type=Path, default=REPO / "business" / "finanzmodell.xlsx")
    parser.add_argument("--status", type=Path, help="Ausgabe von «kunde.py status --formular» als Textdatei")
    parser.add_argument("--start", help="Starttag des Geschäfts, JJJJ-MM-TT (Standard: erster Erstkontakt)")
    parser.add_argument("--stichtag", help="JJJJ-MM-TT (Standard: heute)")
    parser.add_argument("--json", action="store_true", help="Zahlen als JSON statt als Bericht")
    args = parser.parse_args(argv)

    try:
        stichtag = datum_lesen(args.stichtag) if args.stichtag else date.today()
        if not isinstance(stichtag, date):
            raise Abbruch("--stichtag: Format JJJJ-MM-TT")
        spalten, zeilen, beispiele, _ = pipeline_laden(args.pipeline)
        if args.start:
            start = datum_lesen(args.start)
            if not isinstance(start, date):
                raise Abbruch("--start: Format JJJJ-MM-TT")
        else:
            daten = [z["_erstkontakt"] for z in zeilen if isinstance(z["_erstkontakt"], date)]
            start = min(daten) if daten else stichtag
        if start > stichtag:
            raise Abbruch("Der Start liegt nach dem Stichtag.")
        stunden, stunden_meldungen = stunden_laden(args.stunden)
        kunden = status_laden(args.status) if args.status else None
        modell, quelle = modell_laden(args.modell)
    except Abbruch as fehler:
        print(f"Abbruch: {fehler}", file=sys.stderr)
        return 2

    daten = auswerten(spalten, zeilen, stichtag, start, modell, quelle, stunden, stunden_meldungen, kunden)
    for nr in reversed(beispiele):
        daten["datenqualitaet"].insert(0, {"zeile": nr, "firma": "", "meldung": "Beispielzeile aus der Vorlage noch vorhanden (nicht mitgezählt)"})
    if args.json:
        print(json.dumps(daten, ensure_ascii=False, indent=2, default=str))
    else:
        print(markdown(daten), end="")
    return 0


if __name__ == "__main__":
    sys.exit(main())
