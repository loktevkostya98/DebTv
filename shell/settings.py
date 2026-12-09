#!/usr/bin/env python3
"""
DebTv Settings - меню настроек как в линуксах / macOS, но под ТВ.
Упор: сеть, изображение/границы, звук, геймпады, обновления.
"""

from PyQt6.QtWidgets import (
    QDialog, QVBoxLayout, QHBoxLayout, QListWidget, QStackedWidget,
    QLabel, QPushButton, QSlider, QComboBox, QCheckBox, QGroupBox, QFormLayout
)
from PyQt6.QtCore import Qt
from PyQt6.QtGui import QFont

class SettingsDialog(QDialog):
    def __init__(self, parent=None):
        super().__init__(parent)
        self.setWindowTitle("DebTv Настройки")
        self.setWindowFlags(Qt.WindowType.FramelessWindowHint | Qt.WindowType.WindowStaysOnTopHint)
        self.showFullScreen()
        self.setStyleSheet("background: #0a0a1a; color: white;")

        layout = QHBoxLayout(self)

        # Левое меню
        self.menu = QListWidget()
        self.menu.setFixedWidth(280)
        self.menu.setFont(QFont("Arial", 18))
        self.menu.setStyleSheet("""
            QListWidget {
                background: #1a1a2e;
                border-right: 2px solid #00ffff;
            }
            QListWidget::item {
                padding: 15px;
                border-bottom: 1px solid #333;
            }
            QListWidget::item:selected {
                background: #00ffff;
                color: black;
            }
        """)
        items = ["🌐 Сеть", "📺 Изображение", "🔊 Звук", "🎮 Геймпады", "🔄 Обновления", "⚙️ Система"]
        self.menu.addItems(items)
        self.menu.currentRowChanged.connect(self.change_page)

        # Страницы
        self.stack = QStackedWidget()
        self.stack.addWidget(self.network_page())
        self.stack.addWidget(self.display_page())
        self.stack.addWidget(self.sound_page())
        self.stack.addWidget(self.gamepad_page())
        self.stack.addWidget(self.update_page())
        self.stack.addWidget(self.system_page())

        layout.addWidget(self.menu)
        layout.addWidget(self.stack)

        self.menu.setCurrentRow(0)

    def network_page(self):
        w = QWidget()
        lay = QVBoxLayout(w)
        lay.addWidget(QLabel("Настройки сети (Wi-Fi / Ethernet)"))
        lay.addWidget(QLabel("TODO: nmcli / NetworkManager GUI интеграция"))
        btn = QPushButton("Открыть nm-connection-editor")
        btn.clicked.connect(lambda: os.system("nm-connection-editor &"))
        lay.addWidget(btn)
        lay.addStretch()
        return w

    def display_page(self):
        w = QWidget()
        lay = QFormLayout(w)
        lay.addRow("Разрешение:", QComboBox())
        lay.addRow("Коррекция границ (оверскан):", QSlider(Qt.Orientation.Horizontal))
        lay.addRow("Яркость:", QSlider(Qt.Orientation.Horizontal))
        lay.addWidget(QLabel("Упор на экран и границы — как в ТЗ"))
        return w

    def sound_page(self):
        w = QWidget()
        lay = QVBoxLayout(w)
        lay.addWidget(QLabel("Громкость и устройства вывода"))
        lay.addWidget(QSlider(Qt.Orientation.Horizontal))
        btn = QPushButton("Открыть pavucontrol")
        btn.clicked.connect(lambda: os.system("pavucontrol &"))
        lay.addWidget(btn)
        return w

    def gamepad_page(self):
        w = QWidget()
        lay = QVBoxLayout(w)
        lay.addWidget(QLabel("Настройка геймпадов: Xbox 360/One, PS3 (BT), PS4"))
        lay.addWidget(QLabel("TODO: joycond / xboxdrv / bluetoothctl интеграция"))
        chk = QCheckBox("Включить поддержку геймпадов в меню")
        chk.setChecked(True)
        lay.addWidget(chk)
        return w

    def update_page(self):
        w = QWidget()
        lay = QVBoxLayout(w)
        lay.addWidget(QLabel("Автообновление системы и приложений"))
        btn_check = QPushButton("Проверить обновления")
        btn_check.clicked.connect(lambda: os.system("apt update && apt list --upgradable"))
        lay.addWidget(btn_check)
        auto = QCheckBox("Автообновление в фоне (не трогаем используемые приложения)")
        auto.setChecked(True)
        lay.addWidget(auto)
        return w

    def system_page(self):
        w = QWidget()
        lay = QVBoxLayout(w)
        lay.addWidget(QLabel("Выключение / Перезагрузка / Аккаунты"))
        for text, cmd in [("Перезагрузка", "reboot"), ("Выключение", "poweroff")]:
            btn = QPushButton(text)
            btn.clicked.connect(lambda c=cmd: os.system(c))
            lay.addWidget(btn)
        return w

    def change_page(self, index):
        self.stack.setCurrentIndex(index)

    def keyPressEvent(self, event):
        if event.key() == Qt.Key.Key_Escape:
            self.close()
            return
        super().keyPressEvent(event)

import os
