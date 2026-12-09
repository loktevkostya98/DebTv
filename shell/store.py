#!/usr/bin/env python3
"""
DebTv Store - свой магазин приложений.
Реальная установка из apt / flatpak.
"""

import subprocess
from PyQt6.QtWidgets import QDialog, QVBoxLayout, QListWidget, QPushButton, QLabel, QMessageBox
from PyQt6.QtCore import Qt

class StoreDialog(QDialog):
    def __init__(self, parent=None):
        super().__init__(parent)
        self.setWindowTitle("DebTv Магазин")
        self.showFullScreen()
        self.setStyleSheet("background: #0a0a1a; color: white;")

        lay = QVBoxLayout(self)
        lay.addWidget(QLabel("Магазин приложений DebTv"))

        self.apps = {
            "Kodi медиацентр": "kodi",
            "VLC плеер": "vlc",
            "Firefox": "firefox-esr",
            "Ядра libretro дополнительно": "libretro-bsnes libretro-snes9x",
            "Flatpak support": "flatpak",
        }

        self.list = QListWidget()
        self.list.addItems(self.apps.keys())
        lay.addWidget(self.list)

        btn = QPushButton("Установить выбранное")
        btn.clicked.connect(self.install_selected)
        lay.addWidget(btn)

    def install_selected(self):
        item = self.list.currentItem()
        if not item:
            return
        pkg = self.apps[item.text()]
        try:
            subprocess.check_call(["sudo", "apt", "install", "-y"] + pkg.split())
            QMessageBox.information(self, "Готово", f"{item.text()} установлен!")
        except Exception as e:
            QMessageBox.warning(self, "Ошибка", str(e))

    def keyPressEvent(self, event):
        if event.key() == Qt.Key.Key_Escape:
            self.close()
