#!/usr/bin/env python3
"""Netflix. Открывается в Google Chrome профиля, если он стоит: там Widevine."""

import sys
from urllib.parse import quote

from PyQt6.QtCore import Qt
from PyQt6.QtGui import QFont
from PyQt6.QtWidgets import (
    QApplication, QLabel, QLineEdit, QMainWindow, QPushButton, QVBoxLayout, QWidget,
)

from web import open_web


class Netflix(QMainWindow):
    def __init__(self):
        super().__init__()
        self.setWindowTitle("Netflix")
        self.setWindowFlags(Qt.WindowType.FramelessWindowHint)
        self.showFullScreen()
        self.setStyleSheet("background:#140306; color:white;")

        root = QWidget()
        self.setCentralWidget(root)
        lay = QVBoxLayout(root)
        lay.setAlignment(Qt.AlignmentFlag.AlignCenter)
        lay.setSpacing(18)

        title = QLabel("Netflix")
        title.setFont(QFont("Arial", 40, QFont.Weight.Bold))
        title.setStyleSheet("color:#e50914;")
        title.setAlignment(Qt.AlignmentFlag.AlignCenter)
        lay.addWidget(title)

        hint = QLabel("Chrome с DRM, если он установлен. Иначе Chromium.")
        hint.setAlignment(Qt.AlignmentFlag.AlignCenter)
        hint.setStyleSheet("color:#bbbbbb;")
        lay.addWidget(hint)

        self.search = QLineEdit()
        self.search.setPlaceholderText("Название")
        self.search.setFixedWidth(720)
        self.search.setFont(QFont("Arial", 20))
        self.search.returnPressed.connect(self.search_open)
        lay.addWidget(self.search, alignment=Qt.AlignmentFlag.AlignCenter)

        browse = QPushButton("Открыть Netflix")
        browse.setFixedSize(420, 64)
        browse.setFont(QFont("Arial", 18, QFont.Weight.Bold))
        browse.clicked.connect(lambda: open_web("https://www.netflix.com/browse", drm=True))
        lay.addWidget(browse, alignment=Qt.AlignmentFlag.AlignCenter)

        find = QPushButton("Искать")
        find.setFixedSize(420, 64)
        find.setFont(QFont("Arial", 18, QFont.Weight.Bold))
        find.clicked.connect(self.search_open)
        lay.addWidget(find, alignment=Qt.AlignmentFlag.AlignCenter)

    def search_open(self):
        query = self.search.text().strip()
        if not query:
            open_web("https://www.netflix.com/browse", drm=True)
            return
        open_web("https://www.netflix.com/search?q=" + quote(query), drm=True)

    def keyPressEvent(self, event):
        if event.key() == Qt.Key.Key_Escape:
            self.close()
            return
        super().keyPressEvent(event)


if __name__ == "__main__":
    app = QApplication(sys.argv)
    win = Netflix()
    sys.exit(app.exec())
