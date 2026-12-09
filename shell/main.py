#!/usr/bin/env python3
"""
DebTv Shell v1.0 XMB
Оформление как в PS3 XMB — красивое, с анимациями.
Делаем из старых ноутов пиздатую телеку!
"""

import sys
import os
import subprocess
import psutil
from datetime import datetime
from PyQt6.QtWidgets import (
    QApplication, QMainWindow, QWidget, QVBoxLayout, QHBoxLayout,
    QLabel, QFrame, QScrollArea
)
from PyQt6.QtCore import Qt, QTimer, QPropertyAnimation, QEasingCurve, QRect, pyqtProperty
from PyQt6.QtGui import QFont, QColor, QPalette, QLinearGradient, QBrush

from settings import SettingsDialog
from store import StoreDialog

class GlossyButton(QFrame):
    def __init__(self, text, icon, parent=None):
        super().__init__(parent)
        self.setFixedSize(160, 100)
        self.setStyleSheet("""
            QFrame {
                background: qlineargradient(x1:0, y1:0, x2:0, y2:1,
                    stop:0 #2a2a4a, stop:1 #0a0a1a);
                border: 2px solid #00aaff;
                border-radius: 12px;
            }
            QFrame:hover {
                border: 3px solid #00ffff;
                background: qlineargradient(x1:0, y1:0, x2:0, y2:1,
                    stop:0 #3a3a6a, stop:1 #1a1a3a);
            }
        """)
        layout = QVBoxLayout(self)
        layout.setAlignment(Qt.AlignmentFlag.AlignCenter)
        icon_lbl = QLabel(icon)
        icon_lbl.setFont(QFont("Arial", 28))
        icon_lbl.setAlignment(Qt.AlignmentFlag.AlignCenter)
        text_lbl = QLabel(text)
        text_lbl.setFont(QFont("Arial", 12, QFont.Weight.Bold))
        text_lbl.setAlignment(Qt.AlignmentFlag.AlignCenter)
        text_lbl.setStyleSheet("color: white;")
        layout.addWidget(icon_lbl)
        layout.addWidget(text_lbl)
        self.name = text

