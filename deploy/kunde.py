#!/usr/bin/env python3
"""Kunden auf dem Server verwalten: einspielen, Zugangsdaten setzen, Status prüfen, pausieren, aufräumen.

Auf dem Server (nach setup.sh), im Repository-Ordner:
  sudo python3 deploy/kunde.py ausrollen musterfirma      # neu einrichten oder nach Änderungen aktualisieren
  sudo python3 deploy/kunde.py zugangsdaten musterfirma   # Zugangsdaten neu setzen (z. B. Passwort geändert)
  sudo python3 deploy/kunde.py status                     # alle Kunden: aktiv? Zugangsdaten vorhanden?
  sudo python3 deploy/kunde.py pausieren musterfirma      # pausiert oder gekündigt: Workflows ausschalten
  sudo python3 deploy/kunde.py aufraeumen --trocken       # KI-Postfächer: was die Nacht löschen würde
                                                          # (läuft täglich per Cron: Mails älter als 30 Tage)

Die Kundenordner sind nicht im Repository. Vorher von deinem Rechner kopieren:
  scp -r automation/kunden/musterfirma root@SERVER:/opt/anfrageklar/automation/kunden/

Zugangsdaten werden unsichtbar abgefragt, vor dem Speichern getestet und nur in n8n
gespeichert (verschlüsselt). Sie landen nie im Repository, in der Shell-History oder in Logs.

Für Tests ohne Docker: --lokal führt den Befehl "n8n" aus dem PATH aus,
--antworten DATEI liefert die Eingaben, --basis-url ersetzt die öffentliche Adresse.
"""
import argparse
import datetime
import email.utils
import getpass
import imaplib
import importlib.util
import json
import os
import re
import smtplib
import ssl
import subprocess
import sys
import tempfile
import time
import urllib.error
import urllib.parse
import urllib.request
from pathlib import Path

HIER = Path(__file__).resolve().parent
REPO = HIER.parent
KUNDEN = REPO / "automation" / "kunden"
# Platzhalter aus der Vorlage, die vor dem Live-Gang ersetzt sein müssen
PLATZHALTER = re.compile(r"example\.(ch|com|org|net)\b|\.example\b|musterfirma|000 00 00", re.IGNORECASE)
WARTEZEIT = 90  # Sekunden, bis eine Änderung in einem laufenden n8n wirkt
# Unverschlüsselte Mail-Verbindungen nur für Tests auf dem eigenen Rechner (AVV Anhang 1: IMAP und SMTP mit TLS)
LOKAL = {"localhost", "127.0.0.1", "::1"}
MONATE = ("Jan", "Feb", "Mar", "Apr", "May", "Jun", "Jul", "Aug", "Sep", "Oct", "Nov", "Dec")
STAPEL = 500  # Mails pro Löschbefehl


class Abbruch(Exception):
    pass


# ---------------------------------------------------------------- n8n

