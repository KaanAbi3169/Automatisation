"""Tests für deploy/kunde.py ohne n8n und ohne Mailserver (Postfach-Attrappe im Speicher).

  python3 deploy/test_kunde.py
"""

import argparse
import datetime
import importlib.util
import imaplib
import io
import json
import subprocess
import tempfile
import unittest
from contextlib import redirect_stdout
from pathlib import Path

HIER = Path(__file__).resolve().parent
spec = importlib.util.spec_from_file_location("kunde", HIER / "kunde.py")
kunde = importlib.util.module_from_spec(spec)
spec.loader.exec_module(kunde)

MONATE = ["Jan", "Feb", "Mar", "Apr", "May", "Jun", "Jul", "Aug", "Sep", "Oct", "Nov", "Dec"]
HEUTE = datetime.date.today()
ALT = HEUTE - datetime.timedelta(days=40)
NEU = HEUTE - datetime.timedelta(days=5)


def als_datum(text):
    tag, monat, jahr = text.split("-")
    return datetime.date(int(jahr), MONATE.index(monat) + 1, int(tag))


class Postfach:
    """Versteht die IMAP-Befehle, die kunde.py benutzt. mails: {uid: (eingang, gelesen)}."""

    def __init__(self, mails, benutzer="ki-anna@anfrageklar.ch", passwort="geheim", ordner=("INBOX",)):
        self.mails = dict(mails)
        self.benutzer, self.passwort, self.ordner = benutzer, passwort, ordner
        self.markiert = set()
        self.befehle = []
        self.nur_lesen = None
        self.abgemeldet = False

    def login(self, benutzer, passwort):
        self.befehle.append(("LOGIN", benutzer))
        if (benutzer, passwort) != (self.benutzer, self.passwort):
            raise imaplib.IMAP4.error(b"[AUTHENTICATIONFAILED] Authentication failed.")
        return "OK", [b"Logged in"]

    def select(self, ordner, readonly=False):
        self.befehle.append(("SELECT", ordner, readonly))
        if ordner not in self.ordner:
            return "NO", [b"Mailbox doesn't exist"]
        self.nur_lesen = readonly
        return "OK", [str(len(self.mails)).encode()]

    def uid(self, befehl, *argumente):
        self.befehle.append(("UID", befehl, *argumente))
        if befehl == "SEARCH":
            kriterien = list(argumente)
            nur_ungelesen = kriterien[0] == "UNSEEN"
            if nur_ungelesen:
                kriterien.pop(0)
            assert kriterien[0] == "BEFORE" and len(kriterien) == 2, kriterien
            grenze = als_datum(kriterien[1])
            treffer = [uid for uid, (eingang, gelesen) in sorted(self.mails.items())
                       if eingang < grenze and not (nur_ungelesen and gelesen)]
            return "OK", [b" ".join(str(u).encode() for u in treffer)]
        if befehl == "STORE":
            assert not self.nur_lesen, "STORE im Nur-Lese-Modus"
            uids, aktion, flags = argumente
            assert (aktion, flags) == ("+FLAGS.SILENT", r"(\Deleted)"), argumente
            self.markiert.update(int(u) for u in uids.split(","))
            return "OK", [None]
        raise AssertionError(f"unerwarteter Befehl {befehl}")

    def expunge(self):
        assert not self.nur_lesen, "EXPUNGE im Nur-Lese-Modus"
        self.befehle.append(("EXPUNGE",))
        for uid in self.markiert:
            self.mails.pop(uid, None)
        self.markiert.clear()
        return "OK", [None]

    def logout(self):
        self.abgemeldet = True
        return "BYE", [b"Logging out"]

    def anzahl(self, befehl):
        return sum(1 for b in self.befehle if b[:2] == ("UID", befehl) or b[0] == befehl)


