#!/bin/bash
# Запуск официального клиента. Если его нет — планшетный сайт.
shopt -s nullglob
for bin in /usr/bin/yandex-music /usr/bin/yandexmusic /opt/yandex-music/yandex-music /opt/Yandex\ Music/yandex-music; do
  if [[ -x "$bin" ]]; then
    exec "$bin"
  fi
done
for desk in /usr/share/applications/*[Yy]andex*[Mm]usic*.desktop /usr/share/applications/*music*yandex*.desktop; do
  exec_line=$(grep -m1 '^Exec=' "$desk" | cut -d= -f2- | awk '{print $1}')
  if [[ -n "$exec_line" && -x "$exec_line" ]]; then
    exec "$exec_line"
  fi
done
python3 - << 'PY'
import os
import sys
sys.path.insert(0, "/opt/DebTv/clients")
from web import browser_command
cmd = browser_command("https://music.yandex.ru", tablet=True)
os.execvp(cmd[0], cmd)
PY
exit 1

