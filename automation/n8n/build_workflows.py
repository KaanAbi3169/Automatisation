#!/usr/bin/env python3
"""Baut die n8n-Workflows eines Kunden aus automation/kunden/<slug>/konfig.json.

Aufruf (aus dem Repository-Ordner):
  python3 automation/n8n/build_workflows.py --kunde beispiel   # einen Kunden bauen
  python3 automation/n8n/build_workflows.py --alle              # alle Kunden bauen
  python3 automation/n8n/build_workflows.py --alle --pruefen    # nur prüfen, ob die Builds aktuell sind

Ergebnis pro Kunde (automation/kunden/<slug>/):
  workflows/00-fehler-alarm.json   Fehler-Workflow: Alarm-Mail an den Betreiber
  workflows/01-posteingang.json    Formular und/oder E-Mail -> Claude -> Freigabe-Mail,
                                   Statistik, Monatsbericht, Stille-Hinweis
  build.json                       Was der Server braucht: IDs, Zugangsdaten, Webhook-URL
  formular-snippet.html            Kontaktformular zum Einbauen in die Kunden-Website

Die Logik der Code-Nodes liegt in src/*.js; der Build setzt davor die Konfiguration
des Kunden (KONFIG) und die gemeinsamen Hilfsfunktionen (src/gemeinsam.js).
Nur Python-Standardbibliothek, damit es auch direkt auf dem Server läuft.
"""
import argparse
import hashlib
import html
import json
import re
import sys
import uuid
from pathlib import Path

HIER = Path(__file__).resolve().parent
SRC = HIER / "src"
REPO = HIER.parent.parent
KUNDEN = HIER.parent / "kunden"

EMAIL = re.compile(r"^[^\s@<>]+@[^\s@<>]+\.[^\s@<>]+$")
SLUG = re.compile(r"^[a-z0-9][a-z0-9-]{1,39}$")
UHRZEIT = re.compile(r"^([01]\d|2[0-3]):[0-5]\d$")
DOMAIN = re.compile(r"^(?=.{4,200}$)([a-z0-9]([a-z0-9-]*[a-z0-9])?\.)+[a-z]{2,}$")
HERKUNFT = re.compile(r"^https://[a-z0-9.-]+(:\d+)?$")
PFAD = re.compile(r"^[a-z0-9][a-z0-9-]{1,40}$")
AUFWAND = ("low", "medium", "high", "xhigh", "max")
NS = uuid.UUID("5f0c8a52-6a8e-4c1e-9a0e-0d7c1b2a3e4f")


class KonfigFehler(Exception):
    pass


# ---------------------------------------------------------------- Konfiguration

def lade_konfig(slug: str) -> dict:
    pfad = KUNDEN / slug / "konfig.json"
    if not pfad.exists():
        raise KonfigFehler(f"{pfad.relative_to(REPO)} fehlt (Vorlage: automation/kunden/beispiel/konfig.json)")
    try:
        konfig = json.loads(pfad.read_text(encoding="utf-8"))
    except json.JSONDecodeError as fehler:
        raise KonfigFehler(f"{pfad.relative_to(REPO)}: kein gültiges JSON ({fehler})") from None
    pruefe_konfig(konfig, slug)
    return konfig


