"""Общие приставки DebTv: куда класть образ и по какому расширению его узнать."""

import os
from pathlib import Path

SYSTEMS = [
    {"id": "nes", "title": "Dendy / NES", "folder": "nes",
     "ext": {".nes", ".unf", ".unif"}, "cores": ["nestopia_libretro.so"]},
    {"id": "snes", "title": "Super Nintendo", "folder": "snes",
     "ext": {".sfc", ".smc"}, "cores": ["snes9x_libretro.so"]},
    {"id": "md", "title": "Sega Mega Drive", "folder": "megadrive",
     "ext": {".md", ".gen", ".smd"}, "cores": ["genesis_plus_gx_libretro.so"]},
    {"id": "gb", "title": "Game Boy", "folder": "gb",
     "ext": {".gb", ".gbc"}, "cores": ["gambatte_libretro.so"]},
    {"id": "gba", "title": "Game Boy Advance", "folder": "gba",
     "ext": {".gba"}, "cores": ["mgba_libretro.so"]},
    {"id": "psx", "title": "PlayStation", "folder": "psx",
     "ext": {".cue", ".chd", ".pbp", ".iso"}, "cores": ["pcsx_rearmed_libretro.so", "mednafen_psx_libretro.so"]},
]

BY_ID = {system["id"]: system for system in SYSTEMS}
EXT_TO_ID = {ext: system["id"] for system in SYSTEMS for ext in system["ext"]}
# Архив кладётся в папку приставки и виден в коллекции.
for system in SYSTEMS:
    system["ext"].update({".zip", ".7z"})
BY_ID["md"]["ext"].add(".bin")
BY_ID["psx"]["ext"].add(".bin")


def roms_root():
    env = os.environ.get("DEBTV_ROMS")
    if env:
        return Path(env)
    home = Path.home() / "ROMs"
    if home.exists() or not Path("/home/debtv/ROMs").exists():
        return home
    return Path("/home/debtv/ROMs")


def system_for_ext(ext):
    return EXT_TO_ID.get(ext.lower())
