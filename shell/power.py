#!/usr/bin/env python3
"""
DebTv Power Menu — выключение / перезагрузка / сон в стиле XMB.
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
        self.showFullScreen()
        self.setStyleSheet("background: rgba(5, 5, 20, 240); color: white;")

        lay = QVBoxLayout(self)
        lay.setAlignment(Qt.AlignmentFlag.AlignCenter)
        lay.setSpacing(25)

        title = QLabel("Питание")
        title.setFont(QFont("Arial", 40, QFont.Weight.Bold))
        title.setStyleSheet("color: #00ffff;")
        title.setAlignment(Qt.AlignmentFlag.AlignCenter)
        lay.addWidget(title)

        buttons = [
            ("Перезагрузка", ["systemctl", "reboot"]),
            ("Выключение", ["systemctl", "poweroff"]),
            ("Сон", ["systemctl", "suspend"]),
            ("Отмена", None),
        ]

        for text, cmd in buttons:
            btn = QPushButton(text)
            btn.setFixedSize(420, 90)
            btn.setFont(QFont("Arial", 22, QFont.Weight.Bold))
            btn.setStyleSheet("""
                QPushButton {
                    background: #1a1a40;
                    border: 3px solid #00aaff;
                    border-radius: 14px;
                    color: white;
                }
                QPushButton:hover, QPushButton:focus {
                    background: #00ffff;
                    color: black;
                    border: 3px solid white;
                }
            """)
            if cmd:
                btn.clicked.connect(lambda c, cmd=cmd: subprocess.Popen(cmd))
            else:
                btn.clicked.connect(self.close)
            lay.addWidget(btn)

    def keyPressEvent(self, event):
        if event.key() in (Qt.Key.Key_Escape, Qt.Key.Key_Backspace):
            self.close()
