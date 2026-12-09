#!/usr/bin/env python3
"""
DebTv XMB Shell - оформление как в PS3 XMB.
Красивое, с анимациями, волнами и свечением.
Делаем из старых ноутов пиздатую телеку!
"""

import sys
import os
import subprocess
import psutil
from datetime import datetime
from PyQt6.QtWidgets import (
    QApplication, QMainWindow, QWidget, QVBoxLayout, QHBoxLayout,
    QLabel, QPushButton, QFrame, QStackedWidget, QGraphicsOpacityEffect
)
from PyQt6.QtCore import Qt, QTimer, QPropertyAnimation, QEasingCurve, QParallelAnimationGroup, QPoint
from PyQt6.QtGui import QFont, QColor, QPalette

class CategoryButton(QPushButton):
    def __init__(self, name, icon="🎮"):
        super().__init__(f"{icon}\n{name}")
        self.name = name
        self.setFixedSize(160, 100)
        self.setFont(QFont("Arial", 14, QFont.Weight.Bold))
        self.setStyleSheet("""
            QPushButton {
                background: rgba(20, 20, 40, 180);
                color: #aaaaaa;
                border: 2px solid #334455;
                border-radius: 12px;
            }
            QPushButton:focus {
                background: qlineargradient(x1:0, y1:0, x2:0, y2:1, stop:0 #00aaff, stop:1 #0066cc);
                color: white;
                border: 3px solid #00ffff;
            }
        """)
        self.setFocusPolicy(Qt.FocusPolicy.StrongFocus)

class AppButton(QPushButton):
    def __init__(self, name, icon="▶️"):
        super().__init__(f"  {icon}  {name}")
        self.name = name
        self.setFixedHeight(60)
        self.setFont(QFont("Arial", 18))
        self.setStyleSheet("""
            QPushButton {
                background: rgba(10, 10, 30, 160);
                color: #cccccc;
                border: none;
                border-left: 4px solid transparent;
                text-align: left;
                padding-left: 20px;
            }
            QPushButton:focus {
                background: rgba(0, 170, 255, 100);
                color: white;
                border-left: 6px solid #00ffff;
            }
        """)
        self.setFocusPolicy(Qt.FocusPolicy.StrongFocus)

