#!/usr/bin/env python3
"""
DebTv Store - свой магазин приложений.
Загрузка из известных репозиториев, авто-добавление иконок.
"""

from PyQt6.QtWidgets import QDialog, QVBoxLayout, QListWidget, QPushButton, QLabel
from PyQt6.QtCore import Qt

class StoreDialog(QDialog):
    def __init__(self, parent=None):
        super().__init__(parent)
        self.setWindowTitle("DebTv Магазин")
        self.showFullScreen()
        self.setStyleSheet("background: #0a0a1a; color: white;")

        lay = QVBoxLayout(self)
        lay.addWidget(QLabel("Магазин приложений DebTv"))
        lay.addWidget(QLabel("Иконки будут автоматически добавляться в меню"))

        self.list = QListWidget()
        self.list.addItems([
            "RetroArch (эмуляторы) — уже установлен",
            "Kodi — медиацентр",
            "mpv — плеер",
            "Дополнительные ядра libretro",
            "Flatpak приложения"
        ])
        lay.addWidget(self.list)

        btn = QPushButton("Установить выбранное (apt/flatpak)")
        btn.clicked.connect(self.install_selected)
        lay.addWidget(btn)

    def install_selected(self):
        print("Установка из магазина... (заглушка)")
        # TODO: реальный apt / flatpak install + добавление иконки в shell

    def keyPressEvent(self, event):
        if event.key() == Qt.Key.Key_Escape:
            self.close()
