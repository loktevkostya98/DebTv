#!/bin/bash
# Фоновое обновление. Пока крутится плеер — apt upgrade не трогаем.
set -euo pipefail

echo "DebTv: проверка обновлений"

export DEBIAN_FRONTEND=noninteractive
apt-get update -qq || true

if pgrep -u debtv -f "chromium|chrome|mpv|retroarch|spotify|kodi|vlc|celluloid|iptvnator" >/dev/null; then
  echo "Идёт просмотр или игра — apt upgrade пропущен"
else
  apt-get upgrade -y || true
  echo "Пакеты обновлены"
fi

if [[ -d /opt/DebTv/.git ]]; then
  git -C /opt/DebTv pull --ff-only || true
fi

if command -v flatpak >/dev/null; then
  flatpak update -y --noninteractive || true
fi

echo "Автообновление завершено"
