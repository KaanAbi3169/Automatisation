"""Tests für wochenreview.py mit erfundenen Daten.

  python3 .claude/skills/wochenreview/scripts/test_wochenreview.py
"""

import io
import json
import sys
import tempfile
import unittest
from contextlib import redirect_stdout
from datetime import date
from pathlib import Path

sys.path.insert(0, str(Path(__file__).resolve().parent))
import wochenreview as wr  # noqa: E402

KOPF = ("firma;ort;branche;kontaktperson;telefon_email;quelle;kanal;sterneintrag;erstkontakt;erstgespraech;"
        "abschluss;status;letzter_kontakt;naechster_schritt;faellig;partner;anfragen_pro_monat;notizen")

# Stichtag Sonntag 2027-03-14, Woche 08.03.–14.03.2027, Start 2027-01-11. Alle Betriebe erfunden.
ZEILEN = [
    "Muster Sanitär AG;Winterthur;Sanitär;;;Telefonverzeichnis;brief;nein;2027-01-11;;;kontaktiert;2027-01-11;;2027-01-18;;;BEISPIELZEILE, vor Gebrauch löschen",
    "Alpha Haustechnik AG;Winterthur;Heizung;;;Telefonverzeichnis;brief;nein;2027-01-12;2027-01-26;2027-02-02;live;2027-02-20;;;;80;",
    "Beta Elektro GmbH;Uster;Elektro;;;Telefonverzeichnis;brief;nein;2027-03-09;;;kontaktiert;2027-03-09;Nachfassen per Telefon;2027-03-16;;;",
    "Gamma Bau AG;Wil;Sanitär;;;Partner: Muster Treuhand;partner;ungeprueft;2027-02-20;2027-03-10;;offerte;2027-03-10;Offerte nachfassen;2027-03-12;Muster Treuhand;40;",
    "Delta Garage;Frauenfeld;Garage;;;Telefonverzeichnis;telefon;ja;2027-03-08;;;kontaktiert;2027-03-08;Rückruf;2027-03-20;;;",
    "Epsilon Plattenleger;Baden;Platten;;;Website-Formular;website;nein;2027-03-11;2027-03-11;2027-03-13;gewonnen;2027-03-13;Fragebogen;2027-03-18;;30;",
    "Zeta Dach AG;Wetzikon;Dach;;;Partner: Muster Treuhand;partner;nein;2027-01-20;2027-02-01;2027-02-10;live;2027-03-01;;;Muster Treuhand;60;Provision bezahlt 2027-03-01",
    "Eta Maler GmbH;Aarau;Maler;;;Partner: Web Atelier;partner;nein;2026-12-01;2026-12-10;;verloren;2026-12-15;;;Web Atelier;;kein Interesse",
    "Theta Storen;Zug;Storen;;;Telefonverzeichnis;brief;nein;14.03.2027;;;kontaktiert;14.03.2027;;;;;",
    "Iota Schreinerei;Chur;Schreinerei;;;Telefonverzeichnis;brief;;;;;neu;;;;;;",
    "Beta Elektro GmbH;Uster;Elektro;;;Telefonverzeichnis;brief;nein;2027-02-01;;;kontaktiert;2027-02-01;;2027-04-01;;;",
    "Kappa Kälte AG;Olten;Kälte;;;;verband;nein;2027-02-15;;;erstgespraech;2027-02-20;Demo zeigen;2027-03-25;;;",
    "Lambda Lüftung;Thun;Lüftung;;;Telefonverzeichnis;brief;nein;2027-04-01;;;kontaktiert;;;2027-04-08;;;",
    "My Metallbau;Sursee;Metall;;;Telefonverzeichnis;brief;nein;2027-03-01;;;kontaktiert;2027-03-01;;2027-03-20;;;kein Kontakt mehr gewünscht",
]

STUNDEN = """datum;stunden;bereich;notiz
2027-03-09;2,5;akquise;Briefe
2027-03-10;3;einrichtung;Epsilon
2027-03-12;1;betreuung;
2027-02-20;4;einrichtung;Zeta
2027-03-13;x;akquise;unlesbar
2027-03-11;1;marketing;falscher Bereich
"""

STATUS = """Kunde                  Workflows    Zugangsdaten   Formular
betreiber              2/2 aktiv    3/3            bereit (leere Testanfrage korrekt abgelehnt)
alpha-haustechnik      2/2 aktiv    3/3            bereit (leere Testanfrage korrekt abgelehnt)
zeta-dach              1/2 aktiv    3/3            HTTP 404

1 Kunde(n) nicht vollständig aktiv (pausiert oder unvollständig eingerichtet).
"""