class N8n:
    """Führt n8n-Befehle im Docker-Container aus (Server) oder direkt (--lokal, für Tests)."""

    def __init__(self, compose: Path, lokal: bool):
        self.lokal = lokal
        self.compose = ["docker", "compose", "--project-directory", str(compose.parent), "-f", str(compose)]

    def _lauf(self, befehl, eingabe=None, pruefen=True):
        ergebnis = subprocess.run(befehl, input=eingabe, capture_output=True, text=True)
        if pruefen and ergebnis.returncode != 0:
            zeilen = (ergebnis.stderr.strip() or ergebnis.stdout.strip()).splitlines()[-4:]
            raise Abbruch("n8n-Befehl fehlgeschlagen: " + " ".join(befehl[-2:]) + "\n    " + "\n    ".join(zeilen))
        return ergebnis

    def warte_bis_bereit(self, sekunden=180):
        """n8n-Befehle erst starten, wenn n8n fertig gestartet ist (Datenbank migriert), sonst stören sie sich."""
        ende = time.monotonic() + sekunden
        while True:
            if self.lokal:
                url = f"http://127.0.0.1:{os.environ.get('N8N_PORT', '5678')}/healthz/readiness"
                try:
                    with urllib.request.urlopen(url, timeout=5) as antwort:
                        if antwort.status == 200:
                            return
                except (urllib.error.URLError, OSError):
                    pass
            else:
                js = ("fetch('http://127.0.0.1:5678/healthz/readiness')"
                      ".then((r) => process.exit(r.ok ? 0 : 1), () => process.exit(1))")
                if self._lauf([*self.compose, "exec", "-T", "n8n", "node", "-e", js], pruefen=False).returncode == 0:
                    return
            if time.monotonic() >= ende:
                raise Abbruch("n8n ist nicht bereit. Läuft es? (docker compose ps, docker compose logs n8n)")
            time.sleep(3)

    def cli(self, *argumente, pruefen=True):
        befehl = ["n8n", *argumente] if self.lokal else [*self.compose, "exec", "-T", "n8n", "n8n", *argumente]
        return self._lauf(befehl, pruefen=pruefen)

    def mit_datei(self, inhalt: str, aufruf):
        """Legt inhalt als Datei (Rechte 600) dort ab, wo n8n sie lesen kann, ruft aufruf(pfad) auf, löscht sie danach."""
        if self.lokal:
            fd, name = tempfile.mkstemp(suffix=".json")
            pfad = Path(name)
            try:
                with os.fdopen(fd, "w", encoding="utf-8") as datei:
                    datei.write(inhalt)
                return aufruf(str(pfad))
            finally:
                pfad.write_bytes(b"\0" * pfad.stat().st_size)
                pfad.unlink()
        pfad = f"/home/node/.n8n/import-{os.getpid()}-{time.monotonic_ns()}.json"
        self._lauf([*self.compose, "exec", "-T", "n8n", "sh", "-c", f"umask 077; cat > {pfad}"], eingabe=inhalt)
        try:
            return aufruf(pfad)
        finally:
            self._lauf([*self.compose, "exec", "-T", "n8n", "rm", "-f", pfad], pruefen=False)

    def zugaenge(self) -> set:
        """IDs aller gespeicherten Zugangsdaten (n8n gibt sie verschlüsselt aus; nur die IDs werden gelesen)."""
        ergebnis = self.cli("export:credentials", "--all", pruefen=False)
        if ergebnis.returncode != 0:
            return set()  # noch keine Zugangsdaten gespeichert
        return set(re.findall(r'"id"\s*:\s*"([A-Za-z0-9]{16})"', ergebnis.stdout))

    def imap_zugang(self, zugang_id: str) -> dict:
        """Liest einen gespeicherten IMAP-Zugang entschlüsselt. Er bleibt im Speicher, nie in einer Datei."""
        ergebnis = self.cli("export:credentials", f"--id={zugang_id}", "--decrypted", pruefen=False)
        if ergebnis.returncode == 0:
            for eintrag in json_liste(ergebnis.stdout):
                if isinstance(eintrag, dict) and eintrag.get("id") == zugang_id and isinstance(eintrag.get("data"), dict):
                    return eintrag["data"]
        raise Abbruch(f"IMAP-Zugang {zugang_id} lässt sich nicht aus n8n lesen")

    def aktive_workflows(self) -> set:
        ausgabe = self.cli("list:workflow", "--active=true", "--onlyId").stdout
        return {z.strip() for z in ausgabe.splitlines() if re.fullmatch(r"[A-Za-z0-9]{16}", z.strip())}


# ---------------------------------------------------------------- Eingaben

def frage(text, vorgabe=None, geheim=False):
    hinweis = f" [{vorgabe}]" if vorgabe not in (None, "") else ""
    while True:
        wert = getpass.getpass(f"{text}: ") if geheim else input(f"{text}{hinweis}: ").strip()
        if not wert and vorgabe is not None:
            return vorgabe
        if wert:
            return wert
        print("  Bitte einen Wert eingeben.")


