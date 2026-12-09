#!/bin/bash
# Экран загрузки DebTv через Plymouth

set -e

echo "📺 Настраиваем экран загрузки..."

apt install -y plymouth plymouth-themes || true

# GRUB quiet splash
sed -i 's/GRUB_CMDLINE_LINUX_DEFAULT=".*"/GRUB_CMDLINE_LINUX_DEFAULT="quiet splash"/' /etc/default/grub || \
  echo 'GRUB_CMDLINE_LINUX_DEFAULT="quiet splash"' >> /etc/default/grub

# Разрешение под экран 1366x768
sed -i 's/#GRUB_GFXMODE=.*/GRUB_GFXMODE=1366x768/' /etc/default/grub || true

update-grub || true

# Тема Plymouth (простая)
plymouth-set-default-theme spinner -R || plymouth-set-default-theme text -R || true

echo "✅ Экран загрузки настроен. Перезагрузи для проверки."
