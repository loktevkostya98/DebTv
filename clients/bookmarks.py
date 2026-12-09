"""Закладки браузера DebTv."""

import json
from pathlib import Path

DEFAULTS = [
    {"name": "Кинопоиск", "url": "https://www.kinopoisk.ru"},
    {"name": "Иви", "url": "https://www.ivi.ru"},
    {"name": "YouTube", "url": "https://www.youtube.com"},
    {"name": "Яндекс Музыка", "url": "https://music.yandex.ru"},
    {"name": "Mover.uz", "url": "https://mover.uz"},
    {"name": "Википедия", "url": "https://ru.wikipedia.org"},
]


def _file():
    folder = Path.home() / ".config" / "debtv"
    folder.mkdir(parents=True, exist_ok=True)
    return folder / "bookmarks.json"


def load():
    path = _file()
    if not path.exists():
        save(DEFAULTS)
        return list(DEFAULTS)
    try:
        raw = json.loads(path.read_text(encoding="utf-8"))
    except Exception:
        return list(DEFAULTS)
    items = []
    for entry in raw if isinstance(raw, list) else []:
        if not isinstance(entry, dict):
            continue
        name = str(entry.get("name", "")).strip()
        url = str(entry.get("url", "")).strip()
        if name and url.startswith(("http://", "https://")):
            items.append({"name": name, "url": url})
    return items or list(DEFAULTS)


def save(items):
    _file().write_text(json.dumps(items, ensure_ascii=False, indent=2), encoding="utf-8")
