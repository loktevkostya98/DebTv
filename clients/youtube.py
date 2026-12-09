#!/usr/bin/env python3
"""
DebTv YouTube Client - свой клиент.
Поиск и воспроизведение через yt-dlp + mpv.
"""

import sys
import subprocess
from PyQt6.QtWidgets import (
    QApplication, QMainWindow, QWidget, QVBoxLayout, QLineEdit,
    QListWidget, QPushButton, QLabel, QHBoxLayout
)
from PyQt6.QtCore import Qt
from PyQt6.QtGui import QFont

class YouTubeClient(QMainWindow):
    def __init__(self):
        super().__init__()
        self.setWindowTitle("DebTv YouTube")
        self.setWindowFlags(Qt.WindowType.FramelessWindowHint)
        self.showFullScreen()
        self.setStyleSheet("background: #0a0a1a; color: white;")

        central = QWidget()
        self.setCentralWidget(central)
        layout = QVBoxLayout(central)

        title = QLabel("DebTv YouTube")
        title.setFont(QFont("Arial", 32, QFont.Weight.Bold))
        title.setStyleSheet("color: #ff0000;")
        title.setAlignment(Qt.AlignmentFlag.AlignCenter)
        layout.addWidget(title)

        self.search = QLineEdit()
        self.search.setPlaceholderText("Поиск видео...")
        self.search.setFont(QFont("Arial", 20))
        self.search.returnPressed.connect(self.do_search)
        layout.addWidget(self.search)

        self.results = QListWidget()
        self.results.setFont(QFont("Arial", 16))
        self.results.itemDoubleClicked.connect(self.play_selected)
        layout.addWidget(self.results)

        btn_layout = QHBoxLayout()
        play_btn = QPushButton("Воспроизвести")
        play_btn.clicked.connect(self.play_selected)
        btn_layout.addWidget(play_btn)
        layout.addLayout(btn_layout)

        self.videos = []

    def do_search(self):
        query = self.search.text().strip()
        if not query:
            return
        self.results.clear()
        self.videos = []
        try:
            cmd = ["yt-dlp", "--flat-playlist", "--print", "%(id)s|%(title)s", f"ytsearch10:{query}"]
            out = subprocess.check_output(cmd, text=True, timeout=30)
            for line in out.strip().splitlines():
                if "|" in line:
                    vid, title = line.split("|", 1)
                    self.videos.append((vid, title))
                    self.results.addItem(title)
        except Exception as e:
            self.results.addItem(f"Ошибка поиска: {e}")

    def play_selected(self):
        idx = self.results.currentRow()
        if 0 <= idx < len(self.videos):
            vid, title = self.videos[idx]
            url = f"https://www.youtube.com/watch?v={vid}"
            subprocess.Popen(["mpv", "--fullscreen", "--ytdl-format=best", url])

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
    win = YouTubeClient()
    sys.exit(app.exec())
