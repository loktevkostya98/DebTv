"""Ярлыки XMB: свои ссылки, которые пользователь добавляет сам."""

import copy
import json
import time
from pathlib import Path

from catalog import CATEGORIES

CAT_IDS = [cat["id"] for cat in CATEGORIES]


def _file():
    folder = Path.home() / ".config" / "debtv"
    folder.mkdir(parents=True, exist_ok=True)
    return folder / "shortcuts.json"


def load():
    try:
        raw = json.loads(_file().read_text(encoding="utf-8"))
    except Exception:
        return []
    items = []
    for entry in raw if isinstance(raw, list) else []:
        if not isinstance(entry, dict):
            continue
        name = str(entry.get("name", "")).strip()
        url = str(entry.get("url", "")).strip()
        category = str(entry.get("category", "tv"))
        sid = str(entry.get("id", "")).strip()
        if category not in CAT_IDS:
            category = "tv"
        if name and sid and url.startswith(("http://", "https://")):
            items.append({"id": sid, "name": name, "url": url, "category": category})
    return items


def save(items):
    _file().write_text(json.dumps(items, ensure_ascii=False, indent=2), encoding="utf-8")


def add(name, url, category):
    items = load()
    items.append({
        "id": str(int(time.time() * 1000)),
        "name": name.strip(),
        "url": url.strip(),
        "category": category if category in CAT_IDS else "tv",
    })
    save(items)
    return items[-1]


def delete(sid):
    save([item for item in load() if item["id"] != sid])


def build_categories():
    cats = copy.deepcopy(CATEGORIES)
    by_id = {cat["id"]: cat for cat in cats}
    for shortcut in load():
        cat = by_id.get(shortcut["category"], by_id["tv"])
        cat["items"].append({
            "name": shortcut["name"],
            "icon": "URL",
            "kind": "web",
            "url": shortcut["url"],
            "shortcut_id": shortcut["id"],
        })
    return cats
