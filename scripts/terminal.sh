#!/bin/bash
# Терминал в цветах оболочки DebTv.
xrdb -merge /opt/DebTv/configs/Xresources 2>/dev/null || true
font="DejaVu Sans Mono"
if fc-list | grep -qi "Fira Code"; then
  font="Fira Code"
fi
exec xterm \
  -fa "$font" -fs 18 \
  -bg "#05060f" -fg "#e7fbff" -cr "#00ffff" \
  -bc \
  "$@"
