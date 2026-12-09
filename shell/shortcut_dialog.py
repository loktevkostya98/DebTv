"""Диалог нового ярлыка на XMB."""

from PyQt6.QtCore import Qt
from PyQt6.QtWidgets import (
    QComboBox, QDialog, QHBoxLayout, QLabel, QLineEdit, QPushButton, QVBoxLayout,
)

CATS = [
    ("films", "Фильмы"),
    ("music", "Музыка"),
    ("tv", "ТВ"),
    ("games", "Игры"),
    ("system", "Система"),
]


class ShortcutDialog(QDialog):
    def __init__(self, parent=None):
        super().__init__(parent)
        self.setWindowTitle("Новый ярлык")
        self.setWindowFlags(Qt.WindowType.FramelessWindowHint | Qt.WindowType.Dialog)
        self.showFullScreen()
        self.result = None

        lay = QVBoxLayout(self)
        title = QLabel("Ярлык")
        title.setObjectName("accent")
        lay.addWidget(title)
        hint = QLabel("Своя ссылка появится в выбранном разделе. Delete на ярлыке убирает его.")
        hint.setObjectName("hint")
        hint.setWordWrap(True)
        lay.addWidget(hint)

        self.name = QLineEdit()
        self.name.setPlaceholderText("Название")
        lay.addWidget(self.name)

        self.url = QLineEdit()
        self.url.setPlaceholderText("https://")
        lay.addWidget(self.url)

        self.category = QComboBox()
        for cat_id, label in CATS:
            self.category.addItem(label, cat_id)
        lay.addWidget(self.category)

        row = QHBoxLayout()
        ok = QPushButton("Добавить")
        ok.clicked.connect(self._accept)
        cancel = QPushButton("Отмена")
        cancel.clicked.connect(self.reject)
        row.addWidget(ok)
        row.addWidget(cancel)
        lay.addLayout(row)
        self.name.setFocus()

    def _accept(self):
        name = self.name.text().strip()
        url = self.url.text().strip()
        if url and not url.startswith(("http://", "https://")):
            url = "https://" + url
        if not name or not url.startswith(("http://", "https://")):
            self.url.setPlaceholderText("Нужны название и ссылка http(s)")
            return
        self.result = {
            "name": name,
            "url": url,
            "category": self.category.currentData(),
        }
        self.accept()
