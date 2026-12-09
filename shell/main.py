#!/usr/bin/env python3
"""
DebTv Shell v0.6
Делаем из старых ноутов пиздатую телеку!
Бар скрывается в fullscreen, реальный мониторинг, системный.
"""

import sys
import os
import subprocess
import psutil
from datetime import datetime
from PyQt6.QtWidgets import (
    QApplication, QMainWindow, QWidget, QVBoxLayout, QHBoxLayout,
    QLabel, QGridLayout, QPushButton, QFrame
)
from PyQt6.QtCore import Qt, QTimer
from PyQt6.QtGui import QFont

from settings import SettingsDialog
from store import StoreDialog
from power import PowerMenu

class TopBar(QFrame):
    def __init__(self):
        super().__init__()
        self.setFixedHeight(60)
        self.setStyleSheet("background: rgba(10, 10, 26, 220); border-bottom: 2px solid #00ffff;")
        layout = QHBoxLayout(self)
        layout.setContentsMargins(20, 0, 20, 0)

        self.clock = QLabel("00:00")
        self.clock.setFont(QFont("Arial", 18, QFont.Weight.Bold))
        self.clock.setStyleSheet("color: #00ffff;")

        self.battery = QLabel("🔋 --%")
        self.battery.setFont(QFont("Arial", 16))
        self.battery.setStyleSheet("color: #00ff88;")

        self.net = QLabel("🌐 -- Мбит/с")
        self.net.setFont(QFont("Arial", 16))
        self.net.setStyleSheet("color: #ffff00;")

        layout.addWidget(self.clock)
        layout.addStretch()
        layout.addWidget(self.net)
        layout.addWidget(self.battery)

        self.prev_net = psutil.net_io_counters()
        self.timer = QTimer(self)
        self.timer.timeout.connect(self.update_info)
        self.timer.start(2000)
        self.update_info()

    def update_info(self):
        self.clock.setText(datetime.now().strftime("%H:%M"))
        try:
            bat = psutil.sensors_battery()
            if bat:
                percent = int(bat.percent)
                charging = "⚡" if bat.power_plugged else ""
                self.battery.setText(f"🔋 {percent}% {charging}")
            else:
                self.battery.setText("🔋 AC")
        except:
            self.battery.setText("🔋 --%")

        try:
            curr = psutil.net_io_counters()
            delta = (curr.bytes_recv + curr.bytes_sent) - (self.prev_net.bytes_recv + self.prev_net.bytes_sent)
            mbps = (delta * 8) / (2 * 1_000_000)
            self.net.setText(f"🌐 {mbps:.1f} Мбит/с")
            self.prev_net = curr
        except:
            pass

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

        central.setStyleSheet("background: qlineargradient(x1:0, y1:0, x2:1, y2:1, stop:0 #0a0a1a, stop:1 #1a0a2e);")

        self.topbar = TopBar()
        main_layout.addWidget(self.topbar)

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
            ("Питание", "⏻", "#ff4444"),
        ]

        self.icons = []
        for i, (name, icon, color) in enumerate(apps):
            btn = AppIcon(name, icon, color)
            btn.clicked.connect(lambda checked, n=name: self.launch_app(n))
            row, col = divmod(i, 5)
            self.grid.addWidget(btn, row, col)
            self.icons.append(btn)

        main_layout.addWidget(grid_widget)
        main_layout.addStretch()

        if self.icons:
            self.icons[0].setFocus()

        # Таймер для проверки fullscreen (простой способ)
        self.fs_timer = QTimer(self)
        self.fs_timer.timeout.connect(self.check_fullscreen)
        self.fs_timer.start(1000)

    def check_fullscreen(self):
        # Если активно окно не наше — скрываем бар (упрощённо для TV)
        active = QApplication.activeWindow()
        if active is not self:
            self.topbar.hide()
        else:
            self.topbar.show()

    def launch_app(self, name):
        self.topbar.hide()  # сразу прячем при запуске
        if name == "Терминал":
            subprocess.Popen(["xterm", "-fa", "DejaVu Sans Mono", "-fs", "16", "-bg", "black", "-fg", "#00ff00", "-fullscreen"])
        elif name == "YouTube":
            subprocess.Popen([sys.executable, "/opt/DebTv/clients/youtube.py"])
        elif name == "Яндекс Музыка":
            subprocess.Popen(["chromium", "--kiosk", "--app=https://music.yandex.ru"])
        elif name == "Spotify":
            subprocess.Popen(["chromium", "--kiosk", "--app=https://open.spotify.com"])
        elif name == "Кинопоиск":
            subprocess.Popen(["chromium", "--kiosk", "--app=https://www.kinopoisk.ru"])
        elif name == "IPTV":
            subprocess.Popen(["mpv", "--fullscreen", "--playlist=/opt/DebTv/configs/iptv.m3u"])
        elif name == "Файлы":
            subprocess.Popen(["pcmanfm"])
        elif name == "Эмуляторы":
            subprocess.Popen(["retroarch"])
        elif name == "Магазин":
            dlg = StoreDialog(self)
            dlg.exec()
            self.topbar.show()
        elif name == "Настройки":
            dlg = SettingsDialog(self)
            dlg.exec()
            self.topbar.show()
        elif name == "Питание":
            dlg = PowerMenu(self)
            dlg.exec()
            self.topbar.show()

    def keyPressEvent(self, event):
        if event.key() in (Qt.Key.Key_Escape, Qt.Key.Key_F4):
            event.accept()
            return
        if event.key() == Qt.Key.Key_F12:
            dlg = PowerMenu(self)
            dlg.exec()
            return
        super().keyPressEvent(event)

if __name__ == "__main__":
    app = QApplication(sys.argv)
    app.setStyle("Fusion")
    shell = DebTvShell()
    sys.exit(app.exec())
