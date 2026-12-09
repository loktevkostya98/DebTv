#!/bin/bash
# Фоновое обновление, только если оно есть. Во время фильма или игры пакеты не трогаем.
set -u
STATE=/home/debtv/.config/debtv
STATUS="$STATE/store.status"
LOG="$STATE/store.log"
mkdir -p "$STATE"
touch "$STATUS" "$LOG"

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

echo "идёт: проверка обновлений" > "$STATUS"
{
  echo "---- $(date '+%F %T') обновление"
  export DEBIAN_FRONTEND=noninteractive
  run apt-get update -qq || true
  if pgrep -u debtv -f "chromium|chrome|mpv|retroarch|spotify|kodi|vlc|celluloid|iptvnator" >/dev/null 2>&1; then
    echo "идёт просмотр или игра — обновление пакетов отложено" > "$STATUS"
  else
    count=$(run apt-get -s upgrade | grep -c '^Inst ' || true)
    if [[ "${count:-0}" -gt 0 ]]; then
      echo "идёт: обновление пакетов ($count)" > "$STATUS"
      run apt-get upgrade -y || true
      echo "готово: обновлено пакетов $count" > "$STATUS"
    else
      echo "обновлений нет" > "$STATUS"
    fi
  fi
  if [[ -d /opt/DebTv/.git ]]; then
    if [[ ${EUID:-$(id -u)} -eq 0 ]]; then
      sudo -u debtv git -C /opt/DebTv pull --ff-only || true
      chown -R debtv:debtv /opt/DebTv || true
    else
      git -C /opt/DebTv pull --ff-only || true
    fi
  fi
  if command -v flatpak >/dev/null; then
    run flatpak update -y --noninteractive || true
  fi
} >> "$LOG" 2>&1
chown debtv:debtv "$STATUS" "$LOG" 2>/dev/null || true
echo "проверка закончена"
