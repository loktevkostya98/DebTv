#!/bin/bash
# Свой экран загрузки DebTv. Не спиннер Debian.
set -u

echo "DebTv: экран загрузки"

apt-get install -y plymouth plymouth-themes || true

theme_src=/opt/DebTv/configs/plymouth
theme_dst=/usr/share/plymouth/themes/debtv
mkdir -p "$theme_dst"
cp -f "$theme_src/debtv.plymouth" "$theme_src/debtv.script" "$theme_src/bar.png" "$theme_src/box.png" "$theme_dst/"

if [[ -f /etc/default/grub ]]; then
  if grep -q '^GRUB_CMDLINE_LINUX_DEFAULT=' /etc/default/grub; then
    sed -i 's|^GRUB_CMDLINE_LINUX_DEFAULT=.*|GRUB_CMDLINE_LINUX_DEFAULT="quiet splash loglevel=3 vt.global_cursor_default=0"|' /etc/default/grub
  else
    echo 'GRUB_CMDLINE_LINUX_DEFAULT="quiet splash loglevel=3 vt.global_cursor_default=0"' >> /etc/default/grub
  fi
  if grep -q '^GRUB_GFXMODE=' /etc/default/grub; then
    sed -i 's|^GRUB_GFXMODE=.*|GRUB_GFXMODE=1366x768|' /etc/default/grub
  elif grep -q '^#GRUB_GFXMODE=' /etc/default/grub; then
    sed -i 's|^#GRUB_GFXMODE=.*|GRUB_GFXMODE=1366x768|' /etc/default/grub
  else
    echo 'GRUB_GFXMODE=1366x768' >> /etc/default/grub
  fi
  if grep -q '^GRUB_GFXPAYLOAD_LINUX=' /etc/default/grub; then
    sed -i 's|^GRUB_GFXPAYLOAD_LINUX=.*|GRUB_GFXPAYLOAD_LINUX=keep|' /etc/default/grub
  else
    echo 'GRUB_GFXPAYLOAD_LINUX=keep' >> /etc/default/grub
  fi
fi

cat > /etc/plymouth/plymouthd.conf << 'EOF'
[Daemon]
Theme=debtv
ShowDelay=0
DeviceTimeout=8
EOF

if plymouth-set-default-theme debtv; then
  echo "Тема debtv выбрана"
else
  echo "Тема не встала, смотри /usr/share/plymouth/themes/debtv"
fi

update-initramfs -u || true
update-grub || true

echo "Экран загрузки DebTv записан в initramfs"
