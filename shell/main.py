#!/usr/bin/env python3
"""
DebTv Shell v0.3
Кастомная оболочка для ТВ-приставки. Делаем из старых ноутов пиздатую телеку!
Навигация: стрелки / WASD / геймпад D-pad, Enter/А, Esc/Назад (не закрывает оболочку).
"""

import sys
import os
import subprocess
from PyQt6.QtWidgets import (
    QApplication, QMainWindow, QWidget, QVBoxLayout, QHBoxLayout,
    QLabel, QGridLayout, QPushButton, QFrame
)
from PyQt6.QtCore import Qt, QTimer, QSize
from PyQt6.QtGui import QFont, QPixmap, QColor, QPalette, QIcon

from settings import SettingsDialog

class TopBar(QFrame):
    def __init__(self):
        super().__init__()
        self.setFixedHeight(60)
        self.setStyleSheet("background: rgba(10, 10, 26, 200); border-bottom: 2px solid #00ffff;")
        layout = QHBoxLayout(self)
        layout.setContentsMargins(20, 0, 20, 0)

        self.clock = QLabel("00:00")
        self.clock.setFont(QFont("Arial", 18, QFont.Weight.Bold))
        self.clock.setStyleSheet("color: #00ffff;")

        self.battery = QLabel("🔋 100%")
        self.battery.setFont(QFont("Arial", 16))
        self.battery.setStyleSheet("color: #00ff88;")

        self.net = QLabel("🌐 0 Мбит/с")
        self.net.setFont(QFont("Arial", 16))
        self.net.setStyleSheet("color: #ffff00;")

        layout.addWidget(self.clock)
        layout.addStretch()
        layout.addWidget(self.net)
        layout.addWidget(self.battery)

        self.timer = QTimer(self)
        self.timer.timeout.connect(self.update_info)
        self.timer.start(1000)
        self.update_info()

    def update_info(self):
        from datetime import datetime
        self.clock.setText(datetime.now().strftime("%H:%M"))
        # TODO: реальная батарея через psutil / upower
        # TODO: скорость сети через psutil.net_io_counters

class AppIcon(QPushButton):
    def __init__(self, name, icon_text="🎮", color="#1a1a2e"):
        super().__init__()
        self.name = name
        self.setFixedSize(180, 140)
        self.setText(f"{icon_text}\n{name}")
        self.setFont(QFont("Arial", 16, QFont.Weight.Bold))
        self.setStyleSheet(f"""
            QPushButton {{
                background: {color};
                color: white;
                border: 3px solid #00ffff;
                border-radius: 15px;
            }}
            QPushButton:focus {{
                background: #00ffff;
                color: black;
                border: 3px solid white;
            }}
        """)
        self.setFocusPolicy(Qt.FocusPolicy.StrongFocus)

class DebTvShell(QMainWindow):
    def __init__(self):
        super().__init__()
        self.setWindowTitle("DebTv")
        self.setWindowFlags(Qt.WindowType.FramelessWindowHint | Qt.WindowType.WindowStaysOnTopHint)
        self.showFullScreen()

        central = QWidget()
        self.setCentralWidget(central)
        main_layout = QVBoxLayout(central)
        main_layout.setContentsMargins(0, 0, 0, 0)
        main_layout.setSpacing(0)

        # Фон
        central.setStyleSheet("background: qlineargradient(x1:0, y1:0, x2:1, y2:1, stop:0 #0a0a1a, stop:1 #1a0a2e);")

        self.topbar = TopBar()
        main_layout.addWidget(self.topbar)

        # Сетка приложений
        grid_widget = QWidget()
        self.grid = QGridLayout(grid_widget)
        self.grid.setSpacing(30)
        self.grid.setContentsMargins(80, 40, 80, 40)

        apps = [
            ("YouTube", "▶️", "#ff0000"),
            ("Яндекс Музыка", "🎵", "#ffcc00"),
            ("Spotify", "💿", "#1db954"),
            ("Кинопоиск", "🎬", "#ff6600"),
            ("IPTV", "📺", "#00aaff"),
            ("Файлы", "📁", "#4488ff"),
            ("Настройки", "⚙️", "#888888"),
            ("Терминал", "💻", "#00ff00"),
            ("Эмуляторы", "🎮", "#ff00ff"),
            ("Магазин", "🛒", "#aa00ff"),
        ]

        self.icons = []
        for i, (name, icon, color) in enumerate(apps):
            btn = AppIcon(name, icon, color)
            btn.clicked.connect(lambda checked, n=name: self.launch_app(n))
            row = i // 5
            col = i % 5
            self.grid.addWidget(btn, row, col)
            self.icons.append(btn)

        main_layout.addWidget(grid_widget)
        main_layout.addStretch()

        if self.icons:
            self.icons[0].setFocus()

    def launch_app(self, name):
        print(f"Запуск: {name}")
        if name == "Терминал":
            subprocess.Popen(["xterm", "-fa", "DejaVu Sans Mono", "-fs", "16", "-bg", "black", "-fg", "#00ff00"])
        elif name == "YouTube":
            subprocess.Popen(["chromium", "--kiosk", "--app=https://www.youtube.com"])
        elif name == "Яндекс Музыка":
            subprocess.Popen(["chromium", "--kiosk", "--app=https://music.yandex.ru"])
        elif name == "Spotify":
            subprocess.Popen(["chromium", "--kiosk", "--app=https://open.spotify.com"])
        elif name == "Кинопоиск":
            subprocess.Popen(["chromium", "--kiosk", "--app=https://www.kinopoisk.ru"])
        elif name == "IPTV":
            subprocess.Popen(["mpv", "--fullscreen"])  # заглушка, потом playlist
        elif name == "Файлы":
            subprocess.Popen(["pcmanfm"])  # или thunar
        elif name == "Эмуляторы":
            subprocess.Popen(["retroarch"])
        elif name == "Магазин":
            print("Магазин приложений — в разработке")
        elif name == "Настройки":
            dlg = SettingsDialog(self)
            dlg.exec()

    def keyPressEvent(self, event):
        key = event.key()
        # Не закрываем оболочку на Esc / Alt+F4
        if key in (Qt.Key.Key_Escape, Qt.Key.Key_Alt, Qt.Key.Key_F4):
            event.accept()
            return
        super().keyPressEvent(event)

if __name__ == "__main__":
    app = QApplication(sys.argv)
    app.setStyle("Fusion")
    shell = DebTvShell()
    sys.exit(app.exec())
