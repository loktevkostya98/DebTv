#!/usr/bin/env python3
"""DebTv Радио. Свой файл ~/.config/debtv/radio.m3u или встроенный SomaFM."""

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
    Path.home() / ".config" / "debtv" / "radio.m3u",
    Path("/opt/DebTv/configs/radio.m3u"),
]


def load_stations():
    stations = []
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
                name = line.split(",", 1)[-1].strip() or "Станция"
                continue
            if line.startswith("#"):
                continue
            if line in seen:
                name = None
                continue
            seen.add(line)
            stations.append((name or line, line))
            name = None
    return stations


class RadioClient(QMainWindow):
    def __init__(self):
        super().__init__()
        self.setWindowTitle("Радио")
        self.setWindowFlags(Qt.WindowType.FramelessWindowHint)
        self.showFullScreen()
        self.setStyleSheet("background:#10140f; color:white;")
        self.stations = load_stations()

        root = QWidget()
        self.setCentralWidget(root)
        lay = QVBoxLayout(root)
        title = QLabel("Радио")
        title.setFont(QFont("Arial", 32, QFont.Weight.Bold))
        title.setStyleSheet("color:#88ff66;")
        lay.addWidget(title)
        lay.addWidget(QLabel("Свои станции: ~/.config/debtv/radio.m3u"))

        self.list = QListWidget()
        self.list.setFont(QFont("Arial", 20))
        for name, _url in self.stations:
            self.list.addItem(name)
        if not self.stations:
            self.list.addItem("Добавь станции в radio.m3u или вставь URL потока")
        self.list.itemDoubleClicked.connect(self.play)
        lay.addWidget(self.list)

        row = QHBoxLayout()
        self.url = QLineEdit()
        self.url.setPlaceholderText("http://stream...")
        self.url.setFont(QFont("Arial", 16))
        row.addWidget(self.url)
        btn = QPushButton("Слушать")
        btn.clicked.connect(self.play)
        row.addWidget(btn)
        lay.addLayout(row)

    def play(self):
        typed = self.url.text().strip()
        if typed:
            subprocess.Popen(["mpv", "--no-video", "--force-window=yes", typed])
            return
        idx = self.list.currentRow()
        if 0 <= idx < len(self.stations):
            subprocess.Popen(["mpv", "--no-video", "--force-window=yes", self.stations[idx][1]])

    def keyPressEvent(self, event):
        if event.key() == Qt.Key.Key_Escape:
            self.close()
            return
        if event.key() in (Qt.Key.Key_Return, Qt.Key.Key_Enter) and not self.url.hasFocus():
            self.play()
            return
        super().keyPressEvent(event)


if __name__ == "__main__":
    app = QApplication(sys.argv)
    win = RadioClient()
    sys.exit(app.exec())
