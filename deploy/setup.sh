#!/usr/bin/env bash
# Einmalige Einrichtung eines frischen Servers (Ubuntu 24.04 oder Debian 12) als root.
#   sudo bash deploy/setup.sh deine-domain.ch deine@email.ch
# Darf mehrfach laufen: vorhandene .env, Kundenordner und Daten bleiben erhalten.
# Danach Kunden einspielen: sudo python3 deploy/kunde.py ausrollen <kunde>
set -euo pipefail

DOMAIN="${1:-}"
ACME_EMAIL="${2:-}"
HIER="$(cd "$(dirname "${BASH_SOURCE[0]}")" && pwd)"
REPO="$(dirname "$HIER")"
EIGENER_KUNDE="betreiber"   # Kundenordner für die Anfragen über deine eigene Website

schritt() { printf '\n\033[1;34m==> %s\033[0m\n' "$*"; }
fehler() { printf '\033[1;31mFehler: %s\033[0m\n' "$*" >&2; exit 1; }

[[ $EUID -eq 0 ]] || fehler "Bitte als root ausführen: sudo bash $0 DOMAIN E-MAIL"
[[ -n "$DOMAIN" && -n "$ACME_EMAIL" ]] || fehler "Aufruf: sudo bash $0 deine-domain.ch deine@email.ch"
[[ "$DOMAIN" =~ ^[a-z0-9.-]+\.[a-z]{2,}$ ]] || fehler "Domain sieht ungültig aus (ohne https:// und ohne www): $DOMAIN"
# shellcheck source=/dev/null
. /etc/os-release
[[ "$ID" == "ubuntu" || "$ID" == "debian" ]] || fehler "Getestet für Ubuntu/Debian, gefunden: $ID"

schritt "System aktualisieren und Grundpakete installieren"
export DEBIAN_FRONTEND=noninteractive
apt-get update -q
apt-get upgrade -yq
apt-get install -yq ca-certificates curl gnupg ufw unattended-upgrades dnsutils python3 openssl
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

schritt "SSH: Anmeldung nur mit Schlüssel"
SSH_STATUS=0
bash "$HIER/ssh_absichern.sh" || SSH_STATUS=$?   # schaltet nur ab, wenn diese Sitzung einen Schlüssel nutzt

schritt "Konfiguration (.env) anlegen"
cd "$HIER"
if [[ ! -f .env ]]; then
  cp .env.example .env
  sed -i "s|^N8N_ENCRYPTION_KEY=.*|N8N_ENCRYPTION_KEY=$(openssl rand -hex 32)|" .env
fi
sed -i "s|^DOMAIN=.*|DOMAIN=$DOMAIN|; s|^ACME_EMAIL=.*|ACME_EMAIL=$ACME_EMAIL|" .env
grep -q '^EDITOR_BENUTZER=' .env || echo 'EDITOR_BENUTZER=betreiber' >> .env
grep -q '^EDITOR_PASSWORT_HASH=' .env || echo 'EDITOR_PASSWORT_HASH=' >> .env
chmod 600 .env

schritt "Website mit dem eigenen Posteingang verbinden"
# Vor jedem docker-Befehl anlegen: sonst legt Docker an dieser Stelle einen Ordner an.
cat > "$HIER/config.js" <<EOF
// Von deploy/setup.sh erzeugt. Kundenordner: automation/kunden/$EIGENER_KUNDE/
window.ANFRAGEKLAR = {
  WEBHOOK_URL: "https://n8n.$DOMAIN/webhook/$EIGENER_KUNDE-anfrage",
};
EOF
mkdir -p "$REPO/automation/kunden"

