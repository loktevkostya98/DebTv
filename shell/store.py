#!/usr/bin/env python3
"""Магазин DebTv: Debian, Spotify, Chrome, Flathub. По категориям."""

import shlex
import subprocess

from PyQt6.QtCore import Qt
from PyQt6.QtGui import QFont
from PyQt6.QtWidgets import (
    QDialog, QHBoxLayout, QLabel, QListWidget, QPushButton, QVBoxLayout,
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
        self.setStyleSheet("background:#070712; color:white;")
        self.cat = CATS[0]
        self.visible = []

        root = QVBoxLayout(self)
        title = QLabel("Магазин  ·  Debian, Spotify, Chrome, Flathub")
        title.setFont(QFont("Arial", 28, QFont.Weight.Bold))
        title.setStyleSheet("color:#cc88ff;")
        root.addWidget(title)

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
        self.set_cat(self.cat)

    def set_cat(self, cat):
        self.cat = cat
        self.list.clear()
        self.visible = [app for app in APPS if app["cat"] == cat]
        for app in self.visible:
            self.list.addItem(f"{app['name']}   —   {app['source']}")
        for btn in self.cat_buttons:
            active = btn.text() == cat
            btn.setStyleSheet(
                "background:#cc88ff; color:black;" if active else "background:#1a1a2e; color:white;"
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
            "xterm", "-fa", "DejaVu Sans Mono", "-fs", "16", "-bg", "black", "-fg", "white",
            "-e", "bash", "-lc", cmd + "; echo; read -p 'Enter — закрыть' x",
        ])

    def keyPressEvent(self, event):
        if event.key() == Qt.Key.Key_Escape:
            self.close()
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