def mail_zugang(art, antworten, standard_port):
    a = antworten.get(art)
    if a:
        z = {"host": a["host"], "port": int(a.get("port", standard_port)), "user": a["user"],
             "password": a["password"], "sicherheit": a.get("sicherheit", "ssl")}
    else:
        zweck = "Versand der Freigabe-Mails" if art == "smtp" else "Postfach, in das Anfragen weitergeleitet werden"
        print(f"\n{art.upper()}-Zugang ({zweck}; Angaben des Mail-Anbieters, z. B. Infomaniak, Hostpoint, cyon)")
        host = frage("  Server (z. B. mail.infomaniak.com)")
        if art == "imap":
            print("  Verschlüsselung: SSL (n8n ruft Postfächer nur mit SSL ab)")
            sicherheit = "ssl"
        else:
            sicherheit = ""
            while sicherheit not in ("ssl", "starttls", "keine"):
                sicherheit = frage("  Verschlüsselung: ssl (empfohlen) oder starttls", "ssl").lower()
        port = int(frage("  Port", str(standard_port if sicherheit == "ssl" else 587)))
        user = frage("  Benutzername (meist die volle E-Mail-Adresse)")
        password = frage("  Passwort", geheim=True)
        z = {"host": host, "port": port, "user": user, "password": password, "sicherheit": sicherheit}
    pruefe_verschluesselung(art, z)
    return z


def pruefe_verschluesselung(art, z):
    """AVV Anhang 1: IMAP und SMTP nur mit TLS. Unverschlüsselt nur für Tests auf dem eigenen Rechner."""
    if z["sicherheit"] not in ("ssl", "starttls", "keine"):
        raise Abbruch(f"{art.upper()}: Verschlüsselung {z['sicherheit']!r} unbekannt (ssl, starttls oder keine)")
    if art == "imap" and z["sicherheit"] == "starttls":
        # n8n baut eine IMAP-Verbindung ohne SSL nie per STARTTLS um: die Mails kämen unverschlüsselt
        raise Abbruch("IMAP: STARTTLS geht nicht. n8n ruft Postfächer nur mit SSL ab (meist Port 993), "
                      "sonst liefe die Verbindung unverschlüsselt.")
    if z["sicherheit"] == "keine" and z["host"] not in LOKAL:
        raise Abbruch(f"{art.upper()}: unverschlüsselt nur für Tests mit localhost. Für {z['host']} "
                      + ("ssl oder starttls wählen." if art == "smtp" else "ssl wählen."))


def pruefe_smtp(z):
    kontext = ssl.create_default_context()
    if z["sicherheit"] == "ssl":
        with smtplib.SMTP_SSL(z["host"], z["port"], timeout=20, context=kontext) as s:
            s.login(z["user"], z["password"])
    else:
        with smtplib.SMTP(z["host"], z["port"], timeout=20) as s:
            if z["sicherheit"] == "starttls":
                s.starttls(context=kontext)
            s.login(z["user"], z["password"])


def imap_verbinden(host, port, mit_ssl):
    """Wie n8n: SSL (meist Port 993) oder, nur für Tests, unverschlüsselt. n8n nutzt beim Abruf kein STARTTLS."""
    if mit_ssl:
        return imaplib.IMAP4_SSL(host, port, ssl_context=ssl.create_default_context(), timeout=30)
    return imaplib.IMAP4(host, port, timeout=30)


def imap_abmelden(verbindung):
    try:
        verbindung.logout()
    except (OSError, imaplib.IMAP4.error):
        pass


def imap_ordner(name):
    """Ordnername für SELECT, mit Anführungszeichen, wenn er Leer- oder Sonderzeichen enthält."""
    if re.fullmatch(r"[A-Za-z0-9._/-]+", name):
        return name
    return '"' + name.replace("\\", "\\\\").replace('"', '\\"') + '"'


def pruefe_imap(z, postfach):
    verbindung = imap_verbinden(z["host"], z["port"], z["sicherheit"] == "ssl")
    try:
        verbindung.login(z["user"], z["password"])
        status, _ = verbindung.select(imap_ordner(postfach), readonly=True)
        if status != "OK":
            raise imaplib.IMAP4.error(f"Ordner {postfach!r} nicht gefunden")
    finally:
        imap_abmelden(verbindung)


def meldung(fehler):
    """Fehlermeldung lesbar machen: imaplib liefert die Antwort des Servers als Bytes."""
    if isinstance(fehler, KeyError):
        return f"Angabe {fehler.args[0]!r} fehlt"
    if any(isinstance(a, bytes) for a in fehler.args):
        return " ".join(a.decode(errors="replace") if isinstance(a, bytes) else str(a) for a in fehler.args)
    return str(fehler) or type(fehler).__name__


