#!/bin/bash
# Фоновая установка и обновление. Оболочку не держит.
set -u
KIND="${1:-}"
PKG="${2:-}"
if [[ "$KIND" == "upgrade" ]]; then
  exec bash /opt/DebTv/scripts/auto_update.sh
fi
STATE=/home/debtv/.config/debtv
STATUS="$STATE/store.status"
LOG="$STATE/store.log"
mkdir -p "$STATE"
touch "$STATUS" "$LOG"
chown debtv:debtv "$STATUS" "$LOG" 2>/dev/null || true

exec 9>/tmp/debtv-store.lock
if ! flock -n 9; then
  echo "занято: уже идёт другая задача" > "$STATUS"
  exit 0
fi

run() {
  if [[ ${EUID:-$(id -u)} -eq 0 ]]; then
    "$@"
  else
    sudo -n "$@"
  fi
}

finish() {
  echo "$1" > "$STATUS"
  chown debtv:debtv "$STATUS" "$LOG" 2>/dev/null || true
}

echo "идёт: ${KIND} ${PKG}" > "$STATUS"
{
  echo "---- $(date '+%F %T') $KIND $PKG"
  export DEBIAN_FRONTEND=noninteractive
  case "$KIND" in
    apt)
      run apt-get install -y "$PKG"
      ;;
    upgrade-one)
      run apt-get install -y --only-upgrade "$PKG"
      ;;
    flatpak)
      run flatpak install -y --noninteractive flathub "$PKG"
      ;;
    flathub)
      run flatpak remote-add --if-not-exists flathub https://dl.flathub.org/repo/flathub.flatpakrepo
      ;;
    script)
      bash "$PKG"
      ;;
    upgrade)
      bash /opt/DebTv/scripts/auto_update.sh
      ;;
    *)
      echo "неизвестная задача: $KIND"
      finish "ошибка: неизвестная задача"
      exit 1
      ;;
  esac
} >> "$LOG" 2>&1
code=$?
if [[ "$KIND" == "upgrade" ]]; then
  exit "$code"
fi
if [[ "$code" -eq 0 ]]; then
  finish "готово: ${KIND} ${PKG}"
else
  finish "ошибка: ${KIND} ${PKG}"
fi
exit "$code"
