#!/bin/bash
# DebTv Installer v0.5 - Делаем из старого ноута пиздатую ТВ-приставку
# Системно, без заглушек. Запускать от root на голом Debian 13.

set -e

echo "📺 DebTv Installer v0.5 запущен! Делаем системно..."

apt update && apt upgrade -y

apt install -y \
  xorg openbox lightdm \
  python3 python3-pip python3-venv \
  git curl wget \
  network-manager network-manager-gnome \
  bluez bluez-tools \
  pulseaudio pavucontrol \
  mesa-utils \
  firmware-atheros firmware-misc-nonfree \
  unclutter xdotool wmctrl \
  retroarch libretro-core-info \
  chromium mpv vlc firefox-esr \
  flatpak \
  joystick joycond xboxdrv \
  udev plymouth plymouth-themes \
  build-essential python3-dev \
  pcmanfm xterm fonts-dejavu \
  yt-dlp ffmpeg \
  cron

# Пользователь системный
if ! id -u debtv >/dev/null 2>&1; then
  useradd -m -s /bin/bash -G video,audio,input,netdev,bluetooth debtv
  echo "debtv:debtv" | chpasswd
fi

# Клонируем
cd /opt
rm -rf DebTv
git clone https://github.com/loktevkostya98/DebTv.git
chown -R debtv:debtv /opt/DebTv

# venv
python3 -m venv /opt/DebTv/venv
/opt/DebTv/venv/bin/pip install --upgrade pip
/opt/DebTv/venv/bin/pip install PyQt6 requests psutil

# Openbox autostart
mkdir -p /etc/xdg/openbox
cat > /etc/xdg/openbox/autostart << 'EOF'
unclutter -idle 2 &
/opt/DebTv/venv/bin/python /opt/DebTv/shell/main.py &
EOF

# Systemd
cp /opt/DebTv/configs/debtv.service /etc/systemd/system/
systemctl daemon-reload

# Сервисы
systemctl enable NetworkManager bluetooth
systemctl start NetworkManager bluetooth || true

# Геймпады + boot splash
bash /opt/DebTv/scripts/setup_gamepads.sh || true
bash /opt/DebTv/scripts/setup_boot.sh || true

# Автообновления по cron (каждые 6 часов)
echo "0 */6 * * * root /opt/DebTv/scripts/auto_update.sh >> /var/log/debtv-update.log 2>&1" > /etc/cron.d/debtv-update
chmod 644 /etc/cron.d/debtv-update

# Права
usermod -aG video,audio,input debtv || true

echo "✅ Установка завершена системно!"
echo "Пользователь: debtv / debtv"
echo "Перезагрузи — экран загрузки + оболочка."
echo "Репо: https://github.com/loktevkostya98/DebTv"
echo "Делаем пиздато! 🔥"

chmod +x /opt/DebTv/install.sh /opt/DebTv/scripts/*.sh /opt/DebTv/clients/*.py 2>/dev/null || true