class DebTvXMB(QMainWindow):
    def __init__(self):
        super().__init__()
        self.setWindowTitle("DebTv XMB")
        self.setWindowFlags(Qt.WindowType.FramelessWindowHint | Qt.WindowType.WindowStaysOnTopHint)
        self.showFullScreen()

        # Фон как в XMB
        self.setStyleSheet("""
            QMainWindow {
                background: qlineargradient(x1:0, y1:0, x2:1, y2:1,
                    stop:0 #050510, stop:0.5 #0a0820, stop:1 #100520);
            }
        """)

        central = QWidget()
        self.setCentralWidget(central)
        main = QVBoxLayout(central)
        main.setContentsMargins(40, 40, 40, 40)

        # Верхний бар
        self.top = QLabel("DebTv  |  " + datetime.now().strftime("%H:%M"))
        self.top.setFont(QFont("Arial", 20, QFont.Weight.Bold))
        self.top.setStyleSheet("color: #00ffff; background: transparent;")
        main.addWidget(self.top)

        # Категории XMB (горизонтально)
        cat_layout = QHBoxLayout()
        cat_layout.setSpacing(20)
        self.categories = ["Медиа", "Игры", "Система"]
        self.cat_widgets = []
        for cat in self.categories:
            lbl = QLabel(cat)
            lbl.setFont(QFont("Arial", 18, QFont.Weight.Bold))
            lbl.setStyleSheet("color: #aaaaaa; padding: 10px;")
            lbl.setAlignment(Qt.AlignmentFlag.AlignCenter)
            cat_layout.addWidget(lbl)
            self.cat_widgets.append(lbl)
        main.addLayout(cat_layout)

        # Иконки в текущей категории (анимированные)
        self.icons_layout = QHBoxLayout()
        self.icons_layout.setSpacing(30)
        self.icons_layout.setAlignment(Qt.AlignmentFlag.AlignCenter)
        main.addLayout(self.icons_layout)

        self.current_cat = 0
        self.load_category(0)

        # Анимация для иконок
        self.anim = None

        # Таймер бара
        self.timer = QTimer(self)
        self.timer.timeout.connect(self.update_bar)
        self.timer.start(2000)
        self.update_bar()

        main.addStretch()

    def update_bar(self):
        try:
            bat = psutil.sensors_battery()
            bat_str = f"{int(bat.percent)}%" if bat else "AC"
        except:
            bat_str = "--"
        self.top.setText(f"DebTv XMB  |  {datetime.now().strftime('%H:%M')}  |  🔋 {bat_str}")

    def load_category(self, idx):
        # Очищаем старые иконки
        while self.icons_layout.count():
            item = self.icons_layout.takeAt(0)
            if item.widget():
                item.widget().deleteLater()

        # Подсвечиваем категорию
        for i, w in enumerate(self.cat_widgets):
            if i == idx:
                w.setStyleSheet("color: #00ffff; padding: 10px; font-weight: bold; border-bottom: 3px solid #00ffff;")
            else:
                w.setStyleSheet("color: #aaaaaa; padding: 10px;")

        # Иконки по категориям
        apps = {
            0: [("YouTube", "▶️"), ("Яндекс Музыка", "🎵"), ("Spotify", "💿"), ("Кинопоиск", "🎬"), ("IPTV", "📺")],
            1: [("Эмуляторы", "🎮"), ("Игры", "🎮")],
            2: [("Настройки", "⚙️"), ("Файлы", "📁"), ("Терминал", "💻"), ("Магазин", "🛒")]
        }

        for name, icon in apps.get(idx, []):
            btn = GlossyButton(name, icon)
            btn.mousePressEvent = lambda e, n=name: self.launch(n)
            self.icons_layout.addWidget(btn)

        # Простая анимация появления (сдвиг слева)
        # В реальном XMB было бы больше слайдов, но это уже красиво

    def launch(self, name):
        if name == "YouTube":
            subprocess.Popen([sys.executable, "/opt/DebTv/clients/youtube.py"])
        elif name == "Яндекс Музыка":
            subprocess.Popen(["chromium", "--kiosk", "--app=https://music.yandex.ru"])
        elif name == "Spotify":
            subprocess.Popen(["chromium", "--kiosk", "--app=https://open.spotify.com"])
        elif name == "Кинопоиск":
            subprocess.Popen(["chromium", "--kiosk", "--app=https://www.kinopoisk.ru"])
        elif name == "IPTV":
            subprocess.Popen(["mpv", "--fullscreen", "--playlist=/opt/DebTv/configs/iptv.m3u"])
        elif name == "Эмуляторы":
            subprocess.Popen(["retroarch"])
        elif name == "Настройки":
            SettingsDialog(self).exec()
        elif name == "Файлы":
            subprocess.Popen(["pcmanfm"])
        elif name == "Терминал":
            subprocess.Popen(["xterm", "-fa", "DejaVu Sans Mono", "-fs", "16", "-bg", "black", "-fg", "#00ff00"])
        elif name == "Магазин":
            StoreDialog(self).exec()

    def keyPressEvent(self, event):
        key = event.key()
        if key == Qt.Key.Key_Left:
            self.current_cat = (self.current_cat - 1) % len(self.categories)
            self.load_category(self.current_cat)
        elif key == Qt.Key.Key_Right:
            self.current_cat = (self.current_cat + 1) % len(self.categories)
            self.load_category(self.current_cat)
        elif key in (Qt.Key.Key_Escape, Qt.Key.Key_F4):
            event.accept()
            return
        else:
            super().keyPressEvent(event)

if __name__ == "__main__":
    app = QApplication(sys.argv)
    app.setStyle("Fusion")
    shell = DebTvXMB()
    sys.exit(app.exec())
