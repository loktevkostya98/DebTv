#!/bin/bash
# Качественный терминал для DebTv

set -e

echo "💻 Настраиваем терминал..."

apt install -y xterm fonts-dejavu fonts-firacode || true

# Конфиг xterm для TV
mkdir -p /home/debtv
cat > /home/debtv/.Xresources << 'EOF'
XTerm*faceName: DejaVu Sans Mono
XTerm*faceSize: 16
XTerm*background: black
XTerm*foreground: #00ff00
XTerm*cursorColor: #00ffff
XTerm*scrollBar: false
EOF

chown debtv:debtv /home/debtv/.Xresources || true
xrdb -merge /home/debtv/.Xresources || true

echo "✅ Терминал готов (чёрный с зелёным, под ТВ)"
