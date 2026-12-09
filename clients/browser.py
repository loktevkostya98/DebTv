#!/usr/bin/env python3
"""Браузер DebTv. Своя панель, как у оболочки, закладки на домашнем экране."""

import os
import sys
import urllib.parse
from pathlib import Path

from PyQt6.QtCore import Qt, QUrl
from PyQt6.QtWidgets import (
    QApplication, QHBoxLayout, QLabel, QLineEdit, QMainWindow,
    QPushButton, QScrollArea, QVBoxLayout, QWidget,
)

sys.path.insert(0, str(Path(__file__).resolve().parents[1] / "clients"))

from bookmarks import load, save  # noqa: E402
from theme import boot  # noqa: E402
from web import open_web  # noqa: E402

try:
    from PyQt6.QtWebEngineCore import QWebEnginePage, QWebEngineProfile
    from PyQt6.QtWebEngineWidgets import QWebEngineView
    HAS_ENGINE = True
except Exception:
    HAS_ENGINE = False


def normalize(text):
    text = text.strip()
    if not text:
        return ""
    if text.startswith(("http://", "https://")):
        return text
    if " " in text or "." not in text:
        return "https://yandex.ru/search/?text=" + urllib.parse.quote(text)
    return "https://" + text


class Browser(QMainWindow):
    def __init__(self):
        super().__init__()
        self.setWindowTitle("DebTv")
        self.setWindowFlags(Qt.WindowType.FramelessWindowHint)
        self.showFullScreen()
        self.bookmarks = load()
        self.selected = -1
        self.view = None

        root = QWidget()
        self.setCentralWidget(root)
        lay = QVBoxLayout(root)

        bar = QHBoxLayout()
        self.back_btn = QPushButton("←")
        self.fwd_btn = QPushButton("→")
        self.home_btn = QPushButton("Дом")
        self.reload_btn = QPushButton("Обновить")
        for btn in (self.back_btn, self.fwd_btn, self.home_btn, self.reload_btn):
            btn.setFixedHeight(48)
            bar.addWidget(btn)
        self.address = QLineEdit()
        self.address.setPlaceholderText("Адрес или запрос")
        self.address.returnPressed.connect(self.go)
        bar.addWidget(self.address, 1)
        go = QPushButton("Открыть")
        go.setFixedHeight(48)
        go.clicked.connect(self.go)
        star = QPushButton("В закладки")
        star.setFixedHeight(48)
        star.clicked.connect(self.add_current)
        bar.addWidget(go)
        bar.addWidget(star)
        lay.addLayout(bar)

        self.back_btn.clicked.connect(self.back)
        self.fwd_btn.clicked.connect(self.forward)
        self.home_btn.clicked.connect(self.show_home)
        self.reload_btn.clicked.connect(self.reload)

        self.strip_host = QWidget()
        self.strip = QHBoxLayout(self.strip_host)
        self.strip.setAlignment(Qt.AlignmentFlag.AlignLeft)
        scroll = QScrollArea()
        scroll.setWidgetResizable(True)
        scroll.setFixedHeight(72)
        scroll.setFrameShape(QScrollArea.Shape.NoFrame)
        scroll.setWidget(self.strip_host)
        lay.addWidget(scroll)

        self.home = QWidget()
        self.home_lay = QVBoxLayout(self.home)
        title = QLabel("Закладки")
        title.setObjectName("accent")
        self.home_lay.addWidget(title)
        self.note = QLabel("Ссылки открываются здесь. Свои добавляются кнопкой «В закладки».")
        self.note.setObjectName("hint")
        self.note.setWordWrap(True)
        self.home_lay.addWidget(self.note)
        self.grid_host = QWidget()
        self.grid = QHBoxLayout(self.grid_host)
        self.grid.setAlignment(Qt.AlignmentFlag.AlignLeft | Qt.AlignmentFlag.AlignTop)
        self.home_lay.addWidget(self.grid_host)
        self.home_lay.addStretch()
        lay.addWidget(self.home, 1)

        if HAS_ENGINE:
            folder = Path.home() / ".config" / "debtv" / "browser" / os.environ.get("DEBTV_PROFILE", "default")
            folder.mkdir(parents=True, exist_ok=True)
            profile = QWebEngineProfile("debtv-browser", self)
            profile.setPersistentStoragePath(str(folder))
            profile.setCachePath(str(folder / "cache"))
            profile.setPersistentCookiesPolicy(
                QWebEngineProfile.PersistentCookiesPolicy.ForcePersistentCookies
            )
            self.view = QWebEngineView()
            page = QWebEnginePage(profile, self.view)
            self.view.setPage(page)
            self.view.urlChanged.connect(self._url_changed)
            self.view.setVisible(False)
            lay.addWidget(self.view, 1)
        else:
            self.note.setText("Встроенный движок не установлен. Ссылки откроются в Chromium, оформление панели остаётся здесь.")

        self._paint_bookmarks()
        self.show_home()

    def _paint_bookmarks(self):
        while self.strip.count():
            item = self.strip.takeAt(0)
            if item.widget():
                item.widget().deleteLater()
        while self.grid.count():
            item = self.grid.takeAt(0)
            if item.widget():
                item.widget().deleteLater()
        for index, mark in enumerate(self.bookmarks):
            chip = QPushButton(mark["name"])
            chip.setFixedHeight(48)
            chip.clicked.connect(lambda _=False, url=mark["url"]: self.open_url(url))
            self.strip.addWidget(chip)
            tile = QPushButton(mark["name"])
            tile.setFixedSize(180, 84)
            tile.clicked.connect(lambda _=False, i=index: self._pick(i))
            self.grid.addWidget(tile)

    def _pick(self, index):
        self.selected = index
        if 0 <= index < len(self.bookmarks):
            self.open_url(self.bookmarks[index]["url"])

    def _url_changed(self, url):
        self.address.setText(url.toString())

    def show_home(self):
        self.home.setVisible(True)
        if self.view is not None:
            self.view.setVisible(False)
        self.address.clear()

    def open_url(self, url):
        url = normalize(url)
        if not url:
            return
        self.address.setText(url)
        if self.view is None:
            open_web(url)
            return
        self.home.setVisible(False)
        self.view.setVisible(True)
        self.view.setUrl(QUrl(url))

    def go(self):
        self.open_url(self.address.text())

    def back(self):
        if self.view is not None and self.view.isVisible():
            self.view.back()
        else:
            self.show_home()

    def forward(self):
        if self.view is not None:
            self.view.forward()

    def reload(self):
        if self.view is not None and self.view.isVisible():
            self.view.reload()

    def add_current(self):
        url = normalize(self.address.text())
        if not url:
            return
        name = self.address.text().strip() or url
        if name.startswith("http"):
            host = urllib.parse.urlparse(url).netloc or url
            name = host.removeprefix("www.")
        self.bookmarks.append({"name": name[:32], "url": url})
        save(self.bookmarks)
        self._paint_bookmarks()

    def delete_selected(self):
        url = normalize(self.address.text())
        if not url:
            return
        self.bookmarks = [mark for mark in self.bookmarks if mark["url"] != url]
        save(self.bookmarks)
        self._paint_bookmarks()
        self.show_home()

    def keyPressEvent(self, event):
        if event.key() == Qt.Key.Key_Escape:
            if self.view is not None and self.view.isVisible():
                self.show_home()
            else:
                self.close()
            return
        if event.key() == Qt.Key.Key_F5:
            self.reload()
            return
        if event.key() == Qt.Key.Key_Delete:
            self.delete_selected()
            return
        super().keyPressEvent(event)


if __name__ == "__main__":
    app = QApplication(sys.argv)
    boot(app)
    win = Browser()
    sys.exit(app.exec())