def n8n_eintrag(eintrag, wert):
    typ = eintrag["typ"]
    if typ == "httpHeaderAuth":
        daten = {"name": "x-api-key", "value": wert}
    elif typ == "smtp":
        daten = {"user": wert["user"], "password": wert["password"], "host": wert["host"], "port": wert["port"],
                 "secure": wert["sicherheit"] == "ssl", "disableStartTls": wert["sicherheit"] == "keine"}
    else:  # imap
        daten = {"user": wert["user"], "password": wert["password"], "host": wert["host"], "port": wert["port"],
                 "secure": wert["sicherheit"] == "ssl"}
    return {"id": eintrag["id"], "name": eintrag["name"], "type": typ, "data": daten}


def zugangsdaten_speichern(n8n, manifest, konfig, eintraege, args):
    antworten = json.loads(Path(args.antworten).read_text(encoding="utf-8")) if args.antworten else {}
    werte = {}
    for eintrag in eintraege:
        zweck = eintrag["zweck"]
        if zweck == "claude":
            schluessel = antworten.get("claude") or frage(
                "\nClaude-API-Schlüssel (console.anthropic.com > API Keys; eigener Workspace pro Kunde mit Ausgabenlimit)",
                geheim=True)
            if not schluessel.startswith("sk-ant-"):
                print("  Hinweis: Claude-Schlüssel beginnen normalerweise mit 'sk-ant-'.")
            werte[zweck] = schluessel
            continue
        werte[zweck] = mail_zugang(zweck, antworten, 465 if zweck == "smtp" else 993)
        if args.ohne_pruefung:
            continue
        try:
            if zweck == "smtp":
                pruefe_smtp(werte[zweck])
            else:
                pruefe_imap(werte[zweck], konfig["kanaele"]["email_postfach"])
            print(f"  {zweck.upper()}-Login erfolgreich.")
        except (OSError, smtplib.SMTPException, imaplib.IMAP4.error) as fehler:
            raise Abbruch(f"{zweck.upper()}-Login fehlgeschlagen: {meldung(fehler)}\n"
                          "  Nichts gespeichert. Angaben prüfen und erneut starten.")
    inhalt = json.dumps([n8n_eintrag(e, werte[e["zweck"]]) for e in eintraege], ensure_ascii=False)
    n8n.mit_datei(inhalt, lambda pfad: n8n.cli("import:credentials", f"--input={pfad}"))
    print(f"  {len(eintraege)} Zugangsdaten verschlüsselt in n8n gespeichert.")


# ---------------------------------------------------------------- Prüfungen

def platzhalter(wert, pfad=""):
    """Findet Platzhalter aus der Vorlage (example.ch, Musterfirma, 000 00 00) in der Konfiguration."""
    if isinstance(wert, dict):
        return [f for k, v in wert.items() for f in platzhalter(v, f"{pfad}.{k}" if pfad else k)]
    if isinstance(wert, list):
        return [f for i, v in enumerate(wert) for f in platzhalter(v, f"{pfad}[{i}]")]
    treffer = PLATZHALTER.search(wert) if isinstance(wert, str) else None
    if treffer:
        einzeilig = wert.replace("\n", " ")
        return [f"{pfad}: …{einzeilig[max(0, treffer.start() - 25):treffer.end() + 25]}…"]
    return []


def formular_bereit(url, sekunden):
    """Schickt eine leere Anfrage. Antwort 400 mit Fehlerliste heisst: Formular-Workflow läuft (kostet nichts)."""
    ende = time.monotonic() + sekunden
    letzter = ""
    while True:
        anfrage = urllib.request.Request(url, data=b"{}", method="POST", headers={"Content-Type": "application/json"})
        try:
            with urllib.request.urlopen(anfrage, timeout=15) as antwort:
                letzter = f"HTTP {antwort.status}"
        except urllib.error.HTTPError as fehler:
            if fehler.code == 400 and b"fehler" in fehler.read():
                return True, "bereit (leere Testanfrage korrekt abgelehnt)"
            letzter = f"HTTP {fehler.code}"
        except (urllib.error.URLError, OSError) as fehler:
            letzter = f"nicht erreichbar ({getattr(fehler, 'reason', fehler)})"
        if time.monotonic() >= ende:
            return False, letzter
        time.sleep(3)


