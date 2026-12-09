#!/usr/bin/env python3
"""DebTv Онлайн ТВ. Читает M3U пользователя и играет канал в mpv."""

import os
import subprocess
import sys
from pathlib import Path

from PyQt6.QtCore import Qt
from PyQt6.QtGui import QFont
from PyQt6.QtWidgets import (
    QApplication, QHBoxLayout, QLabel, QLineEdit, QListWidget,
    QMainWindow, QPushButton, QVBoxLayout, QWidget,
)

PLAYLISTS = [
    Path.home() / ".config" / "debtv" / "iptv.m3u",
    Path("/opt/DebTv/configs/iptv.m3u"),
]


def load_channels():
    channels = []
    seen = set()
    for path in PLAYLISTS:
        if not path.exists():
            continue
        name = None
        for raw in path.read_text(encoding="utf-8", errors="replace").splitlines():
            line = raw.strip()
            if not line or line.startswith("#EXTM3U"):
                continue
            if line.startswith("#EXTINF"):
                name = line.split(",", 1)[-1].strip() or "Канал"
                continue
            if line.startswith("#"):
                continue
            title = name or line
            name = None
            if line in seen:
                continue
            seen.add(line)
            channels.append((title, line))
    return channels


class IptvClient(QMainWindow):
    def __init__(self):
        super().__init__()
        self.setWindowTitle("Онлайн ТВ")
        self.setWindowFlags(Qt.WindowType.FramelessWindowHint)
        self.showFullScreen()
        self.setStyleSheet("background:#061018; color:white;")
        self.channels = load_channels()

        root = QWidget()
        self.setCentralWidget(root)
        lay = QVBoxLayout(root)

        title = QLabel("Онлайн ТВ")
        title.setFont(QFont("Arial", 32, QFont.Weight.Bold))
        title.setStyleSheet("color:#33ccff;")
        lay.addWidget(title)

        hint = QLabel("Свой плейлист: ~/.config/debtv/iptv.m3u  |  Enter — смотреть")
        hint.setStyleSheet("color:#99aabb;")
        lay.addWidget(hint)

        self.list = QListWidget()
        self.list.setFont(QFont("Arial", 20))
        for name, _url in self.channels:
            self.list.addItem(name)
        if not self.channels:
            self.list.addItem("Плейлист пуст — вставь ссылку ниже или допиши iptv.m3u")
        self.list.itemDoubleClicked.connect(self.play_selected)
        lay.addWidget(self.list)

        row = QHBoxLayout()
        self.url = QLineEdit()
        self.url.setPlaceholderText("https://...m3u8")
        self.url.setFont(QFont("Arial", 16))
        row.addWidget(self.url)
        add = QPushButton("Смотреть ссылку")
        add.clicked.connect(self.play_url)
        row.addWidget(add)
        play = QPushButton("Смотреть канал")
        play.clicked.connect(self.play_selected)
        row.addWidget(play)
        lay.addLayout(row)

    def play_selected(self):
        idx = self.list.currentRow()
        if not (0 <= idx < len(self.channels)):
            return
        _name, url = self.channels[idx]
        subprocess.Popen(["mpv", "--fullscreen", "--force-window=yes", url])

    def play_url(self):
        url = self.url.text().strip()
        if url:
            subprocess.Popen(["mpv", "--fullscreen", "--force-window=yes", url])

    def keyPressEvent(self, event):
        if event.key() == Qt.Key.Key_Escape:
            self.close()
            return
        if event.key() in (Qt.Key.Key_Return, Qt.Key.Key_Enter) and not self.url.hasFocus():
            self.play_selected()
            return
        super().keyPressEvent(event)


if __name__ == "__main__":
    os.environ.setdefault("QT_QPA_PLATFORM", os.environ.get("QT_QPA_PLATFORM", "xcb"))
    app = QApplication(sys.argv)
    win = IptvClient()
    sys.exit(app.exec())
