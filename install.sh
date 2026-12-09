#!/bin/bash
# DebTv Installer v0.2 - Делаем из старого ноута пиздатую ТВ-приставку
# Запускать от root или с sudo на свежем Debian 13 (bare, без DE)

set -e

echo "📺 DebTv Installer запущен! Делаем красоту..."

# Обновление системы
apt update && apt upgrade -y

# Базовые пакеты для ТВ-бокса
apt install -y \
  xorg \
  openbox \
  lightdm \
  python3 python3-pip python3-venv \
  git curl wget \
  network-manager network-manager-gnome \
  bluez bluez-tools \
  pulseaudio pavucontrol \
  mesa-utils \
  firmware-atheros \
  firmware-misc-nonfree \
  unclutter xdotool wmctrl \
  retroarch libretro-core-info \
  chromium \
  mpv vlc \
  firefox-esr \
  flatpak \
  joystick joycond xboxdrv \
  udev \
  plymouth \
  build-essential python3-dev \
  pcmanfm \
  xterm \
  fonts-dejavu

# Для геймпадов
apt install -y antimicrox || true

# Клонируем репо
echo "📂 Клонируем DebTv..."
cd /opt
rm -rf DebTv
git clone https://github.com/loktevkostya98/DebTv.git
cd DebTv
chown -R ${SUDO_USER:-root}:${SUDO_USER:-root} /opt/DebTv || true

# Создаём venv для оболочки
python3 -m venv /opt/DebTv/venv
/opt/DebTv/venv/bin/pip install --upgrade pip
/opt/DebTv/venv/bin/pip install PyQt6 requests psutil

# Автостарт оболочки
mkdir -p /etc/xdg/openbox
cat > /etc/xdg/openbox/autostart << 'EOF'
# DebTv autostart
unclutter -idle 2 &
/opt/DebTv/venv/bin/python /opt/DebTv/shell/main.py &
EOF

# Настройки для железа Acer B113
echo "⚙️ Настраиваем под железо..."
# Включаем сервисы
systemctl enable NetworkManager bluetooth
systemctl start NetworkManager bluetooth || true

# Геймпады
if [ -f /opt/DebTv/scripts/setup_gamepads.sh ]; then
  bash /opt/DebTv/scripts/setup_gamepads.sh || true
fi

echo "✅ Установка готова!"
echo "Перезагрузи — оболочка стартует автоматически."
echo "Репо: https://github.com/loktevkostya98/DebTv"
echo "Делаем пиздато! 🔥"

chmod +x /opt/DebTv/install.sh /opt/DebTv/scripts/*.sh 2>/dev/null || true
