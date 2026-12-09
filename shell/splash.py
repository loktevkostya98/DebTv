#!/usr/bin/env python3
"""
DebTv Splash — экран загрузки как на PS3.
"""

from PyQt6.QtWidgets import QWidget, QLabel, QVBoxLayout
from PyQt6.QtCore import Qt, QTimer
from PyQt6.QtGui import QFont, QColor

class SplashScreen(QWidget):
    def __init__(self):
        super().__init__()
        self.setWindowFlags(Qt.WindowType.FramelessWindowHint | Qt.WindowType.WindowStaysOnTopHint)
        self.showFullScreen()
        self.setStyleSheet("""
            background: qlineargradient(x1:0, y1:0, x2:1, y2:1,
                stop:0 #020208, stop:0.5 #0a0820, stop:1 #150530);
        """)

        layout = QVBoxLayout(self)
        layout.setAlignment(Qt.AlignmentFlag.AlignCenter)

        logo = QLabel("DebTv")
        logo.setFont(QFont("Arial", 72, QFont.Weight.Bold))
        logo.setStyleSheet("color: #00ffff; background: transparent;")
        logo.setAlignment(Qt.AlignmentFlag.AlignCenter)

        sub = QLabel("Делаем из старых ноутов пиздатую телеку")
        sub.setFont(QFont("Arial", 18))
        sub.setStyleSheet("color: #aaaaaa; background: transparent;")
        sub.setAlignment(Qt.AlignmentFlag.AlignCenter)

        layout.addWidget(logo)
        layout.addWidget(sub)

        # Авто-закрытие через 3 сек
        QTimer.singleShot(3000, self.close)