def pruefe_konfig(k: dict, slug: str) -> None:
    fehler = []

    def wert(pfad):
        aktuell = k
        for teil in pfad.split("."):
            if not isinstance(aktuell, dict) or teil not in aktuell:
                fehler.append(f"{pfad} fehlt")
                return None
            aktuell = aktuell[teil]
        return aktuell

    def text(pfad, muster=None, hinweis=""):
        v = wert(pfad)
        if v is None:
            return None
        if not isinstance(v, str) or (muster is None and not v.strip()):
            fehler.append(f"{pfad} muss ein nicht-leerer Text sein")
        elif muster is not None and not muster.match(v):
            fehler.append(f"{pfad} ungültig: {v!r} {hinweis}".rstrip())
        return v

    def liste(pfad, muster=None, leer_erlaubt=False):
        v = wert(pfad)
        if v is None:
            return []
        if not isinstance(v, list) or not all(isinstance(x, str) and x.strip() for x in v):
            fehler.append(f"{pfad} muss eine Liste von Texten sein")
            return []
        if not v and not leer_erlaubt:
            fehler.append(f"{pfad} darf nicht leer sein")
        for x in v:
            if muster is not None and not muster.match(x):
                fehler.append(f"{pfad}: ungültiger Eintrag {x!r}")
        return v

    def ja_nein(pfad):
        v = wert(pfad)
        if v is not None and not isinstance(v, bool):
            fehler.append(f"{pfad} muss true oder false sein")
        return v

    def zahl(pfad, minimum=0):
        v = wert(pfad)
        if v is not None and (isinstance(v, bool) or not isinstance(v, (int, float)) or v < minimum):
            fehler.append(f"{pfad} muss eine Zahl >= {minimum} sein")
        return v

    if text("kunde.slug", SLUG, "(nur a-z, 0-9 und -)") not in (None, slug):
        fehler.append(f"kunde.slug muss dem Ordnernamen entsprechen ({slug!r})")
    for feld in ("firmenname", "branche", "einsatzgebiet", "ton", "unterschrift"):
        text(f"kunde.{feld}")
    liste("kunde.leistungen")
    liste("kunde.wissen", leer_erlaubt=True)
    liste("kunde.websites", HERKUNFT, leer_erlaubt=True)
    text("kunde.inhaber_email", EMAIL)
    if wert("kunde.notfall_hinweis") is not None and not isinstance(k["kunde"]["notfall_hinweis"], str):
        fehler.append("kunde.notfall_hinweis muss ein Text sein (leer erlaubt)")

    formular = ja_nein("kanaele.formular")
    email = ja_nein("kanaele.email")
    text("kanaele.formular_pfad", PFAD, "(nur a-z, 0-9 und -)")
    text("kanaele.email_postfach")
    if formular is False and email is False:
        fehler.append("mindestens ein Kanal (formular oder email) muss aktiv sein")
    if formular and not k.get("kunde", {}).get("websites"):
        fehler.append("kunde.websites: für das Formular mindestens eine https-Adresse angeben (CORS)")

    tage = wert("geschaeftszeiten.tage")
    if tage is not None and (not isinstance(tage, list) or not all(isinstance(t, int) and 1 <= t <= 7 for t in tage)):
        fehler.append("geschaeftszeiten.tage: Liste von Wochentagen 1 (Mo) bis 7 (So)")
    von = text("geschaeftszeiten.von", UHRZEIT, "(Format HH:MM)")
    bis = text("geschaeftszeiten.bis", UHRZEIT, "(Format HH:MM)")
    if von and bis and UHRZEIT.match(von) and UHRZEIT.match(bis) and von >= bis:
        fehler.append("geschaeftszeiten: von muss vor bis liegen")

    text("ki.modell", re.compile(r"^claude-[a-z0-9-]+$"))
    if wert("ki.aufwand") is not None and k["ki"]["aufwand"] not in AUFWAND:
        fehler.append(f"ki.aufwand muss einer von {', '.join(AUFWAND)} sein")
    zahl("ki.preis_usd_pro_mio_tokens.eingabe")
    zahl("ki.preis_usd_pro_mio_tokens.ausgabe")

    ja_nein("bericht.monatsbericht")
    ja_nein("bericht.kosten_anzeigen")
    zahl("bericht.minuten_pro_anfrage")
    zahl("bericht.usd_chf")
    tage_stille = zahl("bericht.stille_alarm_tage")
    if isinstance(tage_stille, float):
        fehler.append("bericht.stille_alarm_tage muss eine ganze Zahl sein (0 = aus)")

    ja_nein("abrechnung.an_betreiber")
    if isinstance(zahl("abrechnung.inklusive_anfragen"), float):
        fehler.append("abrechnung.inklusive_anfragen muss eine ganze Zahl sein")
    zahl("abrechnung.preis_mehranfrage_chf")

    text("betreiber.name")
    absender = text("betreiber.absender")
    if absender and not re.search(r"[^\s@<>]+@[^\s@<>]+\.[^\s@<>]+", absender):
        fehler.append("betreiber.absender braucht eine E-Mail-Adresse, z. B. 'KI-Posteingang <assistent@deine-domain.ch>'")
    text("betreiber.alarm_email", EMAIL)
    text("server.domain", DOMAIN, "(Domain des Servers, z. B. deine-domain.ch, ohne https:// und ohne n8n.)")

    if fehler:
        raise KonfigFehler("konfig.json von '" + slug + "' hat Fehler:\n  - " + "\n  - ".join(fehler))


