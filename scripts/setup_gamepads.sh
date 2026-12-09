#!/bin/bash
# Настройка геймпадов для DebTv
# Xbox 360/One, PS3 (BT), PS4

set -e

echo "🎮 Настраиваем геймпады..."

# Пакеты
for pkg in xboxdrv bluez bluez-tools python3-evdev; do
  apt-get install -y "$pkg" || true
done

# Для Xbox 360
echo "options xboxdrv silent=1" > /etc/modprobe.d/xboxdrv.conf || true

# udev правила
cat > /etc/udev/rules.d/99-debtv-gamepads.rules << 'EOF'
SUBSYSTEM=="input", ATTRS{name}=="*Xbox*", MODE="0666"
SUBSYSTEM=="input", ATTRS{name}=="*Wireless Controller*", MODE="0666"
SUBSYSTEM=="input", ATTRS{name}=="*PLAYSTATION*", MODE="0666"
SUBSYSTEM=="input", ATTRS{name}=="*Sony*", MODE="0666"
EOF

udevadm control --reload-rules
udevadm trigger || true

echo "Для PS3 по Bluetooth:"
echo "  bluetoothctl power on"
echo "  bluetoothctl agent on"
echo "  bluetoothctl scan on"
echo "  # потом pair и trust MAC геймпада"

echo "✅ Геймпады настроены базово. D-pad работает в меню."