class Wochenreview(unittest.TestCase):
    @classmethod
    def setUpClass(cls):
        cls.ordner = tempfile.TemporaryDirectory()
        o = Path(cls.ordner.name)
        (o / "pipeline.csv").write_bytes(("\ufeff" + KOPF + "\n" + "\n".join(ZEILEN) + "\n").encode("utf-8"))
        (o / "stunden.csv").write_text(STUNDEN, encoding="utf-8")
        (o / "status.txt").write_text(STATUS, encoding="utf-8")
        cls.pfade = o
        cls.d = cls.lauf("--json")

    @classmethod
    def tearDownClass(cls):
        cls.ordner.cleanup()

    @classmethod
    def lauf(cls, *extra, modell=None):
        o = cls.pfade
        argumente = ["--pipeline", str(o / "pipeline.csv"), "--stunden", str(o / "stunden.csv"),
                     "--status", str(o / "status.txt"), "--start", "2027-01-11", "--stichtag", "2027-03-14",
                     "--modell", str(modell or wr.REPO / "business" / "finanzmodell.xlsx"), *extra]
        puffer = io.StringIO()
        with redirect_stdout(puffer):
            code = wr.main(argumente)
        assert code == 0, code
        return json.loads(puffer.getvalue()) if "--json" in extra else puffer.getvalue()

    def test_grunddaten(self):
        d = self.d
        self.assertEqual(d["woche"], {"kw": 10, "jahr": 2027, "von": "2027-03-08", "bis": "2027-03-14"})
        self.assertEqual(d["modellmonat"], 3)
        self.assertEqual(d["betriebe"], 13)  # Beispielzeile nicht mitgezählt
        self.assertEqual(d["status"], {"neu": 1, "kontaktiert": 6, "erstgespraech": 1, "offerte": 1,
                                       "gewonnen": 1, "live": 2, "verloren": 1})

    def test_diese_woche(self):
        w = self.d["diese_woche"]
        self.assertEqual(w["summe"], {"kontakte": 4, "gespraeche": 2, "abschluesse": 1})
        self.assertEqual(w["nach_kanal"]["brief"], {"kontakte": 2, "gespraeche": 0, "abschluesse": 0})
        self.assertEqual(w["nach_kanal"]["partner"], {"kontakte": 0, "gespraeche": 1, "abschluesse": 0})
        self.assertEqual(w["nach_kanal"]["website"], {"kontakte": 1, "gespraeche": 1, "abschluesse": 1})

    def test_trichter_und_quote(self):
        t = self.d["trichter_seit_start"]
        self.assertEqual((t["brief"]["kontakte"], t["brief"]["gespraeche"], t["brief"]["abschluesse"]), (6, 1, 1))
        self.assertEqual((t["partner"]["kontakte"], t["partner"]["gespraeche"], t["partner"]["abschluesse"]), (3, 3, 1))
        self.assertNotIn("ohne Kanal", t)
        q = self.d["abschlussquote_90_tage"]
        self.assertEqual((q["gespraeche"], q["abgeschlossen"], q["verloren"], q["offen"]), (4, 3, 0, 1))
        self.assertAlmostEqual(q["quote"], 0.75)

    def test_faellig(self):
        self.assertEqual([(e["firma"], e["tage"]) for e in self.d["ueberfaellig"]], [("Gamma Bau AG", 2)])
        self.assertEqual([e["firma"] for e in self.d["naechste_7_tage"]],
                         ["Beta Elektro GmbH", "Epsilon Plattenleger", "Delta Garage", "My Metallbau"])

    def test_partner(self):
        p = self.d["partner"]
        self.assertEqual(p["Muster Treuhand"]["gemeldet"], 2)
        self.assertEqual(p["Muster Treuhand"]["abschluesse"], 1)
        self.assertTrue(p["Muster Treuhand"]["aktiv"])
        self.assertEqual(p["Muster Treuhand"]["provision_offen"], [])  # als bezahlt vermerkt
        self.assertFalse(p["Web Atelier"]["aktiv"])
        self.assertEqual(self.d["aktive_partner"], 1)

    def test_modellvergleich(self):
        v = {e["kennzahl"]: e for e in self.d["vergleich_modell"]}
        g = v["Erstgespräche seit Start"]
        self.assertEqual(g["ist"], 5)
        # Monat 3 läuft vom 11.03. bis 10.04.: am 14.03. sind 4 von 31 Tagen vorbei.
        self.assertAlmostEqual(g["soll"]["Basis"], 4 + 4 + 4 * 4 / 31, places=6)
        self.assertAlmostEqual(g["soll"]["Konservativ"], 2 + 2 + 2 * 4 / 31, places=6)
        self.assertEqual(g["einordnung"], "zwischen konservativ und Basis")
        k = v["Kunden unter Vertrag (gewonnen + live)"]
        self.assertEqual(k["ist"], 3)
        self.assertEqual(v["Abschlüsse seit Start"]["ist"], 3)

    def test_modell_standardwerte_wie_xlsx(self):
        xlsx = wr.modell_aus_xlsx(wr.REPO / "business" / "finanzmodell.xlsx")
        standard = wr.modell_standard()
        for s in wr.SZENARIEN:
            for reihe in ("gespraeche", "neu_kum", "kunden"):
                for a, b in zip(xlsx[s][reihe], standard[s][reihe]):
                    self.assertAlmostEqual(a, b, places=6, msg=f"{s} {reihe}")
        ohne = self.lauf("--json", modell=self.pfade / "fehlt.xlsx")
        self.assertIn("Standardwerte", ohne["modellquelle"])

    def test_pruefpunkte(self):
        p = self.d["pruefpunkte"][0]
        self.assertEqual((p["monat"], p["datum"], p["in_tagen"], p["ist"]), (3, "2027-04-11", 28, 5))
        self.assertEqual(p["stand"], "offen: noch 1 bis zur Mindestmarke, noch 7 bis Basis")
        self.assertEqual(self.d["ziele_90_tage"]["zeilen"][1]["ist"], 3)

    def test_stunden(self):
        s = self.d["stunden"]
        self.assertEqual(s["woche"], 7.5)
        self.assertEqual(s["woche_nach_bereich"]["akquise"], 2.5)
        self.assertEqual(s["seit_start"], 11.5)
        self.assertEqual(s["pro_einrichtung"], 2.3)
        self.assertEqual(len(s["meldungen"]), 2)

    def test_kundenbetrieb(self):
        b = self.d["kundenbetrieb"]
        self.assertEqual((b["anzahl"], b["vollstaendig_aktiv"], b["pipeline_live"]), (2, 1, 2))
        self.assertEqual([k["slug"] for k in b["probleme"]], ["zeta-dach"])

    def test_datenqualitaet(self):
        meldungen = [(m["firma"], m["meldung"]) for m in self.d["datenqualitaet"]]
        erwartet = [
            ("", "Beispielzeile"),
            ("Delta Garage", "UWG Art. 3 Abs. 1 lit. u"),
            ("Theta Storen", "kein Termin"),
            ("Iota Schreinerei", "Sterneintrag leer"),
            ("Beta Elektro GmbH", "doppelt"),
            ("Kappa Kälte AG", "Quelle fehlt"),
            ("Kappa Kälte AG", "«erstgespraech» fehlt"),
            ("Lambda Lüftung", "Zukunft"),
            ("My Metallbau", "kein Kontakt mehr"),
        ]
        for firma, teil in erwartet:
            self.assertTrue(any(f == firma and teil in m for f, m in meldungen), f"fehlt: {firma}: {teil}")
        # Partner-Kanal mit ungeprüftem Stern ist erlaubt (keine Werbung per Brief oder Telefon)
        self.assertFalse(any(f == "Gamma Bau AG" for f, _ in meldungen))
        self.assertEqual(len(meldungen), len(erwartet))

    def test_bericht(self):
        text = self.lauf()
        for teil in ("# Wochenauswertung KW 10/2027 (08.03.–14.03.2027)", "## Fällig", "Gamma Bau AG",
                     "## Vergleich mit dem Finanzmodell", "## Kundenbetrieb", "zeta-dach", "## Datenqualität"):
            self.assertIn(teil, text)
        self.assertNotIn("ß", text)

    def test_datum(self):
        self.assertEqual(wr.datum_lesen("2027-03-14"), date(2027, 3, 14))
        self.assertEqual(wr.datum_lesen("14.03.2027"), date(2027, 3, 14))
        self.assertIsNone(wr.datum_lesen(" "))
        self.assertEqual(wr.datum_lesen("März"), "ungueltig")
        self.assertEqual(wr.monate_addieren(date(2027, 1, 31), 1), date(2027, 2, 28))

    def test_fehlende_pipeline(self):
        with redirect_stdout(io.StringIO()), _still():
            code = wr.main(["--pipeline", str(self.pfade / "gibtsnicht.csv")])
        self.assertEqual(code, 2)


class _still:
    """stderr während eines erwarteten Abbruchs stummschalten."""

    def __enter__(self):
        self.alt, sys.stderr = sys.stderr, io.StringIO()

    def __exit__(self, *_):
        sys.stderr = self.alt


if __name__ == "__main__":
    unittest.main(verbosity=2)