# ---------------------------------------------------------------- Bausteine

def kennung(slug: str, name: str) -> str:
    """Stabile 16-stellige ID: gleicher Kunde + gleicher Name = gleiche ID bei jedem Build."""
    return hashlib.sha256(f"{slug}:{name}".encode()).hexdigest()[:16]


def code(slug: str, konfig: dict, datei: str) -> str:
    kopf = (
        f"// Erzeugt von automation/n8n/build_workflows.py für Kunde '{slug}'. Nicht hier ändern:\n"
        f"// Logik in automation/n8n/src/{datei}, Einstellungen in automation/kunden/{slug}/konfig.json.\n"
    )
    konstante = "const KONFIG = " + json.dumps(konfig, ensure_ascii=False, indent=2) + ";\n\n"
    gemeinsam = (SRC / "gemeinsam.js").read_text(encoding="utf-8")
    logik = (SRC / datei).read_text(encoding="utf-8")
    return kopf + konstante + gemeinsam + "\n" + logik


def node(id_, name, typ, version, pos, params, **extra):
    n = {"id": id_, "name": name, "type": typ, "typeVersion": version, "position": pos, "parameters": params}
    n.update(extra)
    return n


def code_node(slug, konfig, id_, name, pos, datei, pro_eintrag=True):
    params = {"jsCode": code(slug, konfig, datei)}
    if pro_eintrag:
        params = {"mode": "runOnceForEachItem", **params}
    return node(id_, name, "n8n-nodes-base.code", 2, pos, params)


def wenn(id_, name, pos, links, operator, rechts=None):
    bedingung = {"id": f"{id_}-b", "leftValue": links, "operator": operator}
    if rechts is not None:
        bedingung["rightValue"] = rechts
    return node(id_, name, "n8n-nodes-base.if", 2, pos, {
        "conditions": {
            "options": {"caseSensitive": True, "leftValue": "", "typeValidation": "loose"},
            "conditions": [bedingung],
            "combinator": "and",
        },
        "options": {},
    })


WAHR = {"type": "boolean", "operation": "true", "singleValue": True}

STATISTIK_SPALTEN = [
    ("monat", "string"), ("eingang", "string"), ("quelle", "string"), ("kategorie", "string"),
    ("status", "string"), ("dringlichkeit", "number"), ("ausserhalb", "boolean"),
    ("tokens_ein", "number"), ("tokens_aus", "number"),
]


def tabelle_sicherstellen(id_, name, pos, tabelle):
    """n8n-Datentabelle anlegen, falls sie fehlt (eine Zeile pro Anfrage, ohne Personendaten)."""
    return node(id_, name, "n8n-nodes-base.dataTable", 1.1, pos, {
        "resource": "table",
        "operation": "create",
        "tableName": tabelle,
        "columns": {"column": [{"name": n, "type": t} for n, t in STATISTIK_SPALTEN]},
        "options": {"createIfNotExists": True},
    }, onError="continueRegularOutput")


