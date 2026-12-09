#!/bin/bash
# Терминал DebTv: тот же тёмный фон и бирюза, что у оболочки.
set -e
apt-get install -y xterm fonts-dejavu fonts-firacode || true

install -d -o debtv -g debtv /home/debtv
cp /opt/DebTv/configs/Xresources /home/debtv/.Xresources
chown debtv:debtv /home/debtv/.Xresources
xrdb -merge /home/debtv/.Xresources || true

marker="DebTv prompt"
if [[ -f /home/debtv/.bashrc ]] && grep -q "$marker" /home/debtv/.bashrc; then
  exit 0
fi
cat >> /home/debtv/.bashrc << 'EOF'

# DebTv prompt
PS1='\[\e[36m\]debtv\[\e[90m\] \[\e[37m\]\w\[\e[36m\] \$ \[\e[0m\]'
EOF
chown debtv:debtv /home/debtv/.bashrc
echo "Терминал в стиле DebTv"
