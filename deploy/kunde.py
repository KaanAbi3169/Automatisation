#!/usr/bin/env python3
"""Kunden auf dem Server verwalten: einspielen, Zugangsdaten setzen, Status prüfen, pausieren.

Auf dem Server (nach setup.sh), im Repository-Ordner:
  sudo python3 deploy/kunde.py ausrollen musterfirma      # neu einrichten oder nach Änderungen aktualisieren
  sudo python3 deploy/kunde.py zugangsdaten musterfirma   # Zugangsdaten neu setzen (z. B. Passwort geändert)
  sudo python3 deploy/kunde.py status                     # alle Kunden: aktiv? Zugangsdaten vorhanden?
  sudo python3 deploy/kunde.py pausieren musterfirma      # pausiert oder gekündigt: Workflows ausschalten

Die Kundenordner sind nicht im Repository. Vorher von deinem Rechner kopieren:
  scp -r automation/kunden/musterfirma root@SERVER:/opt/anfrageklar/automation/kunden/

Zugangsdaten werden unsichtbar abgefragt, vor dem Speichern getestet und nur in n8n
gespeichert (verschlüsselt). Sie landen nie im Repository, in der Shell-History oder in Logs.

Für Tests ohne Docker: --lokal führt den Befehl "n8n" aus dem PATH aus,
--antworten DATEI liefert die Eingaben, --basis-url ersetzt die öffentliche Adresse.
"""
import argparse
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
        return {"host": a["host"], "port": int(a.get("port", standard_port)), "user": a["user"],
                "password": a["password"], "sicherheit": a.get("sicherheit", "ssl")}
    zweck = "Versand der Freigabe-Mails" if art == "smtp" else "Postfach, in das Anfragen weitergeleitet werden"
    print(f"\n{art.upper()}-Zugang ({zweck}; Angaben des Mail-Anbieters, z. B. Infomaniak, Hostpoint, cyon)")
    host = frage("  Server (z. B. mail.infomaniak.com)")
    sicherheit = ""
    while sicherheit not in ("ssl", "starttls", "keine"):
        sicherheit = frage("  Verschlüsselung: ssl (empfohlen), starttls oder keine", "ssl").lower()
    port_vorgabe = standard_port if sicherheit == "ssl" else (587 if art == "smtp" else 143)
    port = int(frage("  Port", str(port_vorgabe)))
    user = frage("  Benutzername (meist die volle E-Mail-Adresse)")
    password = frage("  Passwort", geheim=True)
    return {"host": host, "port": port, "user": user, "password": password, "sicherheit": sicherheit}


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


def pruefe_imap(z, postfach):
    kontext = ssl.create_default_context()
    if z["sicherheit"] == "ssl":
        verbindung = imaplib.IMAP4_SSL(z["host"], z["port"], ssl_context=kontext, timeout=20)
    else:
        verbindung = imaplib.IMAP4(z["host"], z["port"], timeout=20)
        if z["sicherheit"] == "starttls":
            verbindung.starttls(ssl_context=kontext)
    try:
        verbindung.login(z["user"], z["password"])
        status, _ = verbindung.select(postfach, readonly=True)
        if status != "OK":
            raise imaplib.IMAP4.error(f"Ordner {postfach!r} nicht gefunden")
    finally:
        try:
            verbindung.logout()
        except (OSError, imaplib.IMAP4.error):
            pass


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
            raise Abbruch(f"{zweck.upper()}-Login fehlgeschlagen: {fehler}\n  Nichts gespeichert. Angaben prüfen und erneut starten.")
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
    print("Anfragen über das Formular werden jetzt abgewiesen; E-Mails bleiben ungelesen im Postfach.")
    print(f"Wieder einschalten: sudo python3 deploy/kunde.py ausrollen {args.kunde}")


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
    args = parser.parse_args()

    # Auf dem Server gehört Docker root. Lokal (eigene Compose-Datei, Docker Desktop) geht es ohne sudo.
    server = args.compose.resolve() == (HIER / "docker-compose.yml").resolve()
    if server and not args.lokal and os.geteuid() != 0:
        sys.exit("Bitte mit sudo ausführen.")
    if getattr(args, "kunde", None) and not re.fullmatch(r"[a-z0-9][a-z0-9-]{1,39}", args.kunde):
        sys.exit(f"Ungültiger Kundenname: {args.kunde!r}")
    n8n = N8n(args.compose.resolve(), args.lokal)
    try:
        n8n.warte_bis_bereit()
        {"ausrollen": ausrollen, "zugangsdaten": zugangsdaten, "status": status, "pausieren": pausieren}[args.befehl](n8n, args)
    except Abbruch as fehler:
        sys.exit(f"\nAbgebrochen: {fehler}")
    except KeyboardInterrupt:
        sys.exit("\nAbgebrochen.")


if __name__ == "__main__":
    main()