def mail_node(id_, name, pos, zugang, *, an, betreff, text, html=None, antwort_an=None, bcc=None, absender):
    optionen = {"appendAttribution": False}
    if antwort_an:
        optionen["replyTo"] = antwort_an
    if bcc:
        optionen["bccEmail"] = bcc
    params = {"fromEmail": absender, "toEmail": an, "subject": betreff}
    if html:
        params.update({"emailFormat": "both", "text": text, "html": html})
    else:
        params.update({"emailFormat": "text", "text": text})
    params["options"] = optionen
    return node(id_, name, "n8n-nodes-base.emailSend", 2.1, pos, params, credentials={"smtp": zugang})


def verbinde(verbindungen, von, nach, ausgang=0):
    ausgaenge = verbindungen.setdefault(von, {"main": []})["main"]
    while len(ausgaenge) <= ausgang:
        ausgaenge.append([])
    ausgaenge[ausgang].append({"node": nach, "type": "main", "index": 0})


# ---------------------------------------------------------------- Workflows

def baue(slug: str, konfig: dict) -> dict:
    """Gibt {relativer Pfad: Inhalt} für alle Dateien des Kunden zurück."""
    kanaele = konfig["kanaele"]
    absender = konfig["betreiber"]["absender"]
    fehler_id = kennung(slug, "workflow:fehler-alarm")
    post_id = kennung(slug, "workflow:posteingang")
    zugang = {
        "claude": {"id": kennung(slug, "zugang:claude"), "name": f"Claude API ({slug})"},
        "smtp": {"id": kennung(slug, "zugang:smtp"), "name": f"SMTP Versand ({slug})"},
        "imap": {"id": kennung(slug, "zugang:imap"), "name": f"IMAP Posteingang ({slug})"},
    }
    einstellungen = {
        "executionOrder": "v1",
        "timezone": "Europe/Zurich",
        "saveDataSuccessExecution": "none",
        "saveDataErrorExecution": "all",
        "saveManualExecutions": False,
    }

    # -- 00 Fehler-Alarm --------------------------------------------------
    fehler_wf = {
        "id": fehler_id,
        "name": f"00 Fehler-Alarm ({slug})",
        "nodes": [
            node("f1", "Fehler aufgetreten", "n8n-nodes-base.errorTrigger", 1, [0, 0], {}),
            code_node(slug, konfig, "f2", "Alarm aufbereiten", [240, 0], "fehler_alarm.js", pro_eintrag=False),
            mail_node("f3", "Alarm senden", [480, 0], zugang["smtp"], absender=absender,
                      an="={{ $json.an }}", betreff="={{ $json.betreff }}", text="={{ $json.text }}"),
        ],
        "connections": {},
        "settings": dict(einstellungen),
        "pinData": {},
        "active": False,
    }
    verbinde(fehler_wf["connections"], "Fehler aufgetreten", "Alarm aufbereiten")
    verbinde(fehler_wf["connections"], "Alarm aufbereiten", "Alarm senden")

    # -- 01 Posteingang ---------------------------------------------------
    nodes, con = [], {}
    tabelle = "ki_statistik_" + slug.replace("-", "_")
    # Mehrere Kunden teilen sich eine n8n-Instanz: der Kundenname im Pfad hält die Webhooks getrennt.
    pfad = f"{slug}-{kanaele['formular_pfad']}"
    if kanaele["formular"]:
        nodes += [
            node("p01", "Formular eingehend", "n8n-nodes-base.webhook", 2, [0, 0], {
                "httpMethod": "POST",
                "path": pfad,
                "responseMode": "responseNode",
                "options": {"allowedOrigins": ",".join(konfig["kunde"]["websites"])},
            }, webhookId=str(uuid.uuid5(NS, f"{slug}:webhook:{pfad}"))),
            code_node(slug, konfig, "p02", "Formular prüfen", [220, 0], "formular_pruefen.js"),
            wenn("p03", "Gültig?", [440, 0], "={{ $json.ok }}", WAHR),
            node("p04", "Fehler melden", "n8n-nodes-base.respondToWebhook", 1.1, [660, 140], {
                "respondWith": "json",
                "responseBody": "={{ JSON.stringify({ status: 'fehler', fehler: $json.fehler }) }}",
                "options": {"responseCode": 400},
            }),
            node("p05", "Eingang bestätigen", "n8n-nodes-base.respondToWebhook", 1.1, [660, -60], {
                "respondWith": "json",
                "responseBody": "={{ JSON.stringify({ status: 'eingegangen', hinweis: 'Danke! Wir melden uns so schnell wie möglich.' }) }}",
                "options": {"responseCode": 200},
            }),
        ]
        verbinde(con, "Formular eingehend", "Formular prüfen")
        verbinde(con, "Formular prüfen", "Gültig?")
        verbinde(con, "Gültig?", "Eingang bestätigen", 0)
        verbinde(con, "Gültig?", "Fehler melden", 1)
        verbinde(con, "Eingang bestätigen", "Verarbeiten?")
    if kanaele["email"]:
        nodes += [
            node("p06", "E-Mail eingehend", "n8n-nodes-base.emailReadImap", 2.2, [0, 300], {
                "mailbox": kanaele["email_postfach"],
                "postProcessAction": "read",
                "format": "simple",
                "downloadAttachments": False,
                "options": {"customEmailConfig": '["UNSEEN"]'},
            }, credentials={"imap": zugang["imap"]}),
            code_node(slug, konfig, "p07", "E-Mail normalisieren", [440, 300], "email_normalisieren.js"),
        ]
        verbinde(con, "E-Mail eingehend", "E-Mail normalisieren")
        verbinde(con, "E-Mail normalisieren", "Verarbeiten?")

    nodes += [
        wenn("p08", "Verarbeiten?", [880, 120], "={{ $json.verarbeiten }}", WAHR),
        code_node(slug, konfig, "p09", "Claude-Anfrage bauen", [1100, 120], "claude_anfrage.js"),
        node("p10", "Claude analysiert", "n8n-nodes-base.httpRequest", 4.2, [1320, 120], {
            "method": "POST",
            "url": "https://api.anthropic.com/v1/messages",
            "authentication": "genericCredentialType",
            "genericAuthType": "httpHeaderAuth",
            "sendHeaders": True,
            "headerParameters": {"parameters": [
                {"name": "anthropic-version", "value": "2026-10-21"},
                {"name": "anthropic-beta", "value": "server-side-fallback-2026-07-01"},
            ]},
            "sendBody": True,
            "specifyBody": "json",
            "jsonBody": "={{ JSON.stringify($json.claudeBody) }}",
            "options": {"timeout": 180000},
        }, credentials={"httpHeaderAuth": zugang["claude"]},
            retryOnFail=True, maxTries=3, waitBetweenTries=5000, onError="continueRegularOutput"),
        code_node(slug, konfig, "p11", "Antwort auswerten", [1540, 120], "antwort_auswerten.js"),
        wenn("p12", "Kein Spam?", [1760, 0], "={{ $json.status }}", {"type": "string", "operation": "notEquals"}, "spam"),
        mail_node("p13", "Freigabe-Mail an Inhaber", [1980, 0], zugang["smtp"], absender=absender,
                  an="={{ $json.an }}", betreff="={{ $json.betreff }}", text="={{ $json.text }}",
                  html="={{ $json.html }}", antwort_an="={{ $json.antwortAn }}"),
        wenn("p14", "Problem?", [1760, 160], "={{ $json.problem }}", {"type": "string", "operation": "notEmpty", "singleValue": True}),
        mail_node("p15", "Hinweis an Betreiber", [1980, 160], zugang["smtp"], absender=absender,
                  an=konfig["betreiber"]["alarm_email"],
                  betreff=f"=[HINWEIS] {konfig['kunde']['firmenname']}: Anfrage ohne KI zugestellt",
                  text="={{ 'Eine Anfrage wurde dem Inhaber ohne KI-Auswertung (MANUELL) zugestellt.\\n\\nGrund: ' + $json.problem + '\\n\\nBitte Claude-Zugang und Ausgabenlimit prüfen.' }}"),
        tabelle_sicherstellen("p16", "Statistik-Tabelle", [1760, 320], tabelle),
        code_node(slug, konfig, "p17", "Statistik-Zeile", [1980, 320], "statistik_zeile.js"),
        node("p18", "Statistik speichern", "n8n-nodes-base.dataTable", 1.1, [2200, 320], {
            "resource": "row",
            "operation": "insert",
            "dataTableId": {"__rl": True, "mode": "name", "value": tabelle},
            "columns": {"mappingMode": "autoMapInputData", "value": {}, "matchingColumns": [], "schema": [],
                        "attemptToConvertTypes": False, "convertFieldsToString": False},
            "options": {},
        }),
    ]
    verbinde(con, "Verarbeiten?", "Claude-Anfrage bauen", 0)
    verbinde(con, "Claude-Anfrage bauen", "Claude analysiert")
    verbinde(con, "Claude analysiert", "Antwort auswerten")
    verbinde(con, "Antwort auswerten", "Kein Spam?")
    verbinde(con, "Antwort auswerten", "Problem?")
    verbinde(con, "Antwort auswerten", "Statistik-Tabelle")
    verbinde(con, "Kein Spam?", "Freigabe-Mail an Inhaber", 0)
    verbinde(con, "Problem?", "Hinweis an Betreiber", 0)
    verbinde(con, "Statistik-Tabelle", "Statistik-Zeile")
    verbinde(con, "Statistik-Zeile", "Statistik speichern")

    bericht = konfig["bericht"]
    if bericht["monatsbericht"] or bericht["stille_alarm_tage"] > 0 or konfig["abrechnung"]["an_betreiber"]:
        nodes += [
            node("p19", "Jeden Morgen 07:05", "n8n-nodes-base.scheduleTrigger", 1.2, [0, 560], {
                "rule": {"interval": [{"field": "cronExpression", "expression": "5 7 * * *"}]},
            }),
            tabelle_sicherstellen("p20", "Statistik-Tabelle (Bericht)", [220, 560], tabelle),
            node("p21", "Statistik lesen", "n8n-nodes-base.dataTable", 1.1, [440, 560], {
                "resource": "row",
                "operation": "get",
                "dataTableId": {"__rl": True, "mode": "name", "value": tabelle},
                "returnAll": True,
            }, alwaysOutputData=True),
            code_node(slug, konfig, "p22", "Tageslauf", [660, 560], "tageslauf.js", pro_eintrag=False),
            mail_node("p23", "Bericht senden", [880, 560], zugang["smtp"], absender=absender,
                      an="={{ $json.an }}", betreff="={{ $json.betreff }}", text="={{ $json.text }}",
                      html="={{ $json.html }}"),
        ]
        verbinde(con, "Jeden Morgen 07:05", "Statistik-Tabelle (Bericht)")
        verbinde(con, "Statistik-Tabelle (Bericht)", "Statistik lesen")
        verbinde(con, "Statistik lesen", "Tageslauf")
        verbinde(con, "Tageslauf", "Bericht senden")

    post_wf = {
        "id": post_id,
        "name": f"01 KI-Posteingang ({slug})",
        "nodes": nodes,
        "connections": con,
        "settings": {**einstellungen, "errorWorkflow": fehler_id},
        "pinData": {},
        "active": False,
    }

    benoetigt = ["claude", "smtp"] + (["imap"] if kanaele["email"] else [])
    typen = {"claude": "httpHeaderAuth", "smtp": "smtp", "imap": "imap"}
    webhook = f"https://n8n.{konfig['server']['domain']}/webhook/{pfad}" if kanaele["formular"] else None
    manifest = {
        "kunde": slug,
        "firmenname": konfig["kunde"]["firmenname"],
        "webhook_url": webhook,
        "workflows": [
            {"datei": "workflows/00-fehler-alarm.json", "id": fehler_id, "name": fehler_wf["name"], "veroeffentlichen": True},
            {"datei": "workflows/01-posteingang.json", "id": post_id, "name": post_wf["name"], "veroeffentlichen": True},
        ],
        "zugangsdaten": [{"zweck": z, "typ": typen[z], **zugang[z]} for z in benoetigt],
    }

    dateien = {
        "workflows/00-fehler-alarm.json": json.dumps(fehler_wf, ensure_ascii=False, indent=2) + "\n",
        "workflows/01-posteingang.json": json.dumps(post_wf, ensure_ascii=False, indent=2) + "\n",
        "build.json": json.dumps(manifest, ensure_ascii=False, indent=2) + "\n",
    }
    if webhook:
        dateien["formular-snippet.html"] = formular_snippet(konfig, webhook)
    return dateien


