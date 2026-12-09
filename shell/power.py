#!/usr/bin/env python3
"""
DebTv Power Menu - выключение, перезагрузка, выход в аккаунты.
"""

import subprocess
from PyQt6.QtWidgets import QDialog, QVBoxLayout, QPushButton, QLabel
from PyQt6.QtCore import Qt
from PyQt6.QtGui import QFont

class PowerMenu(QDialog):
    def __init__(self, parent=None):
        super().__init__(parent)
        self.setWindowTitle("Питание")
        self.setWindowFlags(Qt.WindowType.FramelessWindowHint | Qt.WindowType.WindowStaysOnTopHint)
        self.setStyleSheet("background: rgba(10,10,26,230); color: white;")
        self.resize(400, 300)

        lay = QVBoxLayout(self)
        title = QLabel("DebTv")
        title.setFont(QFont("Arial", 28, QFont.Weight.Bold))
        title.setStyleSheet("color: #00ffff;")
        title.setAlignment(Qt.AlignmentFlag.AlignCenter)
        lay.addWidget(title)

        for text, cmd in [
            ("Перезагрузка", "systemctl reboot"),
            ("Выключение", "systemctl poweroff"),
            ("Сон", "systemctl suspend"),
            ("Выход из аккаунта", "pkill -f main.py"),
        ]:
            btn = QPushButton(text)
            btn.setFont(QFont("Arial", 18))
            btn.setStyleSheet("padding: 15px; background: #1a1a2e; border: 2px solid #00ffff;")
            btn.clicked.connect(lambda c, cmd=cmd: subprocess.Popen(cmd.split()))
            lay.addWidget(btn)

    def keyPressEvent(self, event):
        if event.key() == Qt.Key.Key_Escape:
            self.close()
