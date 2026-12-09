#!/bin/bash
# DebTv auto-update — фоновое обновление неиспользуемых приложений
# Запускать по cron или systemd timer

set -e

echo "🔄 Проверяем обновления..."

apt update -qq

# Обновляем только если нет активных пользователей на графике (простая проверка)
if ! who | grep -q debtv; then
  apt upgrade -y
  echo "Система обновлена в фоне"
else
  echo "Пользователь активен — пропускаем обновление"
fi

# Обновление репо оболочки
cd /opt/DebTv && git pull || true
