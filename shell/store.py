#!/usr/bin/env python3
"""Магазин DebTv: Debian, Spotify, Chrome, Flathub. По категориям."""

import shlex
import subprocess

from PyQt6.QtCore import Qt
from PyQt6.QtGui import QFont
from PyQt6.QtWidgets import (
    QDialog, QHBoxLayout, QLabel, QLineEdit, QListWidget, QPushButton, QVBoxLayout,
)

CATS = ["Фильмы", "Музыка", "ТВ", "Игры", "Система"]

APPS = [
    {"cat": "Фильмы", "name": "Kodi", "source": "Debian", "kind": "apt", "pkg": "kodi"},
    {"cat": "Фильмы", "name": "VLC", "source": "Debian", "kind": "apt", "pkg": "vlc"},
    {"cat": "Фильмы", "name": "SMPlayer", "source": "Debian", "kind": "apt", "pkg": "smplayer"},
    {"cat": "Фильмы", "name": "FreeTube", "source": "Flathub", "kind": "flatpak", "pkg": "io.freetubeapp.FreeTube"},
    {"cat": "Фильмы", "name": "Google Chrome (DRM)", "source": "Google", "kind": "apt", "pkg": "google-chrome-stable"},
    {"cat": "Музыка", "name": "Spotify", "source": "Spotify repo", "kind": "apt", "pkg": "spotify-client"},
    {"cat": "Музыка", "name": "YouTube Music Desktop", "source": "Flathub", "kind": "flatpak", "pkg": "app.ytmdesktop.ytmdesktop"},
    {"cat": "Музыка", "name": "Strawberry", "source": "Debian", "kind": "apt", "pkg": "strawberry"},
    {"cat": "Музыка", "name": "Audacious", "source": "Debian", "kind": "apt", "pkg": "audacious"},
    {"cat": "ТВ", "name": "MPV", "source": "Debian", "kind": "apt", "pkg": "mpv"},
    {"cat": "ТВ", "name": "Celluloid", "source": "Debian", "kind": "apt", "pkg": "celluloid"},
    {"cat": "ТВ", "name": "IPTVnator", "source": "GitHub deb", "kind": "script", "pkg": "/opt/DebTv/scripts/install_iptvnator.sh"},
    {"cat": "Игры", "name": "RetroArch", "source": "Debian", "kind": "apt", "pkg": "retroarch"},
    {"cat": "Игры", "name": "Ядро SNES", "source": "Debian", "kind": "apt", "pkg": "libretro-snes9x"},
    {"cat": "Игры", "name": "Ядро NES", "source": "Debian", "kind": "apt", "pkg": "libretro-nestopia"},
    {"cat": "Игры", "name": "Ядро GBA", "source": "Debian", "kind": "apt", "pkg": "libretro-mgba"},
    {"cat": "Игры", "name": "Ядро Sega", "source": "Debian", "kind": "apt", "pkg": "libretro-genesisplusgx"},
    {"cat": "Игры", "name": "Ядро PlayStation", "source": "Debian", "kind": "apt", "pkg": "libretro-pcsx-rearmed"},
    {"cat": "Игры", "name": "SuperTux", "source": "Debian", "kind": "apt", "pkg": "supertux"},
    {"cat": "Игры", "name": "Neverball", "source": "Debian", "kind": "apt", "pkg": "neverball"},
    {"cat": "Игры", "name": "Pingus", "source": "Debian", "kind": "apt", "pkg": "pingus"},
    {"cat": "Игры", "name": "Frozen Bubble", "source": "Debian", "kind": "apt", "pkg": "frozen-bubble"},
    {"cat": "Игры", "name": "Wesnoth", "source": "Debian", "kind": "apt", "pkg": "wesnoth"},
    {"cat": "Игры", "name": "ScummVM", "source": "Debian", "kind": "apt", "pkg": "scummvm"},
    {"cat": "Игры", "name": "DOSBox", "source": "Debian", "kind": "apt", "pkg": "dosbox"},
    {"cat": "Игры", "name": "Flare", "source": "Debian", "kind": "apt", "pkg": "flare-game"},
    {"cat": "Система", "name": "Flathub (подключить)", "source": "Flatpak", "kind": "flathub", "pkg": "flathub"},
    {"cat": "Система", "name": "Firefox ESR", "source": "Debian", "kind": "apt", "pkg": "firefox-esr"},
    {"cat": "Система", "name": "Chromium", "source": "Debian", "kind": "apt", "pkg": "chromium"},
]


