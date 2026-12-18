#!/usr/bin/env bash
# Sichert die n8n-Daten (Workflows, verschluesselte Zugangsdaten, Statistik), die .env
# und die Kundenordner (automation/kunden, nicht im Repository).
# Laeuft taeglich per Cron (von setup.sh eingerichtet). Manuell: sudo ./deploy/backup.sh
set -euo pipefail
HIER="$(cd "$(dirname "${BASH_SOURCE[0]}")" && pwd)"
ZIEL="/root/backups"
STAMP="$(date +%Y-%m-%d_%H%M)"
mkdir -p "$ZIEL"
chmod 700 "$ZIEL"

cd "$HIER"
PROJEKT="$(docker compose config --format json | python3 -c 'import json,sys; print(json.load(sys.stdin)["name"])')"
VOLUME="${PROJEKT}_n8n_data"

docker run --rm -v "$VOLUME":/daten:ro -v "$ZIEL":/ziel alpine \
  tar czf "/ziel/n8n_$STAMP.tar.gz" -C /daten .
cp .env "$ZIEL/env_$STAMP"
if [[ -d ../automation/kunden ]]; then
  tar czf "$ZIEL/kunden_$STAMP.tar.gz" -C ../automation kunden
fi
chmod 600 "$ZIEL"/*

# Alte Sicherungen nach 14 Tagen loeschen
find "$ZIEL" -type f -mtime +14 -delete
echo "$(date -Is) Sicherung ok: $ZIEL/n8n_$STAMP.tar.gz"

# Tipp: Sicherungen zusaetzlich ausser Haus kopieren, z. B. per rsync/scp auf
# deinen Rechner. Ein Backup nur auf demselben Server schuetzt nicht vor Serververlust.