def lade_build():
    pfad = REPO / "automation" / "n8n" / "build_workflows.py"
    spec = importlib.util.spec_from_file_location("build_workflows", pfad)
    modul = importlib.util.module_from_spec(spec)
    spec.loader.exec_module(modul)
    return modul


def lade_manifest(slug):
    pfad = KUNDEN / slug / "build.json"
    if not pfad.exists():
        raise Abbruch(f"{pfad.relative_to(REPO)} fehlt. Zuerst: sudo python3 deploy/kunde.py ausrollen {slug}")
    return json.loads(pfad.read_text(encoding="utf-8"))


def formular_url(manifest, basis):
    url = manifest.get("webhook_url")
    if url and basis:
        url = basis.rstrip("/") + urllib.parse.urlsplit(url).path
    return url


# ---------------------------------------------------------------- KI-Postfächer aufräumen

def json_liste(text):
    """Findet die JSON-Liste in einer Ausgabe von n8n, auch wenn Protokollzeilen davor stehen."""
    dekoder = json.JSONDecoder()
    for treffer in re.finditer(r"^\s*\[", text, re.MULTILINE):
        try:
            wert, _ = dekoder.raw_decode(text, treffer.end() - 1)
        except json.JSONDecodeError:
            continue
        if isinstance(wert, list):
            return wert
    return []


def imap_datum(tag):
    """Datum für IMAP SEARCH (RFC 3501), unabhängig von der Spracheinstellung: 18-Nov-2026."""
    return f"{tag.day:02d}-{MONATE[tag.month - 1]}-{tag.year}"


def fremdes_postfach(benutzer, konfig):
    """Gibt den Grund zurück, warum ein Postfach nicht geleert wird, sonst "".

    Geleert werden nur KI-Postfächer auf der eigenen Domain (server.domain oder Domain des Absenders),
    nie ein Postfach des Kunden, auch wenn es versehentlich angebunden wurde."""
    absender = email.utils.parseaddr(konfig.get("betreiber", {}).get("absender", ""))[1]
    eigene = {konfig.get("server", {}).get("domain", ""), absender.rpartition("@")[2] if "@" in absender else ""}
    eigene = {d.strip().lower() for d in eigene if d.strip()}
    domain = benutzer.rpartition("@")[2].strip().lower() if "@" in benutzer else ""
    if domain and any(domain == d or domain.endswith("." + d) for d in eigene):
        return ""
    return (f"{benutzer or 'Benutzername fehlt'} liegt nicht auf deiner Domain ({', '.join(sorted(eigene)) or '?'}). "
            "Geleert werden nur eigene KI-Postfächer, nie Postfächer des Kunden.")


def imap_uids(verbindung, *kriterien):
    status, daten = verbindung.uid("SEARCH", *kriterien)
    if status != "OK":
        raise imaplib.IMAP4.error(f"Suche fehlgeschlagen: {daten!r}")
    return (daten[0] or b"").split() if daten else []


def postfach_aufraeumen(verbindung, postfach, stichtag, trocken):
    """Löscht alle Mails, die vor dem Stichtag eingegangen sind, gelesen oder nicht. Es sind Kopien:
    das Original liegt beim Kunden. Gibt (gelöscht bzw. zu löschen, davon nie abgerufen, danach verbleibend)
    zurück; der Probelauf meldet dieselben Zahlen wie ein echter Lauf, ohne etwas zu ändern."""
    status, daten = verbindung.select(imap_ordner(postfach), readonly=trocken)
    if status != "OK":
        raise imaplib.IMAP4.error(f"Ordner {postfach!r} nicht gefunden")
    gesamt = int(daten[0] or 0)
    datum = imap_datum(stichtag)  # BEFORE vergleicht das Eingangsdatum im Postfach
    alt = imap_uids(verbindung, "BEFORE", datum)
    ungelesen = imap_uids(verbindung, "UNSEEN", "BEFORE", datum)
    if alt and not trocken:
        for start in range(0, len(alt), STAPEL):
            uids = b",".join(alt[start:start + STAPEL]).decode()
            status, daten = verbindung.uid("STORE", uids, "+FLAGS.SILENT", r"(\Deleted)")
            if status != "OK":
                raise imaplib.IMAP4.error(f"Markieren fehlgeschlagen: {daten!r}")
        status, daten = verbindung.expunge()
        if status != "OK":
            raise imaplib.IMAP4.error(f"Löschen fehlgeschlagen: {daten!r}")
    return len(alt), len(ungelesen), gesamt - len(alt)


