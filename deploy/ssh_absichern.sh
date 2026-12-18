#!/usr/bin/env bash
# SSH-Anmeldung nur noch mit Schlüssel (AVV Anhang 1). Von setup.sh aufgerufen; einzeln:
#   sudo bash deploy/ssh_absichern.sh
# Die Passwort-Anmeldung wird nur abgeschaltet, wenn diese Sitzung selbst mit einem SSH-Schlüssel
# angemeldet ist. Wer mit Passwort, in tmux oder über die Konsole des Hosters arbeitet, bekommt
# eine Warnung, und nichts wird geändert. So sperrt sich niemand aus.
# Rückgängig, z. B. über die Konsole des Hosters:
#   rm /etc/ssh/sshd_config.d/10-anfrageklar.conf && systemctl reload ssh
# Rückgabewert: 0 jetzt abgeschaltet, 10 schon abgeschaltet, 20 nicht abgeschaltet (Warnung), 1 Fehler
set -euo pipefail

DATEI=/etc/ssh/sshd_config.d/10-anfrageklar.conf   # 10-: gilt vor 50-cloud-init.conf

[[ $EUID -eq 0 ]] || { echo "Bitte als root ausführen: sudo bash $0" >&2; exit 1; }
if ! command -v sshd >/dev/null; then
  echo "  Kein SSH-Server installiert, nichts zu tun."
  exit 10
fi
if [[ -f "$DATEI" ]] && grep -qx 'PasswordAuthentication no' "$DATEI"; then
  echo "  Passwort-Anmeldung per SSH ist bereits abgeschaltet ($DATEI)."
  exit 10
fi

# sshd protokolliert jede Anmeldung mit Methode und Prozessnummer («Accepted publickey for …»).
# Der sshd-Prozess dieser Sitzung ist ein Elternprozess dieser Shell.
sitzung_mit_schluessel() {
  local pid=$$ name pids="" protokoll letzte
  while [[ -n "$pid" && "$pid" -gt 1 ]]; do
    name="$(cat "/proc/$pid/comm" 2>/dev/null || true)"
    if [[ "$name" == sshd || "$name" == sshd-session ]]; then
      pids+="${pids:+|}$pid"
    fi
    pid="$(awk '/^PPid:/ {print $2}' "/proc/$pid/status" 2>/dev/null || true)"
  done
  [[ -n "$pids" ]] || return 1
  protokoll="$(journalctl -q -b -t sshd -t sshd-session 2>/dev/null || true)"
  [[ -n "$protokoll" ]] || protokoll="$(cat /var/log/auth.log 2>/dev/null || true)"
  # Die letzte Anmeldung dieser Prozessnummer zählt (Nummern werden wiederverwendet).
  letzte="$(grep -E "sshd(-session)?\[($pids)\]: Accepted " <<<"$protokoll" | tail -n 1 || true)"
  [[ "$letzte" == *"Accepted publickey for "* ]]
}

if ! sitzung_mit_schluessel; then
  cat <<EOF
  WARNUNG: Passwort-Anmeldung per SSH bleibt eingeschaltet. Diese Sitzung ist nicht mit einem
  SSH-Schlüssel angemeldet oder läuft nicht direkt über SSH (sondern z. B. in tmux oder in der
  Konsole des Hosters). Ohne Schlüssel käme danach niemand mehr auf den Server.
  So geht es: Schlüssel hinterlegen (deploy/ANLEITUNG.md, Schritt 4), mit dem Schlüssel neu
  anmelden, dann: sudo bash deploy/ssh_absichern.sh
EOF
  exit 20
fi
if [[ ! -d /etc/ssh/sshd_config.d ]]; then
  echo "  FEHLER: /etc/ssh/sshd_config.d fehlt (System zu alt?). Nichts geändert." >&2
  exit 1
fi

mkdir -p /run/sshd   # braucht «sshd -t»; fehlt, solange SSH nur über den Socket gestartet wurde
cat > "$DATEI" <<'EOF'
# Angelegt von deploy/ssh_absichern.sh: Anmeldung nur mit SSH-Schlüssel (AVV Anhang 1).
# Rückgängig: Datei löschen, dann «systemctl reload ssh».
PasswordAuthentication no
KbdInteractiveAuthentication no
PermitRootLogin prohibit-password
EOF
chmod 644 "$DATEI"

if ! sshd -t; then
  rm -f "$DATEI"
  echo "  FEHLER: sshd meldet einen Fehler in der SSH-Konfiguration (Datei und Zeile stehen darüber)." >&2
  echo "  Nichts geändert." >&2
  exit 1
fi
wirksam="$(sshd -T 2>/dev/null || true)"
if ! grep -qx 'passwordauthentication no' <<<"$wirksam"; then
  rm -f "$DATEI"
  echo "  FEHLER: Die Einstellung wirkt nicht. Steht «Include /etc/ssh/sshd_config.d/*.conf»" >&2
  echo "  oben in /etc/ssh/sshd_config? Nichts geändert." >&2
  exit 1
fi
# Laufende Sitzungen bleiben offen; neue Anmeldungen brauchen ab jetzt den Schlüssel.
systemctl try-reload-or-restart ssh 2>/dev/null || systemctl try-reload-or-restart sshd 2>/dev/null || true
echo "  Passwort-Anmeldung per SSH abgeschaltet: Anmeldung nur noch mit Schlüssel."
echo "  Jetzt in einem zweiten Terminal neu anmelden. Dieses Fenster erst schliessen, wenn das klappt."
exit 0
