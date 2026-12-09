#!/usr/bin/env python3
"""
DebTv Shell - кастомная оболочка для ТВ-приставки
Делаем из старых ноутов пиздатую телеку!
"""

import sys
from PyQt6.QtWidgets import QApplication, QMainWindow, QLabel, QVBoxLayout, QWidget
from PyQt6.QtCore import Qt
from PyQt6.QtGui import QFont, QPixmap

class DebTvShell(QMainWindow):
    def __init__(self):
        super().__init__()
        self.setWindowTitle("DebTv")
        self.setWindowFlags(Qt.WindowType.FramelessWindowHint | Qt.WindowType.WindowStaysOnTopHint)
        self.showFullScreen()
        
        central = QWidget()
        self.setCentralWidget(central)
        layout = QVBoxLayout(central)
        
        label = QLabel("DebTv - Пиздатая ТВ-приставка из старого ноута 🔥")
        label.setAlignment(Qt.AlignmentFlag.AlignCenter)
        label.setFont(QFont("Arial", 48, QFont.Weight.Bold))
        label.setStyleSheet("color: #00ffff; background: #0a0a1a;")
        layout.addWidget(label)
        
        # TODO: иконки приложений, навигация пультом, бар, настройки, магазин и т.д.
        
    def keyPressEvent(self, event):
        # Не закрываемся на Esc
        if event.key() == Qt.Key.Key_Escape:
            return
        super().keyPressEvent(event)

if __name__ == "__main__":
    app = QApplication(sys.argv)
    shell = DebTvShell()
    sys.exit(app.exec())
