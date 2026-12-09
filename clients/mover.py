#!/usr/bin/env python3
"""DebTv Mover.uz — поиск по видеохостингу и просмотр в профиле аккаунта."""

import html
import re
import sys
import urllib.parse
import urllib.request

from PyQt6.QtCore import Qt
from PyQt6.QtWidgets import (
    QApplication, QHBoxLayout, QLabel, QLineEdit, QListWidget,
    QMainWindow, QPushButton, QVBoxLayout, QWidget,
)

from theme import boot
from web import open_web

CARD = re.compile(
    r'<h5 class="title">\s*<a href="(https://mover\.uz/watch/[^"]+)" title="([^"]*)"',
    re.I,
)


def fetch(url):
    req = urllib.request.Request(url, headers={"User-Agent": "DebTv"})
    with urllib.request.urlopen(req, timeout=25) as resp:
        return resp.read().decode("utf-8", "replace")


def parse(page):
    found = []
    seen = set()
    for url, title in CARD.findall(page):
        if url in seen:
            continue
        seen.add(url)
        found.append((html.unescape(title).strip() or url, url))
    return found


class Mover(QMainWindow):
    def __init__(self):
        super().__init__()
        self.setWindowTitle("Mover.uz")
        self.setWindowFlags(Qt.WindowType.FramelessWindowHint)
        self.showFullScreen()
        self.videos = []

        root = QWidget()
        self.setCentralWidget(root)
        lay = QVBoxLayout(root)

        title = QLabel("Mover.uz")
        title.setObjectName("accent")
        title.setAlignment(Qt.AlignmentFlag.AlignCenter)
        lay.addWidget(title)

        hint = QLabel("Поиск по mover.uz. Enter открывает ролик.")
        hint.setObjectName("hint")
        lay.addWidget(hint)

        self.search = QLineEdit()
        self.search.setPlaceholderText("Что искать")
        self.search.returnPressed.connect(self.do_search)
        lay.addWidget(self.search)

        self.results = QListWidget()
        self.results.itemDoubleClicked.connect(self.open_selected)
        lay.addWidget(self.results)

        row = QHBoxLayout()
        find = QPushButton("Искать")
        find.clicked.connect(self.do_search)
        latest = QPushButton("Новое")
        latest.clicked.connect(self.load_latest)
        home = QPushButton("Открыть сайт")
        home.clicked.connect(lambda: open_web("https://mover.uz/"))
        row.addWidget(find)
        row.addWidget(latest)
        row.addWidget(home)
        lay.addLayout(row)
        self.load_latest()

    def show_items(self, items):
        self.results.clear()
        self.videos = items
        if not items:
            self.results.addItem("Ничего не нашлось")
            return
        for name, _url in items:
            self.results.addItem(name)

    def do_search(self):
        query = self.search.text().strip()
        if not query:
            self.load_latest()
            return
        url = "https://mover.uz/search?q=" + urllib.parse.quote(query)
        try:
            self.show_items(parse(fetch(url)))
        except Exception as exc:
            self.videos = []
            self.results.clear()
            self.results.addItem(f"Ошибка: {exc}")

    def load_latest(self):
        try:
            self.show_items(parse(fetch("https://mover.uz/video/latest")))
        except Exception as exc:
            self.videos = []
            self.results.clear()
            self.results.addItem(f"Ошибка: {exc}")

    def open_selected(self):
        idx = self.results.currentRow()
        if 0 <= idx < len(self.videos):
            open_web(self.videos[idx][1])

    def keyPressEvent(self, event):
        if event.key() == Qt.Key.Key_Escape:
            self.close()
            return
        if event.key() in (Qt.Key.Key_Return, Qt.Key.Key_Enter) and not self.search.hasFocus():
            self.open_selected()
            return
        super().keyPressEvent(event)


if __name__ == "__main__":
    app = QApplication(sys.argv)
    boot(app)
    win = Mover()
    sys.exit(app.exec())