schritt "Editor-Passwort (zusätzlicher Schutz vor dem n8n-Editor; Formulare bleiben öffentlich)"
docker compose pull -q
EDITOR_PASSWORT=""
if grep -q '^EDITOR_PASSWORT_HASH=$' .env; then
  EDITOR_PASSWORT="$(openssl rand -base64 24 | tr -d '/+=' | cut -c1-24)"
  # Passwort über die Standardeingabe, damit es nicht in der Prozessliste steht
  HASH="$(printf '%s\n' "$EDITOR_PASSWORT" | docker run --rm -i caddy:2 caddy hash-password | tail -n1)"
  [[ "$HASH" == \$2* ]] || fehler "Passwort-Hash konnte nicht erzeugt werden"
  # base64, damit keine $-Zeichen in der .env stehen (Caddy akzeptiert beide Formen)
  sed -i "s|^EDITOR_PASSWORT_HASH=.*|EDITOR_PASSWORT_HASH=$(printf '%s' "$HASH" | base64 -w0)|" .env
  echo "  Neues Editor-Passwort erzeugt (wird am Ende angezeigt)."
else
  echo "  Vorhanden. Neues Passwort: Zeile EDITOR_PASSWORT_HASH= in deploy/.env leeren, setup.sh erneut starten."
fi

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
docker compose up -d   # übernimmt geänderte Einstellungen aus .env automatisch

schritt "Nächtliche Aufgaben: Sicherung (03:15, 14 Tage aufbewahrt), KI-Postfächer aufräumen (03:45)"
chmod +x "$HIER/backup.sh"
echo "15 3 * * * root $HIER/backup.sh >> /var/log/anfrageklar-backup.log 2>&1" > /etc/cron.d/anfrageklar-backup
# Mails in den KI-Postfächern nach 30 Tagen löschen (AVV Ziffer 7.1 und Anhang 1)
echo "45 3 * * * root cd $REPO && python3 deploy/kunde.py aufraeumen >> /var/log/anfrageklar-aufraeumen.log 2>&1" \
  > /etc/cron.d/anfrageklar-aufraeumen

cat <<EOF

$(printf '\033[1;32m')Fertig.$(printf '\033[0m')

  Website:  https://$DOMAIN
  n8n:      https://n8n.$DOMAIN
EOF
if [[ -n "$EDITOR_PASSWORT" ]]; then
  cat <<EOF

  Editor-Passwort (der Browser fragt zuerst danach, dann kommt der n8n-Login):
    Benutzer: betreiber
    Passwort: $EDITOR_PASSWORT
  Jetzt im Passwort-Manager speichern. Es wird nicht noch einmal angezeigt.
EOF
fi
case "$SSH_STATUS" in
  0) cat <<EOF

  SSH: Die Passwort-Anmeldung ist jetzt abgeschaltet. Öffne ein zweites Terminal und
  melde dich neu an: ssh ${SUDO_USER:-root}@${IP:-SERVER-IP}
  Schliesse dieses Fenster erst, wenn das klappt.
EOF
    ;;
  10) ;;
  20) cat <<EOF

  SSH: WARNUNG, die Passwort-Anmeldung ist noch eingeschaltet. Der AVV (Anhang 1) verspricht
  Anmeldung nur mit Schlüssel. Schlüssel hinterlegen (deploy/ANLEITUNG.md, Schritt 4), mit
  dem Schlüssel neu anmelden, dann: sudo bash deploy/ssh_absichern.sh
EOF
    ;;
  *) printf '\n  SSH: WARNUNG, die Härtung ist fehlgeschlagen. Meldung siehe Schritt «SSH: Anmeldung nur mit Schlüssel».\n' ;;
esac
cat <<EOF

Weiter mit deploy/ANLEITUNG.md, Schritte 8 bis 10:
  1. n8n öffnen, Owner-Konto anlegen, Zwei-Faktor-Anmeldung einschalten
  2. Eigenen Posteingang einspielen: sudo python3 deploy/kunde.py ausrollen $EIGENER_KUNDE

WICHTIG: Sichere die Datei $HIER/.env an einem zweiten Ort
(z. B. Passwort-Manager). Ohne N8N_ENCRYPTION_KEY sind gespeicherte
Zugangsdaten nach einer Wiederherstellung unbrauchbar.
EOF