class XMBShell(QMainWindow):
    def __init__(self):
        super().__init__()
        self.setWindowTitle("DebTv XMB")
        self.setWindowFlags(Qt.WindowType.FramelessWindowHint | Qt.WindowType.WindowStaysOnTopHint)
        self.showFullScreen()
        self.setStyleSheet("background: qlineargradient(x1:0, y1:0, x2:1, y2:1, stop:0 #050510, stop:1 #0a1530);")

        central = QWidget()
        self.setCentralWidget(central)
        layout = QVBoxLayout(central)
        layout.setContentsMargins(40, 40, 40, 40)

        # Верхний бар
        self.topbar = QLabel("DebTv  |  00:00  |  🔋 --%  |  🌐 -- Мбит/с")
        self.topbar.setFont(QFont("Arial", 16))
        self.topbar.setStyleSheet("color: #00ffff; background: rgba(0,0,0,150); padding: 10px; border-radius: 8px;")
        layout.addWidget(self.topbar)

        # Категории (XMB horizontal)
        cat_layout = QHBoxLayout()
        self.categories = [
            ("Медиа", "🎬"),
            ("Игры", "🎮"),
            ("Система", "⚙️"),
            ("Сеть", "🌐"),
        ]
        self.cat_buttons = []
        for name, icon in self.categories:
            btn = CategoryButton(name, icon)
            btn.clicked.connect(lambda c, n=name: self.select_category(n))
            cat_layout.addWidget(btn)
            self.cat_buttons.append(btn)
        layout.addLayout(cat_layout)

        # Вертикальный список приложений (анимированный)
        self.app_stack = QStackedWidget()
        self.app_lists = {}

        media_apps = [("YouTube", "▶️"), ("Яндекс Музыка", "🎵"), ("Spotify", "💿"), ("Кинопоиск", "🎬"), ("IPTV", "📺")]
        game_apps = [("Эмуляторы", "🎮"), ("Файлы", "📁")]
        system_apps = [("Настройки", "⚙️"), ("Терминал", "💻"), ("Магазин", "🛒"), ("Питание", "⏻")]

        for cat_name, apps in [("Медиа", media_apps), ("Игры", game_apps), ("Система", system_apps)]:
            w = QWidget()
            v = QVBoxLayout(w)
            for aname, aicon in apps:
                abtn = AppButton(aname, aicon)
                abtn.clicked.connect(lambda c, n=aname: self.launch_app(n))
                v.addWidget(abtn)
            v.addStretch()
            self.app_stack.addWidget(w)
            self.app_lists[cat_name] = w

        layout.addWidget(self.app_stack)
        layout.addStretch()

        self.current_cat = 0
        self.select_category("Медиа")

        # Анимация волны / свечения
        self.anim_timer = QTimer(self)
        self.anim_timer.timeout.connect(self.animate_glow)
        self.anim_timer.start(50)
        self.glow_phase = 0

        self.info_timer = QTimer(self)
        self.info_timer.timeout.connect(self.update_info)
        self.info_timer.start(2000)
        self.prev_net = psutil.net_io_counters()
        self.update_info()

    def select_category(self, name):
        for i, (cname, _) in enumerate(self.categories):
            if cname == name:
                self.current_cat = i
                self.app_stack.setCurrentIndex(i)
                # Анимация появления
                effect = QGraphicsOpacityEffect(self.app_stack)
                self.app_stack.setGraphicsEffect(effect)
                anim = QPropertyAnimation(effect, b"opacity")
                anim.setDuration(300)
                anim.setStartValue(0.0)
                anim.setEndValue(1.0)
                anim.setEasingCurve(QEasingCurve.Type.OutCubic)
                anim.start()
                break

    def animate_glow(self):
        self.glow_phase = (self.glow_phase + 2) % 360
        # Простое пульсирующее свечение на фокусе
        focused = self.focusWidget()
        if isinstance(focused, (CategoryButton, AppButton)):
            # можно добавить динамический border цвет
            pass

    def update_info(self):
        clock = datetime.now().strftime("%H:%M")
        try:
            bat = psutil.sensors_battery()
            bat_txt = f"{int(bat.percent)}%" if bat else "AC"
        except:
            bat_txt = "--"
        try:
            curr = psutil.net_io_counters()
            delta = (curr.bytes_recv + curr.bytes_sent) - (self.prev_net.bytes_recv + self.prev_net.bytes_sent)
            mbps = (delta * 8) / (2 * 1_000_000)
            net_txt = f"{mbps:.1f}"
            self.prev_net = curr
        except:
            net_txt = "--"
        self.topbar.setText(f"DebTv  |  {clock}  |  🔋 {bat_txt}  |  🌐 {net_txt} Мбит/с")

    def launch_app(self, name):
        self.hide()
        if name == "YouTube":
            subprocess.Popen([sys.executable, "/opt/DebTv/clients/youtube.py"])
        elif name == "Эмуляторы":
            subprocess.Popen(["retroarch"])
        elif name == "Настройки":
            from settings import SettingsDialog
            dlg = SettingsDialog()
            dlg.exec()
        # ... другие запуски аналогично
        else:
            # фоллбэк на старые
            subprocess.Popen(["chromium", "--kiosk", "https://example.com"])
        self.show()

    def keyPressEvent(self, event):
        if event.key() in (Qt.Key.Key_Escape, Qt.Key.Key_F4):
            event.accept()
            return
        # Навигация стрелками между категориями
        if event.key() == Qt.Key.Key_Left:
            self.current_cat = (self.current_cat - 1) % len(self.categories)
            self.select_category(self.categories[self.current_cat][0])
            self.cat_buttons[self.current_cat].setFocus()
        elif event.key() == Qt.Key.Key_Right:
            self.current_cat = (self.current_cat + 1) % len(self.categories)
            self.select_category(self.categories[self.current_cat][0])
            self.cat_buttons[self.current_cat].setFocus()
        super().keyPressEvent(event)

if __name__ == "__main__":
    app = QApplication(sys.argv)
    shell = XMBShell()
    sys.exit(app.exec())
