# DebTv

ТВ-приставка из старого ноутбука. Debian 13, оболочка в духе XMB, сервисы по категориям.

## Установка

На голом Debian 13:

```bash
curl -sSL https://raw.githubusercontent.com/loktevkostya98/DebTv/main/install.sh | sudo bash
```

Логин: `debtv` / `debtv`

Ставится само: Xorg, Openbox, LightDM с автовходом, PipeWire, Chromium, Chrome (DRM), Kodi, VLC, mpv, RetroArch, Flathub (FreeTube и YTMDesktop), репозиторий Spotify.

## Категории

- Фильмы: Кинопоиск, Netflix, Иви, Okko, свой YouTube (yt-dlp + mpv), Kodi, VLC
- Музыка: Яндекс Музыка, свой YouTube Music, Spotify, VK Музыка, радио
- ТВ: онлайн-ТВ из своего M3U, IPTVnator, mpv, Celluloid, Mover.uz
- Игры: RetroArch и папка `~/ROMs`
- Система: настройки, магазин, файлы, терминал, смена аккаунта, питание

Kinogo, YummyAnime и Animevost нет. Это пиратские каталоги, клиенты под них не ставятся.

Терминал в тех же цветах, что оболочка: тёмный фон, бирюзовый курсор и приглашение `debtv`.

## Аккаунты

После заставки экран «Кто смотрит?». У каждого профиля свой каталог браузера, логины Кинопоиска, Netflix, Яндекса и остальных не смешиваются. PIN по желанию. Смена — пункт «Аккаунт».

## Магазин

Debian (main, contrib, non-free, non-free-firmware), официальный Spotify, Google Chrome и Flathub. Установка идёт в терминале, оболочка не зависает. Геймпад читается как `/dev/input/js*`: крестовина двигает фокус, A запускает, Start открывает питание.

Свой плейлист телека: `~/.config/debtv/iptv.m3u`  
Свои радиостанции: `~/.config/debtv/radio.m3u` (если файла нет, берётся SomaFM из репозитория)

## Управление

Влево и вправо — категория. Вверх и вниз — пункт. Enter — запуск. Esc оболочку не закрывает. F12 — питание.