class Hilfsfunktionen(unittest.TestCase):
    def test_imap_datum_englisch_und_zweistellig(self):
        self.assertEqual(kunde.imap_datum(datetime.date(2026, 11, 8)), "08-Nov-2026")
        self.assertEqual(kunde.imap_datum(datetime.date(2027, 3, 31)), "31-Mar-2027")
        self.assertEqual(kunde.imap_datum(datetime.date(2027, 5, 1)), "01-May-2027")

    def test_json_liste_mit_protokollzeilen(self):
        ausgabe = 'Permissions 0644 for n8n settings file are too wide.\n[INFO] Start\n[{"id":"abc","data":{"x":1}}]\n'
        self.assertEqual(kunde.json_liste(ausgabe), [{"id": "abc", "data": {"x": 1}}])
        hübsch = 'Hinweis\n[\n  {\n    "id": "abc"\n  }\n]\n'
        self.assertEqual(kunde.json_liste(hübsch), [{"id": "abc"}])
        self.assertEqual(kunde.json_liste("No credentials found with specified filters"), [])

    def test_nur_eigene_postfaecher(self):
        konfig = {"server": {"domain": "anfrageklar.ch"},
                  "betreiber": {"absender": "KI-Posteingang <assistent@mail-anfrageklar.ch>"}}
        for benutzer in ("ki-anna@anfrageklar.ch", "KI-Anna@AnfrageKlar.CH", "ki@post.anfrageklar.ch",
                         "ki-anna@mail-anfrageklar.ch"):
            self.assertEqual(kunde.fremdes_postfach(benutzer, konfig), "", benutzer)
        for benutzer in ("info@anna-sanitaer.ch", "info@nichtanfrageklar.ch", "ki-anna", ""):
            self.assertIn("nie Postfächer des Kunden", kunde.fremdes_postfach(benutzer, konfig), benutzer)

    def test_verschluesselung_imap_nur_ssl(self):
        z = {"host": "mail.infomaniak.com", "sicherheit": "ssl"}
        kunde.pruefe_verschluesselung("imap", z)
        kunde.pruefe_verschluesselung("smtp", z)
        kunde.pruefe_verschluesselung("smtp", {**z, "sicherheit": "starttls"})
        with self.assertRaisesRegex(kunde.Abbruch, "STARTTLS"):
            kunde.pruefe_verschluesselung("imap", {**z, "sicherheit": "starttls"})
        for art in ("imap", "smtp"):
            with self.assertRaisesRegex(kunde.Abbruch, "localhost"):
                kunde.pruefe_verschluesselung(art, {**z, "sicherheit": "keine"})
            kunde.pruefe_verschluesselung(art, {"host": "127.0.0.1", "sicherheit": "keine"})
        with self.assertRaisesRegex(kunde.Abbruch, "unbekannt"):
            kunde.pruefe_verschluesselung("smtp", {**z, "sicherheit": "tls"})

    def test_mail_zugang_aus_antworten_wird_geprueft(self):
        imap = {"host": "mail.infomaniak.com", "user": "ki@anfrageklar.ch", "password": "x", "sicherheit": "starttls"}
        with self.assertRaises(kunde.Abbruch):
            kunde.mail_zugang("imap", {"imap": imap}, 993)
        z = kunde.mail_zugang("imap", {"imap": {**imap, "sicherheit": "ssl"}}, 993)
        self.assertEqual((z["port"], z["sicherheit"]), (993, "ssl"))

    def test_meldung_lesbar(self):
        self.assertEqual(kunde.meldung(imaplib.IMAP4.error(b"[AUTHENTICATIONFAILED] Authentication failed.")),
                         "[AUTHENTICATIONFAILED] Authentication failed.")
        self.assertEqual(kunde.meldung(KeyError("port")), "Angabe 'port' fehlt")
        self.assertIn("Connection refused", kunde.meldung(ConnectionRefusedError(111, "Connection refused")))

    def test_ordnername_mit_leerzeichen(self):
        self.assertEqual(kunde.imap_ordner("INBOX"), "INBOX")
        self.assertEqual(kunde.imap_ordner("INBOX/Anfragen"), "INBOX/Anfragen")
        self.assertEqual(kunde.imap_ordner('KI "Eingang"'), '"KI \\"Eingang\\""')


class PostfachAufraeumen(unittest.TestCase):
    STICHTAG = datetime.date(2026, 11, 18)

    def mails(self):
        return {1: (datetime.date(2026, 10, 2), True), 2: (datetime.date(2026, 11, 17), False),
                3: (datetime.date(2026, 11, 18), True), 4: (datetime.date(2026, 12, 1), False)}

    def test_loescht_gelesene_und_ungelesene_vor_dem_stichtag(self):
        p = Postfach(self.mails())
        self.assertEqual(kunde.postfach_aufraeumen(p, "INBOX", self.STICHTAG, trocken=False), (2, 1, 2))
        self.assertEqual(sorted(p.mails), [3, 4])  # Eingang am Stichtag bleibt
        self.assertIn(("UID", "SEARCH", "BEFORE", "18-Nov-2026"), p.befehle)
        self.assertEqual(p.anzahl("EXPUNGE"), 1)

    def test_probelauf_aendert_nichts(self):
        p = Postfach(self.mails())
        # meldet, was ein echter Lauf löschen würde und was danach bliebe
        self.assertEqual(kunde.postfach_aufraeumen(p, "INBOX", self.STICHTAG, trocken=True), (2, 1, 2))
        self.assertEqual(sorted(p.mails), [1, 2, 3, 4])
        self.assertIn(("SELECT", "INBOX", True), p.befehle)
        self.assertEqual(p.anzahl("STORE") + p.anzahl("EXPUNGE"), 0)

    def test_nichts_zu_loeschen(self):
        p = Postfach({1: (datetime.date(2026, 12, 1), True)})
        self.assertEqual(kunde.postfach_aufraeumen(p, "INBOX", self.STICHTAG, trocken=False), (0, 0, 1))
        self.assertEqual(p.anzahl("STORE") + p.anzahl("EXPUNGE"), 0)

    def test_grosse_mengen_in_stapeln(self):
        p = Postfach({uid: (datetime.date(2026, 1, 5), True) for uid in range(1, 1202)})
        self.assertEqual(kunde.postfach_aufraeumen(p, "INBOX", self.STICHTAG, trocken=False), (1201, 0, 0))
        self.assertEqual(p.anzahl("STORE"), 3)
        self.assertEqual(p.mails, {})

    def test_ordner_fehlt(self):
        with self.assertRaisesRegex(imaplib.IMAP4.error, "Anfragen"):
            kunde.postfach_aufraeumen(Postfach(self.mails()), "Anfragen", self.STICHTAG, trocken=False)


