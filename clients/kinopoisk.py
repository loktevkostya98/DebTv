#!/usr/bin/env python3
"""Кинопоиск: поиск и разделы в браузере профиля аккаунта DebTv."""

import sys
from urllib.parse import quote

from PyQt6.QtCore import Qt
from PyQt6.QtGui import QFont
from PyQt6.QtWidgets import (
    QApplication, QLabel, QLineEdit, QMainWindow, QPushButton, QVBoxLayout, QWidget,
)

from web import open_web


class Kinopoisk(QMainWindow):
    def __init__(self):
        super().__init__()
        self.setWindowTitle("Кинопоиск")
        self.setWindowFlags(Qt.WindowType.FramelessWindowHint)
        self.showFullScreen()
        self.setStyleSheet("background:#14080c; color:white;")

        root = QWidget()
        self.setCentralWidget(root)
        lay = QVBoxLayout(root)
        lay.setAlignment(Qt.AlignmentFlag.AlignCenter)
        lay.setSpacing(18)

        title = QLabel("Кинопоиск")
        title.setFont(QFont("Arial", 40, QFont.Weight.Bold))
        title.setStyleSheet("color:#ff5533;")
        title.setAlignment(Qt.AlignmentFlag.AlignCenter)
        lay.addWidget(title)

        hint = QLabel("Логин HD живёт в этом аккаунте DebTv")
        hint.setAlignment(Qt.AlignmentFlag.AlignCenter)
        hint.setStyleSheet("color:#bbbbbb;")
        lay.addWidget(hint)

        self.search = QLineEdit()
        self.search.setPlaceholderText("Фильм или сериал")
        self.search.setFixedWidth(720)
        self.search.setFont(QFont("Arial", 20))
        self.search.returnPressed.connect(self.search_open)
        lay.addWidget(self.search, alignment=Qt.AlignmentFlag.AlignCenter)

        buttons = [
            ("Открыть HD", "https://hd.kinopoisk.ru"),
            ("Фильмы", "https://www.kinopoisk.ru/lists/movies/"),
            ("Сериалы", "https://www.kinopoisk.ru/lists/movies/series-top250/"),
            ("Искать", None),
        ]
        for text, url in buttons:
            btn = QPushButton(text)
            btn.setFixedSize(420, 64)
            btn.setFont(QFont("Arial", 18, QFont.Weight.Bold))
            if url:
                btn.clicked.connect(lambda _=False, u=url: open_web(u))
            else:
                btn.clicked.connect(self.search_open)
            lay.addWidget(btn, alignment=Qt.AlignmentFlag.AlignCenter)

    def search_open(self):
        query = self.search.text().strip()
        if not query:
            open_web("https://hd.kinopoisk.ru")
            return
        open_web("https://www.kinopoisk.ru/index.php?kp_query=" + quote(query))

    def keyPressEvent(self, event):
        if event.key() == Qt.Key.Key_Escape:
            self.close()
            return
        super().keyPressEvent(event)


if __name__ == "__main__":
    app = QApplication(sys.argv)
    win = Kinopoisk()
    sys.exit(app.exec())
