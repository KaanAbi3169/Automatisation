#!/usr/bin/env bash
# Einmalige Einrichtung eines frischen Servers (Ubuntu 24.04 oder Debian 12) als root.
#   sudo ./deploy/setup.sh anfrageklar.ch admin@anfrageklar.ch
# Darf mehrfach laufen: vorhandene .env und Daten bleiben erhalten.
set -euo pipefail

DOMAIN="${1:-}"
ACME_EMAIL="${2:-}"
HIER="$(cd "$(dirname "${BASH_SOURCE[0]}")" && pwd)"
REPO="$(dirname "$HIER")"

schritt() { printf '\n\033[1;34m==> %s\033[0m\n' "$*"; }
fehler() { printf '\033[1;31mFehler: %s\033[0m\n' "$*" >&2; exit 1; }

[[ $EUID -eq 0 ]] || fehler "Bitte als root ausführen: sudo $0 DOMAIN E-MAIL"
[[ -n "$DOMAIN" && -n "$ACME_EMAIL" ]] || fehler "Aufruf: sudo $0 deine-domain.ch deine@email.ch"
[[ "$DOMAIN" =~ ^[a-z0-9.-]+\.[a-z]{2,}$ ]] || fehler "Domain sieht ungültig aus (ohne https:// und ohne www): $DOMAIN"
. /etc/os-release
[[ "$ID" == "ubuntu" || "$ID" == "debian" ]] || fehler "Getestet für Ubuntu/Debian, gefunden: $ID"

schritt "System aktualisieren und Grundpakete installieren"
export DEBIAN_FRONTEND=noninteractive
apt-get update -q
apt-get upgrade -yq
apt-get install -yq ca-certificates curl gnupg ufw unattended-upgrades dnsutils
dpkg-reconfigure -f noninteractive unattended-upgrades   # Sicherheitsupdates automatisch

schritt "Docker installieren (offizielle Paketquelle)"
if ! command -v docker >/dev/null; then
  install -m 0755 -d /etc/apt/keyrings
  curl -fsSL "https://download.docker.com/linux/$ID/gpg" -o /etc/apt/keyrings/docker.asc
  chmod a+r /etc/apt/keyrings/docker.asc
  echo "deb [arch=$(dpkg --print-architecture) signed-by=/etc/apt/keyrings/docker.asc] https://download.docker.com/linux/$ID $VERSION_CODENAME stable" \
    > /etc/apt/sources.list.d/docker.list
  apt-get update -q
  apt-get install -yq docker-ce docker-ce-cli containerd.io docker-compose-plugin
fi
systemctl enable --now docker

schritt "Firewall: nur SSH, HTTP und HTTPS offen"
ufw allow OpenSSH
ufw allow 80/tcp
ufw allow 443/tcp
ufw allow 443/udp
ufw --force enable

schritt "Konfiguration (.env) anlegen"
cd "$HIER"
if [[ ! -f .env ]]; then
  cp .env.example .env
  sed -i "s|^N8N_ENCRYPTION_KEY=.*|N8N_ENCRYPTION_KEY=$(openssl rand -hex 32)|" .env
fi
sed -i "s|^DOMAIN=.*|DOMAIN=$DOMAIN|; s|^ACME_EMAIL=.*|ACME_EMAIL=$ACME_EMAIL|" .env
chmod 600 .env

schritt "Website mit n8n verbinden"
cat > "$HIER/config.js" <<EOF
// Von deploy/setup.sh erzeugt.
window.ANFRAGEKLAR = {
  WEBHOOK_URL: "https://n8n.$DOMAIN/webhook/anfrage",
};
EOF
mkdir -p import
# Workflow so vorbereiten, dass nur die eigene Website Anfragen schicken darf (CORS)
sed "s|\"allowedOrigins\": \"\\*\"|\"allowedOrigins\": \"https://$DOMAIN\"|" \
  "$REPO/automation/n8n/workflows/01-ki-lead-responder.json" > import/01-ki-lead-responder.json
grep -q "https://$DOMAIN" import/01-ki-lead-responder.json || fehler "CORS-Einstellung im Workflow nicht gefunden"

schritt "DNS prüfen"
IP="$(curl -fsS4 https://api.ipify.org || true)"
for name in "$DOMAIN" "www.$DOMAIN" "n8n.$DOMAIN"; do
  zeigt="$(dig +short A "$name" | tail -n1)"
  if [[ -n "$IP" && "$zeigt" == "$IP" ]]; then
    echo "  ok: $name -> $IP"
  else
    echo "  WARNUNG: $name zeigt auf '${zeigt:-nichts}', Server hat '$IP'. A-Eintrag beim Domain-Anbieter setzen."
    echo "           Ohne korrekten DNS-Eintrag klappt HTTPS nicht (Caddy versucht es später erneut)."
  fi
done

schritt "Dienste starten"
docker compose pull -q
docker compose up -d

schritt "Workflow in n8n importieren"
for i in $(seq 1 30); do
  docker compose exec -T n8n n8n --version >/dev/null 2>&1 && break
  sleep 2
done
if docker compose exec -T n8n n8n list:workflow 2>/dev/null | grep -q "KI-Lead-Responder"; then
  echo "  Workflow ist schon vorhanden – nicht erneut importiert."
else
  docker compose exec -T n8n n8n import:workflow --input=/import/01-ki-lead-responder.json
fi

schritt "Tägliche Sicherung einrichten (03:15 Uhr, 14 Tage aufbewahrt)"
chmod +x "$HIER/backup.sh"
echo "15 3 * * * root $HIER/backup.sh >> /var/log/anfrageklar-backup.log 2>&1" > /etc/cron.d/anfrageklar-backup

cat <<EOF

$(printf '\033[1;32m')Fertig.$(printf '\033[0m')

  Website:  https://$DOMAIN
  n8n:      https://n8n.$DOMAIN   (beim ersten Aufruf Owner-Konto anlegen)

Weiter mit Schritt 6 in deploy/ANLEITUNG.md (Zugangsdaten in n8n eintragen,
Workflow veröffentlichen, testen).

WICHTIG: Sichere die Datei $HIER/.env an einem zweiten Ort
(z. B. Passwort-Manager). Ohne N8N_ENCRYPTION_KEY sind gespeicherte
Zugangsdaten nach einer Wiederherstellung unbrauchbar.
EOF