# ---------------------------------------------------------------- Befehle

def ausrollen(n8n, args):
    slug = args.kunde
    bw = lade_build()
    try:
        konfig = bw.lade_konfig(slug)
    except bw.KonfigFehler as fehler:
        raise Abbruch(str(fehler)) from None
    funde = platzhalter(konfig)
    if funde and not args.platzhalter_ok:
        raise Abbruch("konfig.json enthält noch Platzhalter aus der Vorlage:\n  - " + "\n  - ".join(funde)
                      + "\n  Ersetzen und erneut starten (nur für Tests: --platzhalter-ok).")
    print(f"Kunde: {konfig['kunde']['firmenname']} ({slug})")
    print("1/4 Workflows bauen")
    bw.schreibe(slug, bw.baue(slug, konfig))
    manifest = lade_manifest(slug)

    print("2/4 Workflows in n8n einspielen")
    for wf in manifest["workflows"]:
        inhalt = (KUNDEN / slug / wf["datei"]).read_text(encoding="utf-8")
        n8n.mit_datei(inhalt, lambda pfad: n8n.cli("import:workflow", f"--input={pfad}"))
        print(f"  eingespielt: {wf['name']}")

    print("3/4 Zugangsdaten")
    vorhanden = n8n.zugaenge()
    fehlend = [z for z in manifest["zugangsdaten"] if z["id"] not in vorhanden]
    if fehlend:
        print("  Fehlend: " + ", ".join(z["name"] for z in fehlend))
        zugangsdaten_speichern(n8n, manifest, konfig, fehlend, args)
    else:
        print("  Alle vorhanden (ändern mit: kunde.py zugangsdaten " + slug + ")")

    print("4/4 Veröffentlichen und prüfen")
    for wf in manifest["workflows"]:  # Fehler-Workflow zuerst: er meldet Fehler nur, wenn er veröffentlicht ist
        if wf["veroeffentlichen"]:
            n8n.cli("publish:workflow", f"--id={wf['id']}")
    aktiv = n8n.aktive_workflows()
    fehlt = [wf["name"] for wf in manifest["workflows"] if wf["veroeffentlichen"] and wf["id"] not in aktiv]
    if fehlt:
        raise Abbruch("Nicht veröffentlicht: " + ", ".join(fehlt))
    print("  Veröffentlicht: " + ", ".join(wf["name"] for wf in manifest["workflows"]))
    url = formular_url(manifest, args.basis_url)
    if url:
        ok, meldung = formular_bereit(url, WARTEZEIT)
        print(f"  Formular {url}: {meldung}")
        if not ok:
            print("  Hinweis: DNS, HTTPS oder n8n prüfen (deploy/ANLEITUNG.md, 'Fehler beheben').")
    print(f"\nFertig. Formular-Baustein für die Website: automation/kunden/{slug}/formular-snippet.html")
    print("Nächster Schritt: Qualitätstest und Testanfrage (automation/kunden/README.md, Abschnitt 'Live-Gang').")


def zugangsdaten(n8n, args):
    manifest = lade_manifest(args.kunde)
    konfig = json.loads((KUNDEN / args.kunde / "konfig.json").read_text(encoding="utf-8"))
    print(f"Zugangsdaten neu setzen für: {manifest['firmenname']} ({args.kunde})")
    zugangsdaten_speichern(n8n, manifest, konfig, manifest["zugangsdaten"], args)
    print("Fertig. Die neuen Werte gelten ab der nächsten Anfrage.")