def formular_snippet(konfig: dict, webhook: str) -> str:
    vorlage = (HIER / "vorlagen" / "formular-snippet.html").read_text(encoding="utf-8")
    return (vorlage
            .replace("{{FIRMENNAME}}", html.escape(konfig["kunde"]["firmenname"]))
            .replace("{{WEBHOOK_URL}}", webhook))


# ---------------------------------------------------------------- Ablauf

def schreibe(slug: str, dateien: dict, pruefen: bool = False) -> int:
    """Schreibt die Build-Dateien eines Kunden. Mit pruefen=True: zählt nur veraltete Dateien."""
    veraltet = 0
    for name, inhalt in dateien.items():
        ziel = KUNDEN / slug / name
        if pruefen:
            if not ziel.exists() or ziel.read_text(encoding="utf-8") != inhalt:
                print(f"veraltet: {ziel.relative_to(REPO)}")
                veraltet += 1
            continue
        ziel.parent.mkdir(parents=True, exist_ok=True)
        ziel.write_text(inhalt, encoding="utf-8")
        print(f"geschrieben: {ziel.relative_to(REPO)}")
    return veraltet


def main() -> int:
    parser = argparse.ArgumentParser(description="Baut die n8n-Workflows pro Kunde.")
    gruppe = parser.add_mutually_exclusive_group(required=True)
    gruppe.add_argument("--kunde", action="append", metavar="SLUG", help="Kunde (Ordnername), mehrfach möglich")
    gruppe.add_argument("--alle", action="store_true", help="alle Kunden in automation/kunden/")
    parser.add_argument("--pruefen", action="store_true", help="nichts schreiben, nur prüfen, ob die Builds aktuell sind")
    args = parser.parse_args()

    slugs = args.kunde or sorted(p.parent.name for p in KUNDEN.glob("*/konfig.json"))
    if not slugs:
        print("Keine Kunden gefunden (automation/kunden/<slug>/konfig.json).", file=sys.stderr)
        return 1

    veraltet = 0
    for slug in slugs:
        try:
            konfig = lade_konfig(slug)
        except KonfigFehler as fehler:
            print(f"FEHLER: {fehler}", file=sys.stderr)
            return 1
        veraltet += schreibe(slug, baue(slug, konfig), pruefen=args.pruefen)
    if args.pruefen:
        if veraltet:
            print("Builds veraltet: python3 automation/n8n/build_workflows.py --alle", file=sys.stderr)
            return 1
        print("Alle Builds aktuell.")
    return 0


if __name__ == "__main__":
    sys.exit(main())
