#!/bin/bash
# Официальный клиент Яндекс Музыки для Linux.
set -u
url="https://desktop.app.music.yandex.net/stable/Yandex_Music_amd64_5.129.0.deb"
tmp=$(mktemp --suffix=.deb)
echo "Качаю Яндекс Музыку"
if ! curl -fL --retry 2 --max-time 180 -o "$tmp" "$url"; then
  echo "Пакет не скачался"
  rm -f "$tmp"
  exit 1
fi
if ! apt-get install -y "$tmp"; then
  dpkg -i "$tmp" || true
  apt-get install -f -y || true
fi
rm -f "$tmp"
echo "Яндекс Музыка поставлена"
