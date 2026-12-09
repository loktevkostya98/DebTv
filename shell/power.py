#!/usr/bin/env python3
"""Меню питания. systemctl через sudo, правило ставит install.sh."""

import subprocess

from PyQt6.QtCore import Qt
from PyQt6.QtWidgets import QDialog, QLabel, QPushButton, QVBoxLayout


class PowerMenu(QDialog):
    def __init__(self, parent=None):
        super().__init__(parent)
        self.setWindowTitle("Питание")
        self.setWindowFlags(Qt.WindowType.FramelessWindowHint | Qt.WindowType.WindowStaysOnTopHint)
        self.showFullScreen()

        lay = QVBoxLayout(self)
        lay.setAlignment(Qt.AlignmentFlag.AlignCenter)
        lay.setSpacing(25)

        title = QLabel("Питание")
        title.setObjectName("accent")
        title.setAlignment(Qt.AlignmentFlag.AlignCenter)
        lay.addWidget(title)

        buttons = [
            ("Перезагрузка", ["sudo", "-n", "systemctl", "reboot"]),
            ("Выключение", ["sudo", "-n", "systemctl", "poweroff"]),
            ("Сон", ["sudo", "-n", "systemctl", "suspend"]),
            ("Отмена", None),
        ]

        for text, cmd in buttons:
            btn = QPushButton(text)
            btn.setFixedSize(420, 90)
            if cmd:
                btn.clicked.connect(lambda _=False, cmd=cmd: subprocess.Popen(cmd))
            else:
                btn.clicked.connect(self.close)
            lay.addWidget(btn)

    def keyPressEvent(self, event):
        if event.key() in (Qt.Key.Key_Escape, Qt.Key.Key_Backspace):
            self.close()
