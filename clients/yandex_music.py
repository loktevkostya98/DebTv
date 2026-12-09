#!/usr/bin/env python3
"""DebTv Яндекс Музыка.

Официального десктоп-клиента под Linux нет.
Клиент ищет и открывает каталог в отдельном профиле браузера аккаунта,
чтобы логин жил как у пользователя Android.
"""

import sys
from urllib.parse import quote

from PyQt6.QtCore import Qt
from PyQt6.QtWidgets import (
    QApplication, QLabel, QLineEdit, QMainWindow, QPushButton, QVBoxLayout, QWidget,
)

from theme import boot
from web import open_web


class YandexMusic(QMainWindow):
    def __init__(self):
        super().__init__()
        self.setWindowTitle("Яндекс Музыка")
        self.setWindowFlags(Qt.WindowType.FramelessWindowHint)
        self.showFullScreen()

        root = QWidget()
        self.setCentralWidget(root)
        lay = QVBoxLayout(root)
        lay.setAlignment(Qt.AlignmentFlag.AlignCenter)
        lay.setSpacing(24)

        title = QLabel("Яндекс Музыка")
        title.setObjectName("accent")
        title.setAlignment(Qt.AlignmentFlag.AlignCenter)
        lay.addWidget(title)

        hint = QLabel("Логин сохраняется в профиле этого аккаунта DebTv")
        hint.setObjectName("hint")
        hint.setAlignment(Qt.AlignmentFlag.AlignCenter)
        lay.addWidget(hint)

        self.search = QLineEdit()
        self.search.setPlaceholderText("Исполнитель, трек, плейлист")
        self.search.setFixedWidth(700)
        self.search.returnPressed.connect(self.search_open)
        lay.addWidget(self.search, alignment=Qt.AlignmentFlag.AlignCenter)

        open_btn = QPushButton("Открыть мою музыку")
        open_btn.setFixedSize(420, 70)
        open_btn.clicked.connect(lambda: open_web("https://music.yandex.ru"))
        lay.addWidget(open_btn, alignment=Qt.AlignmentFlag.AlignCenter)

        find_btn = QPushButton("Искать")
        find_btn.setFixedSize(420, 70)
        find_btn.clicked.connect(self.search_open)
        lay.addWidget(find_btn, alignment=Qt.AlignmentFlag.AlignCenter)

    def search_open(self):
        query = self.search.text().strip()
        if not query:
            open_web("https://music.yandex.ru")
            return
        open_web("https://music.yandex.ru/search?text=" + quote(query))

    def keyPressEvent(self, event):
        if event.key() == Qt.Key.Key_Escape:
            self.close()
            return
        super().keyPressEvent(event)


if __name__ == "__main__":
    app = QApplication(sys.argv)
    boot(app)
    win = YandexMusic()
    sys.exit(app.exec())
