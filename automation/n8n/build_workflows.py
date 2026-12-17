#!/usr/bin/env python3
"""Baut workflows/01-ki-lead-responder.json aus den JS-Dateien in src/.

Aufruf:  python3 automation/n8n/build_workflows.py
Die JS-Logik liegt in src/, damit sie testbar ist (tests/test_code_nodes.mjs).
"""
import json
from pathlib import Path

HIER = Path(__file__).resolve().parent
SRC = HIER / "src"
ZIEL = HIER / "workflows" / "01-ki-lead-responder.json"


def code(name: str) -> str:
    return (SRC / name).read_text(encoding="utf-8")


def node(id_, name, typ, version, pos, params, **extra):
    n = {
        "id": id_,
        "name": name,
        "type": typ,
        "typeVersion": version,
        "position": pos,
        "parameters": params,
    }
    n.update(extra)
    return n


nodes = [
    node("a1", "Anfrage eingehend", "n8n-nodes-base.webhook", 2, [0, 300], {
        "httpMethod": "POST",
        "path": "anfrage",
        "responseMode": "responseNode",
        # CORS: im Betrieb auf die eigene Domain setzen, z. B. "https://anfrageklar.de"
        "options": {"allowedOrigins": "*"},
    }, webhookId="7b1f3c52-0d6e-4a8e-9f61-2c4d5e6f7a80"),
    node("a2", "Eingabe pruefen", "n8n-nodes-base.code", 2, [220, 300], {
        "jsCode": code("eingabe_pruefen.js"),
    }),
    node("a3", "Gueltig?", "n8n-nodes-base.if", 2, [440, 300], {
        "conditions": {
            "options": {"caseSensitive": True, "leftValue": "", "typeValidation": "loose"},
            "conditions": [{
                "id": "c1",
                "leftValue": "={{ $json.ok }}",
                "rightValue": True,
                "operator": {"type": "boolean", "operation": "true", "singleValue": True},
            }],
            "combinator": "and",
        },
        "options": {},
    }),
    node("a4", "Fehler melden", "n8n-nodes-base.respondToWebhook", 1.1, [660, 460], {
        "respondWith": "json",
        "responseBody": "={{ JSON.stringify({ status: 'fehler', fehler: $json.fehler }) }}",
        "options": {"responseCode": 400},
    }),
    node("a5", "Eingang bestaetigen", "n8n-nodes-base.respondToWebhook", 1.1, [660, 200], {
        "respondWith": "json",
        "responseBody": "={{ JSON.stringify({ status: 'eingegangen', hinweis: 'Danke! Wir melden uns zeitnah.' }) }}",
        "options": {"responseCode": 200},
    }),
    node("a6", "Claude analysiert", "n8n-nodes-base.httpRequest", 4.2, [880, 200], {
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
        "jsonBody": "={{ JSON.stringify($('Eingabe pruefen').first().json.claudeBody) }}",
        "options": {"timeout": 180000},
    }, retryOnFail=True, maxTries=3, waitBetweenTries=5000, onError="continueRegularOutput"),
    node("a7", "Antwort auswerten", "n8n-nodes-base.code", 2, [1100, 200], {
        "jsCode": code("antwort_auswerten.js"),
    }),
    node("a8", "Spam?", "n8n-nodes-base.if", 2, [1320, 200], {
        "conditions": {
            "options": {"caseSensitive": True, "leftValue": "", "typeValidation": "loose"},
            "conditions": [{
                "id": "c2",
                "leftValue": "={{ $json.status }}",
                "rightValue": "spam",
                "operator": {"type": "string", "operation": "notEquals"},
            }],
            "combinator": "and",
        },
        "options": {},
    }),
    node("a9", "Freigabe-Mail an Inhaber", "n8n-nodes-base.emailSend", 2.1, [1540, 120], {
        "fromEmail": "automation@example.com",
        "toEmail": "={{ $json.an }}",
        "subject": "={{ $json.betreff }}",
        "emailFormat": "text",
        "text": "={{ $json.text }}",
        "options": {"replyTo": "={{ $json.lead.email }}", "appendAttribution": False},
    }),
]

connections = {
    "Anfrage eingehend": {"main": [[{"node": "Eingabe pruefen", "type": "main", "index": 0}]]},
    "Eingabe pruefen": {"main": [[{"node": "Gueltig?", "type": "main", "index": 0}]]},
    "Gueltig?": {"main": [
        [{"node": "Eingang bestaetigen", "type": "main", "index": 0}],
        [{"node": "Fehler melden", "type": "main", "index": 0}],
    ]},
    "Eingang bestaetigen": {"main": [[{"node": "Claude analysiert", "type": "main", "index": 0}]]},
    "Claude analysiert": {"main": [[{"node": "Antwort auswerten", "type": "main", "index": 0}]]},
    "Antwort auswerten": {"main": [[{"node": "Spam?", "type": "main", "index": 0}]]},
    "Spam?": {"main": [[{"node": "Freigabe-Mail an Inhaber", "type": "main", "index": 0}], []]},
}

workflow = {
    "name": "01 KI-Lead-Responder (Anfrage -> Claude -> Freigabe-Mail)",
    "nodes": nodes,
    "connections": connections,
    "settings": {"executionOrder": "v1", "timezone": "Europe/Berlin", "saveDataSuccessExecution": "none"},
    "pinData": {},
    "active": False,
}

ZIEL.parent.mkdir(parents=True, exist_ok=True)
ZIEL.write_text(json.dumps(workflow, ensure_ascii=False, indent=2) + "\n", encoding="utf-8")
print(f"geschrieben: {ZIEL.relative_to(HIER.parent.parent)}")
