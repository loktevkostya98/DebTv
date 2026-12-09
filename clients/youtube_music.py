#!/usr/bin/env python3
"""DebTv YouTube Music — поиск и воспроизведение звука через yt-dlp + mpv."""

import subprocess
import sys

from PyQt6.QtCore import Qt
from PyQt6.QtGui import QFont
from PyQt6.QtWidgets import (
    QApplication, QHBoxLayout, QLabel, QLineEdit, QListWidget,
    QMainWindow, QPushButton, QVBoxLayout, QWidget,
)


class YouTubeMusic(QMainWindow):
    def __init__(self):
        super().__init__()
        self.setWindowTitle("DebTv YouTube Music")
        self.setWindowFlags(Qt.WindowType.FramelessWindowHint)
        self.showFullScreen()
        self.setStyleSheet("background:#070711; color:white;")
        self.tracks = []

        root = QWidget()
        self.setCentralWidget(root)
        lay = QVBoxLayout(root)

        title = QLabel("YouTube Music")
        title.setFont(QFont("Arial", 32, QFont.Weight.Bold))
        title.setStyleSheet("color:#ff3355;")
        title.setAlignment(Qt.AlignmentFlag.AlignCenter)
        lay.addWidget(title)

        self.search = QLineEdit()
        self.search.setPlaceholderText("Трек, альбом, исполнитель")
        self.search.setFont(QFont("Arial", 20))
        self.search.returnPressed.connect(self.do_search)
        lay.addWidget(self.search)

        self.results = QListWidget()
        self.results.setFont(QFont("Arial", 18))
        self.results.itemDoubleClicked.connect(self.play_selected)
        lay.addWidget(self.results)

        row = QHBoxLayout()
        play = QPushButton("Слушать")
        play.clicked.connect(self.play_selected)
        row.addWidget(play)
        lay.addLayout(row)

    def do_search(self):
        query = self.search.text().strip()
        if not query:
            return
        self.results.clear()
        self.tracks = []
        try:
            out = subprocess.check_output(
                ["yt-dlp", "--flat-playlist", "--print", "%(id)s|%(title)s", f"ytsearch15:{query} audio"],
                text=True, timeout=40,
            )
            for line in out.splitlines():
                if "|" not in line:
                    continue
                vid, name = line.split("|", 1)
                self.tracks.append(vid)
                self.results.addItem(name)
        except Exception as exc:
            self.results.addItem(f"Ошибка поиска: {exc}")

    def play_selected(self):
        idx = self.results.currentRow()
        if not (0 <= idx < len(self.tracks)):
            return
        url = f"https://www.youtube.com/watch?v={self.tracks[idx]}"
        subprocess.Popen(["mpv", "--no-video", "--force-window=yes", "--ytdl-format=ba/b", url])

    def keyPressEvent(self, event):
        if event.key() == Qt.Key.Key_Escape:
            self.close()
            return
        if event.key() in (Qt.Key.Key_Return, Qt.Key.Key_Enter) and not self.search.hasFocus():
            self.play_selected()
            return
        super().keyPressEvent(event)


if __name__ == "__main__":
    app = QApplication(sys.argv)
    win = YouTubeMusic()
    sys.exit(app.exec())