class N8nAttrappe:
    def __init__(self, zugaenge):
        self.zugaenge_daten = zugaenge  # id -> data

    def zugaenge(self):
        return set(self.zugaenge_daten)

    def imap_zugang(self, zugang_id):
        return self.zugaenge_daten[zugang_id]


class AufraeumenBefehl(unittest.TestCase):
    """Ganzer Befehl über mehrere Kunden: wer wird geleert, wer übersprungen, was steht im Protokoll."""

    def setUp(self):
        self.ordner = tempfile.TemporaryDirectory()
        self.kunden = Path(self.ordner.name)
        self.alt_kunden, self.alt_verbinden = kunde.KUNDEN, kunde.imap_verbinden
        kunde.KUNDEN = self.kunden
        self.postfaecher = {}
        kunde.imap_verbinden = lambda host, port, mit_ssl: self.postfaecher[host]

    def tearDown(self):
        kunde.KUNDEN, kunde.imap_verbinden = self.alt_kunden, self.alt_verbinden
        self.ordner.cleanup()

    def kunde_anlegen(self, slug, imap_id=None):
        (self.kunden / slug).mkdir()
        zugaenge = [{"zweck": "claude", "typ": "httpHeaderAuth", "id": f"c{slug:0>15}"[:16], "name": "Claude"}]
        if imap_id:
            zugaenge.append({"zweck": "imap", "typ": "imap", "id": imap_id, "name": f"IMAP ({slug})"})
        (self.kunden / slug / "build.json").write_text(json.dumps({"zugangsdaten": zugaenge}), encoding="utf-8")
        konfig = {"kanaele": {"email": bool(imap_id), "email_postfach": "INBOX"}, "server": {"domain": "anfrageklar.ch"},
                  "betreiber": {"absender": "KI-Posteingang <assistent@anfrageklar.ch>"}}
        (self.kunden / slug / "konfig.json").write_text(json.dumps(konfig), encoding="utf-8")

    def lauf(self, n8n, kunde_slug=None, trocken=False):
        ausgabe = io.StringIO()
        fehler = None
        with redirect_stdout(ausgabe):
            try:
                kunde.aufraeumen(n8n, argparse.Namespace(kunde=kunde_slug, tage=30, trocken=trocken))
            except kunde.Abbruch as abbruch:
                fehler = str(abbruch)
        return ausgabe.getvalue(), fehler

    def test_mehrere_kunden(self):
        self.kunde_anlegen("anna", "aaaaaaaaaaaaaaa1")
        self.kunde_anlegen("bruno", "bbbbbbbbbbbbbbb1")   # versehentlich Postfach des Kunden angebunden
        self.kunde_anlegen("carla")                       # nur Formular
        self.kunde_anlegen("dora", "ddddddddddddddd1")    # noch nicht ausgerollt
        self.kunde_anlegen("emil", "eeeeeeeeeeeeeee1")    # Zugang ohne SSL
        self.postfaecher["imap.anna"] = Postfach({1: (ALT, True), 2: (ALT, False), 3: (NEU, True)})
        self.postfaecher["imap.bruno"] = Postfach({1: (ALT, True)}, benutzer="info@bruno-ag.ch")
        n8n = N8nAttrappe({
            "aaaaaaaaaaaaaaa1": {"host": "imap.anna", "port": 993, "secure": True, "user": "ki-anna@anfrageklar.ch",
                                 "password": "geheim"},
            "bbbbbbbbbbbbbbb1": {"host": "imap.bruno", "port": 993, "secure": True, "user": "info@bruno-ag.ch",
                                 "password": "geheim"},
            "eeeeeeeeeeeeeee1": {"host": "mail.anfrageklar.ch", "port": 143, "secure": False,
                                 "user": "ki-emil@anfrageklar.ch", "password": "geheim"},
        })
        ausgabe, fehler = self.lauf(n8n)
        self.assertIn("anna: 2 gelöscht, davon 1 nie abgerufen (pausiert oder Abruf gestört?), 1 bleibt\n", ausgabe)
        self.assertEqual(sorted(self.postfaecher["imap.anna"].mails), [3])
        self.assertTrue(self.postfaecher["imap.anna"].abgemeldet)
        self.assertIn("bruno: übersprungen, info@bruno-ag.ch liegt nicht auf deiner Domain", ausgabe)
        self.assertEqual(sorted(self.postfaecher["imap.bruno"].mails), [1])  # nie verbunden, nichts gelöscht
        self.assertEqual(self.postfaecher["imap.bruno"].befehle, [])
        self.assertNotIn("carla", ausgabe)
        self.assertIn("dora: übersprungen, IMAP-Zugang fehlt in n8n", ausgabe)
        self.assertIn("emil: übersprungen, Zugang ohne SSL", ausgabe)
        self.assertEqual(fehler, "2 KI-Postfach/Postfächer nicht aufgeräumt (siehe oben).")

    def test_einzelner_kunde_und_probelauf(self):
        self.kunde_anlegen("anna", "aaaaaaaaaaaaaaa1")
        self.postfaecher["imap.anna"] = Postfach({1: (ALT, True), 2: (NEU, False), 3: (NEU, True)})
        n8n = N8nAttrappe({"aaaaaaaaaaaaaaa1": {"host": "imap.anna", "port": 993, "secure": True,
                                                "user": "ki-anna@anfrageklar.ch", "password": "geheim"}})
        ausgabe, fehler = self.lauf(n8n, "anna", trocken=True)
        self.assertIsNone(fehler)
        self.assertIn("Probelauf", ausgabe)
        self.assertIn("anna: 1 zu löschen, 2 bleiben\n", ausgabe)
        self.assertEqual(sorted(self.postfaecher["imap.anna"].mails), [1, 2, 3])

    def test_falsches_passwort_und_fehlender_kanal(self):
        self.kunde_anlegen("anna", "aaaaaaaaaaaaaaa1")
        self.kunde_anlegen("carla")
        self.postfaecher["imap.anna"] = Postfach({1: (ALT, True)})
        n8n = N8nAttrappe({"aaaaaaaaaaaaaaa1": {"host": "imap.anna", "port": 993, "secure": True,
                                                "user": "ki-anna@anfrageklar.ch", "password": "alt"}})
        ausgabe, fehler = self.lauf(n8n, "anna")
        self.assertIn("anna: FEHLER [AUTHENTICATIONFAILED] Authentication failed.", ausgabe)
        self.assertIsNotNone(fehler)
        self.assertTrue(self.postfaecher["imap.anna"].abgemeldet)
        ausgabe, fehler = self.lauf(n8n, "carla")
        self.assertIn("carla: kein E-Mail-Kanal", ausgabe)
        self.assertIsNone(fehler)


