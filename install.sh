#!/bin/bash
# DebTv Installer - Делаем из старого ноута пиздатую ТВ-приставку
# Запускать от root или с sudo на свежем Debian 13 (bare, без DE)

set -e

echo "📺 DebTv Installer запущен! Делаем красоту..."

# Обновление системы
apt update && apt upgrade -y

# Базовые пакеты для ТВ-бокса
apt install -y \
  xorg \
  openbox \
  python3 python3-pip python3-venv \
  git curl wget \
  network-manager bluez \
  pulseaudio pavucontrol \
  mesa-utils \
  firmware-atheros \
  firmware-misc-nonfree \
  unclutter xdotool wmctrl \
  retroarch libretro-* \
  chromium \
  mpv vlc \
  firefox-esr \
  flatpak \
  joystick joycond \
  udev \
  plymouth \
  lightdm \
  build-essential python3-dev

# Для геймпадов
apt install -y xboxdrv qjoypad antimicrox || true

# Клонируем репо
echo "📂 Клонируем DebTv..."
cd /opt
rm -rf DebTv
git clone https://github.com/loktevkostya98/DebTv.git
cd DebTv
chown -R $SUDO_USER:$SUDO_USER /opt/DebTv || true

# Создаём venv для оболочки
python3 -m venv /opt/DebTv/venv
source /opt/DebTv/venv/bin/activate
pip install --upgrade pip
pip install PyQt6 requests psutil  # или другие зависимости по ходу

# Настраиваем автостарт оболочки (пока заглушка)
cat > /etc/xdg/openbox/autostart << 'EOF'
# DebTv autostart
unclutter -idle 3 &
# Запуск нашей оболочки (когда будет готова)
# /opt/DebTv/venv/bin/python /opt/DebTv/shell/main.py &
EOF

# Настройки для железа Acer B113
echo "⚙️ Настраиваем под железо..."
# WiFi, BT, звук, графика — допишем по мере надобности

# Создаём пользователя если нужно
# adduser tvuser || true

echo "✅ Базовая установка готова!"
echo "Дальше разрабатываем оболочку, магазин, эмуляторы..."
echo "Репо: https://github.com/loktevkostya98/DebTv"
echo "Перезагрузи и наслаждайся пиздатой приставкой! 🔥"

# Сделай скрипт исполняемым
chmod +x /opt/DebTv/install.sh || true
