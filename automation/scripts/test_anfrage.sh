#!/usr/bin/env bash
# Schickt eine Beispiel-Anfrage an den Lead-Responder.
#   ./test_anfrage.sh        -> Production-Webhook (Workflow muss aktiv sein)
#   ./test_anfrage.sh test   -> Test-Webhook (in n8n "Test workflow" klicken)
set -euo pipefail
BASIS="${N8N_URL:-http://localhost:5678}"
PFAD="webhook"
[[ "${1:-}" == "test" ]] && PFAD="webhook-test"

curl -sS -X POST "$BASIS/$PFAD/anfrage" \
  -H "Content-Type: application/json" \
  -d '{
    "name": "Erika Muster",
    "email": "erika@example.ch",
    "telefon": "079 000 00 00",
    "nachricht": "Guten Tag, unsere Heizung ist seit heute Morgen aus und es wird kalt. Koennen Sie heute noch vorbeikommen? Wir wohnen in Zuerich-Oerlikon.",
    "einwilligung": true
  }'
echo
