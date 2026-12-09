"""Каталог DebTv. Фильмы к фильмам, музыка к музыке. Киного нет."""

CATEGORIES = [
    {
        "id": "films",
        "title": "Фильмы",
        "items": [
            {"name": "Кинопоиск", "icon": "КП", "kind": "web", "tablet": True, "url": "https://hd.kinopoisk.ru"},
            {"name": "Netflix", "icon": "N", "kind": "py", "path": "/opt/DebTv/clients/netflix.py"},
            {"name": "Иви", "icon": "ИВ", "kind": "web", "url": "https://www.ivi.ru"},
            {"name": "Okko", "icon": "OK", "kind": "web", "url": "https://okko.tv"},
            {"name": "YouTube", "icon": "YT", "kind": "web", "tablet": True, "url": "https://www.youtube.com"},
            {"name": "Kodi", "icon": "KD", "kind": "bin", "cmd": ["kodi"], "apt": "kodi"},
            {"name": "VLC", "icon": "VLC", "kind": "bin", "cmd": ["vlc", "--fullscreen"], "apt": "vlc"},
        ],
    },
    {
        "id": "music",
        "title": "Музыка",
        "items": [
            {"name": "Яндекс Музыка", "icon": "ЯМ", "kind": "bin",
             "cmd": ["bash", "/opt/DebTv/scripts/yandex_music.sh"],
             "fallback": {"kind": "web", "tablet": True, "url": "https://music.yandex.ru"}},
            {"name": "YouTube Music", "icon": "YM", "kind": "py", "path": "/opt/DebTv/clients/youtube_music.py"},
            {"name": "Spotify", "icon": "SP", "kind": "bin", "cmd": ["spotify"], "apt": "spotify-client",
             "fallback": {"kind": "web", "url": "https://open.spotify.com", "drm": True}},
            {"name": "VK Музыка", "icon": "VK", "kind": "web", "url": "https://music.vk.com"},
            {"name": "Радио", "icon": "FM", "kind": "py", "path": "/opt/DebTv/clients/radio.py"},
        ],
    },
    {
        "id": "tv",
        "title": "ТВ",
        "items": [
            {"name": "Онлайн ТВ", "icon": "ТВ", "kind": "py", "path": "/opt/DebTv/clients/iptv.py"},
            {"name": "IPTVnator", "icon": "IP", "kind": "bin", "cmd": ["iptvnator"],
             "fallback": {"kind": "py", "path": "/opt/DebTv/clients/iptv.py"}},
            {"name": "MPV", "icon": "MPV", "kind": "bin", "cmd": ["mpv"], "apt": "mpv"},
            {"name": "Celluloid", "icon": "CL", "kind": "bin", "cmd": ["celluloid"], "apt": "celluloid"},
            {"name": "Mover.uz", "icon": "MV", "kind": "py", "path": "/opt/DebTv/clients/mover.py"},
        ],
    },
    {
        "id": "games",
        "title": "Игры",
        "items": [
            {"name": "Коллекция", "icon": "XMB", "kind": "py", "path": "/opt/DebTv/shell/games.py"},
            {"name": "RetroArch", "icon": "RA", "kind": "bin", "cmd": ["retroarch"], "apt": "retroarch"},
        ],
    },
    {
        "id": "system",
        "title": "Система",
        "items": [
            {"name": "Браузер", "icon": "WEB", "kind": "py", "path": "/opt/DebTv/clients/browser.py"},
            {"name": "Ярлык", "icon": "URL", "kind": "dialog", "dialog": "shortcut"},
            {"name": "Настройки", "icon": "SET", "kind": "dialog", "dialog": "settings"},
            {"name": "Магазин", "icon": "STR", "kind": "dialog", "dialog": "store"},
            {"name": "Файлы", "icon": "FS", "kind": "bin", "cmd": ["pcmanfm"], "apt": "pcmanfm"},
            {"name": "Терминал", "icon": "SH", "kind": "bin", "cmd": ["bash", "/opt/DebTv/scripts/terminal.sh"]},
            {"name": "Аккаунт", "icon": "ID", "kind": "dialog", "dialog": "account"},
            {"name": "Питание", "icon": "PWR", "kind": "dialog", "dialog": "power"},
        ],
    },
]