def status(n8n, args):
    aktiv = n8n.aktive_workflows()
    zugaenge = n8n.zugaenge()
    kunden = sorted(p.parent.name for p in KUNDEN.glob("*/build.json"))
    if not kunden:
        print("Keine gebauten Kunden gefunden.")
        return
    print(f"{'Kunde':<22} {'Workflows':<12} {'Zugangsdaten':<14} Formular")
    probleme = 0
    for slug in kunden:
        m = lade_manifest(slug)
        wf = [w for w in m["workflows"] if w["veroeffentlichen"]]
        n_aktiv = sum(w["id"] in aktiv for w in wf)
        n_zugang = sum(z["id"] in zugaenge for z in m["zugangsdaten"])
        formular = "-"
        if args.formular and m.get("webhook_url"):
            formular = formular_bereit(formular_url(m, args.basis_url), 0)[1]
        elif m.get("webhook_url"):
            formular = formular_url(m, args.basis_url)
        if n_aktiv < len(wf) or n_zugang < len(m["zugangsdaten"]):
            probleme += 1
        spalte_wf = f"{n_aktiv}/{len(wf)} aktiv"
        spalte_zugang = f"{n_zugang}/{len(m['zugangsdaten'])}"
        print(f"{slug:<22} {spalte_wf:<12} {spalte_zugang:<14} {formular}")
    if probleme:
        print(f"\n{probleme} Kunde(n) nicht vollständig aktiv (pausiert oder unvollständig eingerichtet).")


def pausieren(n8n, args):
    manifest = lade_manifest(args.kunde)
    for wf in reversed(manifest["workflows"]):
        n8n.cli("unpublish:workflow", f"--id={wf['id']}")
        print(f"Ausgeschaltet: {wf['name']}")
    print("Anfragen über das Formular werden jetzt abgewiesen; E-Mails bleiben ungelesen im KI-Postfach")
    print("(nach 30 Tagen löscht sie das nächtliche Aufräumen).")
    print(f"Wieder einschalten: sudo python3 deploy/kunde.py ausrollen {args.kunde}")


def aufraeumen(n8n, args):
    """Löscht in den KI-Postfächern alle Mails, die älter als --tage sind (AVV Anhang 1: 30 Tage). Läuft nachts per Cron."""
    stichtag = datetime.date.today() - datetime.timedelta(days=args.tage)
    kunden = [args.kunde] if args.kunde else sorted(p.parent.name for p in KUNDEN.glob("*/build.json"))
    vorhanden = n8n.zugaenge()
    art = "Probelauf, nichts wird gelöscht" if args.trocken else "werden gelöscht"
    print(f"{time.strftime('%Y-%m-%d %H:%M')} KI-Postfächer: Mails vor dem {stichtag:%d.%m.%Y} ({art})")
    probleme = 0
    for slug in kunden:
        try:
            imap = next((z for z in lade_manifest(slug)["zugangsdaten"] if z["zweck"] == "imap"), None)
            if imap is None:
                if args.kunde:
                    print(f"  {slug}: kein E-Mail-Kanal, nichts zu tun")
                continue
            if imap["id"] not in vorhanden:
                print(f"  {slug}: übersprungen, IMAP-Zugang fehlt in n8n (noch nicht ausgerollt?)")
                probleme += bool(args.kunde)
                continue
            konfig = json.loads((KUNDEN / slug / "konfig.json").read_text(encoding="utf-8"))
            z = n8n.imap_zugang(imap["id"])
            host = str(z.get("host", "")).strip()
            grund = fremdes_postfach(str(z.get("user", "")), konfig)
            if not grund and not z.get("secure") and host not in LOKAL:
                grund = f"Zugang ohne SSL ({host}). Neu setzen: sudo python3 deploy/kunde.py zugangsdaten {slug}"
            if grund:
                print(f"  {slug}: übersprungen, {grund}")
                probleme += 1
                continue
            verbindung = imap_verbinden(host, int(z["port"]), bool(z.get("secure")))
            try:
                verbindung.login(z["user"], z["password"])
                alt, ungelesen, rest = postfach_aufraeumen(
                    verbindung, konfig["kanaele"]["email_postfach"], stichtag, args.trocken)
            finally:
                imap_abmelden(verbindung)
        except (OSError, imaplib.IMAP4.error, KeyError, ValueError, Abbruch) as fehler:
            print(f"  {slug}: FEHLER {meldung(fehler)}")
            probleme += 1
            continue
        nie = f", davon {ungelesen} nie abgerufen (pausiert oder Abruf gestört?)" if ungelesen else ""
        print(f"  {slug}: {alt} {'zu löschen' if args.trocken else 'gelöscht'}{nie}, "
              f"{rest} {'bleibt' if rest == 1 else 'bleiben'}")
    if probleme:
        raise Abbruch(f"{probleme} KI-Postfach/Postfächer nicht aufgeräumt (siehe oben).")


