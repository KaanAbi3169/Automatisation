#!/usr/bin/env bash
# Schickt eine realistische Testanfrage an den KI-Posteingang, genau wie das Website-Formular.
# Löst einen echten Claude-Aufruf aus (wenige Rappen) und eine Freigabe-Mail an den Inhaber.
#
#   ./test_anfrage.sh https://n8n.deine-domain.ch/webhook/musterfirma-anfrage
#   ./test_anfrage.sh beispiel                       # -> http://localhost:5678/webhook/beispiel-anfrage
#   N8N_URL=http://127.0.0.1:5679 PFAD=kontakt ./test_anfrage.sh beispiel
#   NACHRICHT="Wasser tropft aus der Decke im Bad" ./test_anfrage.sh https://n8n.deine-domain.ch/webhook/demo-anfrage
#
# Optionale Variablen: NAME, EMAIL, TELEFON, NACHRICHT (sonst eine Beispiel-Notfallanfrage).
#
# Erwartet: HTTP 200. Die Freigabe-Mail kommt nach 10 bis 30 Sekunden.
set -euo pipefail
ZIEL="${1:?Webhook-Adresse oder Kundenname angeben, z. B.: $0 beispiel}"
if [[ "$ZIEL" != http* ]]; then
  ZIEL="${N8N_URL:-http://localhost:5678}/webhook/${ZIEL}-${PFAD:-anfrage}"
fi
echo "POST $ZIEL"
curl -sS -w '\nHTTP %{http_code}\n' -X POST "$ZIEL" \
  --data-urlencode "name=${NAME:-Erika Muster}" \
  --data-urlencode "email=${EMAIL:-erika.muster@example.ch}" \
  --data-urlencode "telefon=${TELEFON:-079 000 00 00}" \
  --data-urlencode "nachricht=${NACHRICHT:-Guten Tag, unsere Heizung ist seit heute Morgen aus und es wird kalt. Können Sie heute noch vorbeikommen? Wir wohnen in Zürich-Oerlikon.}" \
  --data-urlencode "einwilligung=on"
