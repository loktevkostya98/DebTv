#!/bin/bash
# Настройка геймпадов для DebTv
# Xbox 360 / One, PS3 (Bluetooth), PS4

set -e

echo "🎮 Настраиваем геймпады..."

# Пакеты
apt install -y xboxdrv joycond bluez bluez-tools python3-evdev || true

# Для Xbox 360 беспроводного (адаптер)
echo "options xboxdrv silent=1" > /etc/modprobe.d/xboxdrv.conf || true

# Для PS3 по Bluetooth (через sixpair или bluez)
# TODO: автоматическое сопряжение PS3

# udev правила для доступа
cat > /etc/udev/rules.d/99-deb-tv-gamepads.rules << 'EOF'
# Xbox / generic gamepads
SUBSYSTEM=="input", ATTRS{name}=="*Xbox*", MODE="0666"
SUBSYSTEM=="input", ATTRS{name}=="*Wireless Controller*", MODE="0666"
SUBSYSTEM=="input", ATTRS{name}=="*PLAYSTATION*", MODE="0666"
EOF

udevadm control --reload-rules
udevadm trigger

echo "✅ Геймпады настроены (базово). Допиливаем в оболочке."