class ZugangAusN8n(unittest.TestCase):
    def n8n_mit_ausgabe(self, stdout, code=0):
        n8n = kunde.N8n(HIER / "docker-compose.yml", lokal=True)
        n8n.aufrufe = []

        def cli(*argumente, pruefen=True):
            n8n.aufrufe.append(argumente)
            return subprocess.CompletedProcess(argumente, code, stdout=stdout, stderr="")
        n8n.cli = cli
        return n8n

    def test_liest_nur_den_gesuchten_zugang(self):
        daten = {"user": "ki@anfrageklar.ch", "password": "geheim", "host": "mail.infomaniak.com", "port": 993,
                 "secure": True}
        n8n = self.n8n_mit_ausgabe("Hinweis\n" + json.dumps([{"id": "c44bb93ce6d04c44", "data": daten}]))
        self.assertEqual(n8n.imap_zugang("c44bb93ce6d04c44"), daten)
        self.assertEqual(n8n.aufrufe, [("export:credentials", "--id=c44bb93ce6d04c44", "--decrypted")])

    def test_fehlender_zugang(self):
        with self.assertRaises(kunde.Abbruch):
            self.n8n_mit_ausgabe("No credentials found", code=1).imap_zugang("c44bb93ce6d04c44")
        with self.assertRaises(kunde.Abbruch):
            self.n8n_mit_ausgabe(json.dumps([{"id": "anderer0000000000", "data": {}}])).imap_zugang("c44bb93ce6d04c44")


if __name__ == "__main__":
    unittest.main(verbosity=2)