class StoreDialog(QDialog):
    def __init__(self, parent=None):
        super().__init__(parent)
        self.setWindowTitle("Магазин DebTv")
        self.setWindowFlags(Qt.WindowType.FramelessWindowHint | Qt.WindowType.WindowStaysOnTopHint)
        self.showFullScreen()
        self.cat = CATS[0]
        self.visible = []

        root = QVBoxLayout(self)
        title = QLabel("Магазин  ·  Debian, Spotify, Chrome, Flathub")
        title.setObjectName("accent")
        root.addWidget(title)

        self.search = QLineEdit()
        self.search.setPlaceholderText("Поиск игр в Debian и Flathub")
        self.search.returnPressed.connect(self.run_search)
        root.addWidget(self.search)

        switch = QHBoxLayout()
        self.cat_buttons = []
        for cat in CATS:
            btn = QPushButton(cat)
            btn.setFont(QFont("Arial", 16, QFont.Weight.Bold))
            btn.clicked.connect(lambda _=False, c=cat: self.set_cat(c))
            switch.addWidget(btn)
            self.cat_buttons.append(btn)
        root.addLayout(switch)

        self.list = QListWidget()
        self.list.setFont(QFont("Arial", 18))
        root.addWidget(self.list)

        install = QPushButton("Установить выбранное")
        install.setFixedHeight(64)
        install.setFont(QFont("Arial", 18, QFont.Weight.Bold))
        install.clicked.connect(self.install_selected)
        root.addWidget(install)
        self.search_hits = []
        self.set_cat(self.cat)

    def run_search(self):
        query = self.search.text().strip()
        if len(query) < 2:
            self.set_cat(self.cat)
            return
        self.search_hits = repo_search(query)
        self.list.clear()
        self.visible = self.search_hits
        if not self.visible:
            self.list.addItem("В репозиториях ничего не нашлось")
            return
        for app in self.visible:
            self.list.addItem(f"{app['name']}   —   {app['source']}")
        self.list.setCurrentRow(0)

    def set_cat(self, cat):
        self.cat = cat
        self.list.clear()
        self.visible = [app for app in APPS if app["cat"] == cat]
        for app in self.visible:
            self.list.addItem(f"{app['name']}   —   {app['source']}")
        for btn in self.cat_buttons:
            active = btn.text() == cat
            btn.setStyleSheet(
                "background:#00ffff; color:#05060f; border:none; border-radius:12px; font-weight:700;"
                if active else
                "background:#10182a; color:#ffffff; border:2px solid #1d4e89; border-radius:12px;"
            )

    def install_selected(self):
        idx = self.list.currentRow()
        if not (0 <= idx < len(self.visible)):
            return
        app = self.visible[idx]
        if app["kind"] == "apt":
            cmd = f"sudo -n apt-get install -y {shlex.quote(app['pkg'])}"
        elif app["kind"] == "flatpak":
            cmd = "sudo -n flatpak install -y --noninteractive flathub " + shlex.quote(app["pkg"])
        elif app["kind"] == "flathub":
            cmd = (
                "sudo -n flatpak remote-add --if-not-exists flathub "
                "https://dl.flathub.org/repo/flathub.flatpakrepo"
            )
        else:
            cmd = "bash " + shlex.quote(app["pkg"])
        subprocess.Popen([
            "bash", "/opt/DebTv/scripts/terminal.sh",
            "-e", "bash", "-lc", cmd + "; echo; read -p 'Enter — закрыть' x",
        ])

    def keyPressEvent(self, event):
        if event.key() == Qt.Key.Key_Escape:
            self.close()
            return
        if self.search.hasFocus():
            super().keyPressEvent(event)
            return
        if event.key() == Qt.Key.Key_Left:
            i = CATS.index(self.cat)
            self.set_cat(CATS[(i - 1) % len(CATS)])
            return
        if event.key() == Qt.Key.Key_Right:
            i = CATS.index(self.cat)
            self.set_cat(CATS[(i + 1) % len(CATS)])
            return
        super().keyPressEvent(event)


def repo_search(query):
    found = []
    seen = set()
    folded = query.lower()
    for app in APPS:
        if folded in app["name"].lower() or folded in app["pkg"].lower():
            found.append(app)
            seen.add((app["kind"], app["pkg"]))
    try:
        out = subprocess.check_output(["apt-cache", "search", "--names-only", query], text=True, timeout=25)
    except Exception:
        try:
            out = subprocess.check_output(["apt-cache", "search", query], text=True, timeout=25)
        except Exception:
            out = ""
    for line in out.splitlines():
        if " - " not in line:
            continue
        pkg, desc = line.split(" - ", 1)
        pkg = pkg.strip()
        if not pkg or folded not in (pkg + " " + desc).lower():
            continue
        if ("apt", pkg) in seen:
            continue
        seen.add(("apt", pkg))
        found.append({
            "name": f"{pkg} — {desc.strip()[:70]}",
            "source": "Debian",
            "kind": "apt",
            "pkg": pkg,
        })
        if len(found) >= 40:
            return found
    try:
        flat = subprocess.check_output(
            ["flatpak", "search", "--columns=application,name", query],
            text=True, timeout=30,
        )
    except Exception:
        flat = ""
    for line in flat.splitlines():
        parts = line.split("\t")
        if len(parts) < 2 or parts[0] in {"", "Application"}:
            continue
        if ("flatpak", parts[0]) in seen:
            continue
        seen.add(("flatpak", parts[0]))
        found.append({"name": parts[1], "source": "Flathub", "kind": "flatpak", "pkg": parts[0]})
        if len(found) >= 40:
            break
    return found