def main():
    parser = argparse.ArgumentParser(description="Kunden auf dem n8n-Server verwalten.")
    parser.add_argument("--compose", type=Path, default=HIER / "docker-compose.yml",
                        help="Compose-Datei (Standard: deploy/docker-compose.yml; lokal: automation/n8n/docker-compose.yml)")
    parser.add_argument("--lokal", action="store_true", help="n8n direkt aus dem PATH statt im Docker-Container (Tests)")
    parser.add_argument("--basis-url", help="statt https://n8n.DOMAIN, z. B. http://localhost:5678")
    befehle = parser.add_subparsers(dest="befehl", required=True)
    for name, hilfe in (("ausrollen", "bauen, einspielen, Zugangsdaten ergänzen, veröffentlichen, prüfen"),
                        ("zugangsdaten", "alle Zugangsdaten eines Kunden neu setzen"),
                        ("pausieren", "Workflows eines Kunden ausschalten")):
        b = befehle.add_parser(name, help=hilfe)
        b.add_argument("kunde", help="Ordnername in automation/kunden/")
        if name != "pausieren":
            b.add_argument("--antworten", help="JSON-Datei mit den Eingaben (nur für automatische Tests)")
            b.add_argument("--ohne-pruefung", action="store_true", help="SMTP-/IMAP-Login nicht testen")
        if name == "ausrollen":
            b.add_argument("--platzhalter-ok", action="store_true", help="Platzhalter aus der Vorlage zulassen (Tests)")
    s = befehle.add_parser("status", help="alle Kunden: Workflows aktiv? Zugangsdaten vorhanden?")
    s.add_argument("--formular", action="store_true", help="zusätzlich jedes Formular mit einer leeren Anfrage prüfen")
    a = befehle.add_parser("aufraeumen", help="KI-Postfächer: Mails löschen, die älter als 30 Tage sind (läuft nachts)")
    a.add_argument("kunde", nargs="?", help="nur dieser Kunde (Standard: alle mit E-Mail-Kanal)")
    a.add_argument("--tage", type=int, default=30, help="Aufbewahrung in Tagen (Standard 30 wie im AVV, mindestens 7)")
    a.add_argument("--trocken", action="store_true", help="nur zählen, nichts löschen")
    args = parser.parse_args()
    if args.befehl == "aufraeumen" and args.tage < 7:
        parser.error("--tage: mindestens 7")

    # Auf dem Server gehört Docker root. Lokal (eigene Compose-Datei, Docker Desktop) geht es ohne sudo.
    server = args.compose.resolve() == (HIER / "docker-compose.yml").resolve()
    if server and not args.lokal and os.geteuid() != 0:
        sys.exit("Bitte mit sudo ausführen.")
    if getattr(args, "kunde", None) and not re.fullmatch(r"[a-z0-9][a-z0-9-]{1,39}", args.kunde):
        sys.exit(f"Ungültiger Kundenname: {args.kunde!r}")
    n8n = N8n(args.compose.resolve(), args.lokal)
    try:
        n8n.warte_bis_bereit()
        {"ausrollen": ausrollen, "zugangsdaten": zugangsdaten, "status": status, "pausieren": pausieren,
         "aufraeumen": aufraeumen}[args.befehl](n8n, args)
    except Abbruch as fehler:
        sys.exit(f"\nAbgebrochen: {fehler}")
    except KeyboardInterrupt:
        sys.exit("\nAbgebrochen.")


if __name__ == "__main__":
    main()
