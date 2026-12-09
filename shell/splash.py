#!/usr/bin/env python3
"""Заставка сессии. Тот же тёмный экран, что и при включении."""

import math

from PyQt6.QtCore import Qt, QTimer
from PyQt6.QtGui import QColor, QFont, QLinearGradient, QPainter, QPen
from PyQt6.QtWidgets import QWidget


class SplashScreen(QWidget):
    def __init__(self):
        super().__init__()
        self.setWindowFlags(Qt.WindowType.FramelessWindowHint | Qt.WindowType.WindowStaysOnTopHint)
        self.setObjectName("splash")
        self.phase = 0.0
        self.showFullScreen()
        self.timer = QTimer(self)
        self.timer.timeout.connect(self._tick)
        self.timer.start(16)

    def _tick(self):
        self.phase += 0.04
        self.update()

    def paintEvent(self, _event):
        painter = QPainter(self)
        painter.setRenderHint(QPainter.RenderHint.Antialiasing)
        width, height = self.width(), self.height()
        gradient = QLinearGradient(0, 0, 0, height)
        gradient.setColorAt(0, QColor("#02030a"))
        gradient.setColorAt(0.55, QColor("#071428"))
        gradient.setColorAt(1, QColor("#140821"))
        painter.fillRect(self.rect(), gradient)
        accent = QColor("#00ffff")
        for band in range(4):
            path_pen = QColor(accent)
            path_pen.setAlpha(40 + band * 18)
            painter.setPen(QPen(path_pen, 3))
            last = None
            base = height * (0.58 + band * 0.07)
            for x in range(0, width + 16, 16):
                y = base + math.sin(x * 0.01 + self.phase + band) * (16 + band * 6)
                if last:
                    painter.drawLine(last[0], int(last[1]), x, int(y))
                last = (x, y)
        painter.setPen(QColor("#00ffff"))
        painter.setFont(QFont("DejaVu Sans", 64, QFont.Weight.Bold))
        painter.drawText(self.rect().adjusted(0, -40, 0, 0), Qt.AlignmentFlag.AlignCenter, "DebTv")
        painter.setPen(QColor("#8d93a8"))
        painter.setFont(QFont("DejaVu Sans", 16))
        painter.drawText(self.rect().adjusted(0, 90, 0, 0), Qt.AlignmentFlag.AlignCenter, "загрузка")
        bar_w = min(420, width // 3)
        x0 = (width - bar_w) // 2
        y0 = height // 2 + 130
        painter.setPen(Qt.PenStyle.NoPen)
        painter.setBrush(QColor(0, 255, 255, 40))
        painter.drawRoundedRect(x0, y0, bar_w, 8, 4, 4)
        fill = int(bar_w * (0.25 + 0.25 * math.sin(self.phase)))
        painter.setBrush(QColor("#00ffff"))
        painter.drawRoundedRect(x0, y0, max(12, fill), 8, 4, 4)
        painter.end()
