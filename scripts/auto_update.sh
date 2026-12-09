#!/bin/bash
# DebTv auto-update — фоновое обновление неиспользуемых приложений
# systemd timer или cron

set -e

echo "🔄 DebTv: проверка обновлений..."

apt update -qq

# Проверяем, есть ли активные графические сессии
if pgrep -u debtv -f "main.py|chromium|mpv|retroarch" >/dev/null; then
  echo "Активные приложения — пропускаем обновление"
else
  apt upgrade -y
  echo "Система обновлена в фоне"
fi

# Обновляем саму оболочку
cd /opt/DebTv && git pull || true

echo "✅ Автообновление завершено"
