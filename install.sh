#!/bin/bash
# DebTv — одна команда. Debian, Flathub, Spotify, Chrome, оболочка XMB.
set -euo pipefail

echo "DebTv: ставим систему"

export DEBIAN_FRONTEND=noninteractive

enable_debian_components() {
  local f
  shopt -s nullglob
  for f in /etc/apt/sources.list /etc/apt/sources.list.d/*; do
    [[ -f "$f" ]] || continue
    awk '
      function ensure(line) {
        if (line !~ /(^| )contrib($| )/) line = line " contrib"
        if (line !~ /(^| )non-free($| )/) line = line " non-free"
        if (line !~ /non-free-firmware/) line = line " non-free-firmware"
        return line
      }
      /^Components:/ { print ensure($0); next }
      $1 == "deb" { print ensure($0); next }
      { print }
    ' "$f" > "$f.tmp" && mv "$f.tmp" "$f"
  done
}

enable_debian_components
apt-get update
apt-get upgrade -y || true

install_pkg() {
  if apt-get install -y "$1"; then
    return 0
  fi
  echo "Нет пакета $1, идём дальше"
  return 0
}

for pkg in \
  xorg openbox lightdm \
  python3 python3-pip python3-venv python3-pyqt6 \
  git curl wget ca-certificates gnupg \
  network-manager network-manager-gnome \
  bluez bluez-tools \
  pipewire pipewire-pulse wireplumber pavucontrol alsa-utils \
  mesa-utils \
  firmware-atheros firmware-misc-nonfree \
  unclutter xdotool wmctrl \
  retroarch libretro-core-info \
  chromium mpv vlc kodi celluloid firefox-esr \
  flatpak \
  joystick xboxdrv \
  udev plymouth plymouth-themes \
  build-essential python3-dev \
  pcmanfm xterm fonts-dejavu fonts-firacode \
  yt-dlp ffmpeg \
  cron sudo \
  strawberry smplayer audacious \
  libretro-snes9x libretro-nestopia libretro-genesisplusgx \
  libretro-gambatte libretro-mgba libretro-pcsx-rearmed
do
  install_pkg "$pkg"
done

if ! id -u debtv >/dev/null 2>&1; then
  useradd -m -s /bin/bash -G video,audio,input,netdev,bluetooth,sudo debtv
  echo "debtv:debtv" | chpasswd
fi
usermod -aG video,audio,input,netdev,bluetooth,sudo debtv || true
install -d -m 755 /home/debtv/ROMs
for system in nes snes megadrive gb gba psx; do
  install -d -o debtv -g debtv "/home/debtv/ROMs/${system}"
done
chown debtv:debtv /home/debtv/ROMs
echo "Коммерческие образы не скачиваются. Свои файлы клади в /home/debtv/ROMs/<система>."

cat > /etc/sudoers.d/debtv << 'EOF'
debtv ALL=(ALL) NOPASSWD: /usr/bin/apt-get, /usr/bin/apt, /usr/bin/systemctl, /usr/bin/poweroff, /usr/bin/reboot, /usr/bin/flatpak, /usr/bin/nmcli
EOF
chmod 440 /etc/sudoers.d/debtv

install -d -m 755 /etc/apt/keyrings
install_apt_key() {
  local url="$1" dest="$2" tmp
  tmp=$(mktemp)
  if ! curl -fsSL "$url" -o "$tmp"; then
    rm -f "$tmp"
    return 1
  fi
  if gpg --dearmor < "$tmp" > "$dest" 2>/dev/null && [[ -s "$dest" ]]; then
    rm -f "$tmp"
    return 0
  fi
  mv "$tmp" "$dest"
  [[ -s "$dest" ]]
}

if install_apt_key https://download.spotify.com/debian/pubkey_6224F9941A8AA6D1.gpg /etc/apt/keyrings/spotify.gpg; then
  echo 'deb [signed-by=/etc/apt/keyrings/spotify.gpg] https://repository.spotify.com stable non-free' \
    > /etc/apt/sources.list.d/spotify.list
  apt-get update || true
  apt-get install -y spotify-client || true
else
  echo "Репозиторий Spotify недоступен"
fi

if install_apt_key https://dl.google.com/linux/linux_signing_key.pub /etc/apt/keyrings/google-chrome.gpg; then
  echo 'deb [arch=amd64 signed-by=/etc/apt/keyrings/google-chrome.gpg] https://dl.google.com/linux/chrome/deb/ stable main' \
    > /etc/apt/sources.list.d/google-chrome.list
  apt-get update || true
  apt-get install -y google-chrome-stable || true
else
  echo "Chrome не скачался, Netflix откроется в Chromium"
fi

flatpak remote-add --if-not-exists flathub https://dl.flathub.org/repo/flathub.flatpakrepo || true
flatpak install -y --noninteractive flathub io.freetubeapp.FreeTube app.ytmdesktop.ytmdesktop || true

cd /opt
rm -rf DebTv
git clone https://github.com/loktevkostya98/DebTv.git
chown -R debtv:debtv /opt/DebTv

python3 -m venv /opt/DebTv/venv
/opt/DebTv/venv/bin/pip install --upgrade pip
/opt/DebTv/venv/bin/pip install PyQt6 requests psutil PyQt6-WebEngine || \
  /opt/DebTv/venv/bin/pip install PyQt6 requests psutil

sudo -u debtv mkdir -p /home/debtv/.config/debtv
if [[ ! -f /home/debtv/.config/debtv/iptv.m3u ]]; then
  cp /opt/DebTv/configs/iptv.m3u /home/debtv/.config/debtv/iptv.m3u
  chown debtv:debtv /home/debtv/.config/debtv/iptv.m3u
fi
if [[ ! -f /home/debtv/.config/debtv/radio.m3u ]]; then
  cp /opt/DebTv/configs/radio.m3u /home/debtv/.config/debtv/radio.m3u
  chown debtv:debtv /home/debtv/.config/debtv/radio.m3u
fi

mkdir -p /etc/xdg/openbox
cat > /etc/xdg/openbox/autostart << 'EOF'
unclutter -idle 2 &
mkdir -p /home/debtv/.config/debtv
if [[ -x /opt/DebTv/venv/bin/python ]]; then
  /opt/DebTv/venv/bin/python /opt/DebTv/shell/main.py >> /home/debtv/.config/debtv/shell.log 2>&1 &
else
  python3 /opt/DebTv/shell/main.py >> /home/debtv/.config/debtv/shell.log 2>&1 &
fi
EOF

cp /opt/DebTv/configs/debtv.service /etc/systemd/system/ || true
systemctl daemon-reload || true
systemctl enable NetworkManager bluetooth || true
systemctl start NetworkManager bluetooth || true

systemctl set-default graphical.target
systemctl enable lightdm || true
mkdir -p /etc/lightdm/lightdm.conf.d
cat > /etc/lightdm/lightdm.conf.d/50-debtv.conf << 'EOF'
[Seat:*]
autologin-user=debtv
autologin-user-timeout=0
autologin-session=openbox
EOF

bash /opt/DebTv/scripts/setup_gamepads.sh || true
bash /opt/DebTv/scripts/setup_boot.sh || true
bash /opt/DebTv/scripts/setup_terminal.sh || true
bash /opt/DebTv/scripts/install_yandex_music.sh || true

echo "0 */6 * * * root /opt/DebTv/scripts/auto_update.sh >> /var/log/debtv-update.log 2>&1" > /etc/cron.d/debtv-update
chmod 644 /etc/cron.d/debtv-update

chmod +x /opt/DebTv/install.sh /opt/DebTv/scripts/*.sh /opt/DebTv/clients/*.py /opt/DebTv/shell/*.py 2>/dev/null || true

echo "Готово. Логин debtv / debtv. Репо: https://github.com/loktevkostya98/DebTv"
