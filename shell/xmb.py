#!/usr/bin/env python3
"""DebTv XMB. Горизонтальные разделы, колонка пунктов, волна на фоне."""

import glob
import math
import os
import shutil
import struct
import subprocess
import sys
import time

import psutil
from PyQt6.QtCore import Qt, QTimer, QRectF, QPointF, QProcess
from PyQt6.QtGui import (
    QColor, QFont, QLinearGradient, QPainter, QPainterPath, QPen, QRadialGradient,
)
from PyQt6.QtWidgets import QApplication, QMainWindow, QWidget

sys.path.insert(0, "/opt/DebTv/clients")
sys.path.insert(0, "/opt/DebTv/shell")

from accounts import pick_profile  # noqa: E402
from jobs import start_job, status_text  # noqa: E402
from power import PowerMenu  # noqa: E402
from settings import SettingsDialog  # noqa: E402
from shortcut_dialog import ShortcutDialog  # noqa: E402
from shortcuts import build_categories, delete as delete_shortcut  # noqa: E402
from splash import SplashScreen  # noqa: E402
from store import StoreDialog  # noqa: E402
from theme import boot  # noqa: E402
from web import open_web  # noqa: E402

NAV_KEYS = {
    Qt.Key.Key_Left, Qt.Key.Key_Right, Qt.Key.Key_Up, Qt.Key.Key_Down,
    Qt.Key.Key_F12, Qt.Key.Key_Escape, Qt.Key.Key_F4,
}

CAT_COLOR = {
    "films": "#ff6a4a",
    "music": "#ffcc33",
    "tv": "#3ec6ff",
    "games": "#7dff9a",
    "system": "#c9a6ff",
}


class PadReader:
    """Джойстик Linux /dev/input/js*: крестовина и кнопка A."""

    def __init__(self):
        self.fd = None
        self.next_try = 0.0

    def poll(self):
        now = time.monotonic()
        if self.fd is None:
            if now < self.next_try:
                return []
            self.next_try = now + 2
            for path in sorted(glob.glob("/dev/input/js*")):
                try:
                    self.fd = os.open(path, os.O_RDONLY | os.O_NONBLOCK)
                    break
                except OSError:
                    continue
            if self.fd is None:
                return []
        out = []
        try:
            while True:
                try:
                    data = os.read(self.fd, 8)
                except BlockingIOError:
                    break
                if len(data) < 8:
                    break
                _t, value, etype, number = struct.unpack("IhBB", data)
                if etype & 0x80:
                    continue
                out.append((etype, number, value))
        except OSError:
            try:
                os.close(self.fd)
            except OSError:
                pass
            self.fd = None
        return out


def _lerp(a, b, t):
    return a + (b - a) * t


class XMBView(QWidget):
    def __init__(self, shell):
        super().__init__(shell)
        self.shell = shell
        self.hits = []
        self.phase = 0.0
        self.anim_cat = 0.0
        self.anim_item = 0.0

    def paintEvent(self, _event):
        painter = QPainter(self)
        painter.setRenderHint(QPainter.RenderHint.Antialiasing)
        self._background(painter)
        self._status(painter)
        self._categories(painter)
        self._items(painter)
        painter.end()

    def _background(self, painter):
        width, height = self.width(), self.height()
        gradient = QLinearGradient(0, 0, width, height)
        gradient.setColorAt(0, QColor("#05060f"))
        gradient.setColorAt(0.45, QColor("#0c0820"))
        gradient.setColorAt(1, QColor("#140821"))
        painter.fillRect(self.rect(), gradient)
        color = QColor(self.shell.color())
        for band in range(3):
            path = QPainterPath()
            base = height * (0.82 + band * 0.06)
            path.moveTo(0, base)
            for x in range(0, width + 20, 20):
                y = base + math.sin(x * 0.012 + self.phase + band * 0.7) * (10 + band * 4)
                path.lineTo(x, y)
            stroke = QColor(color)
            stroke.setAlpha(36 - band * 8)
            painter.setPen(QPen(stroke, 2))
            painter.setBrush(Qt.BrushStyle.NoBrush)
            painter.drawPath(path)

    def _status(self, painter):
        painter.setPen(QColor("#8d93a8"))
        painter.setFont(QFont("DejaVu Sans", 12))
        painter.drawText(28, 36, self.shell.status_left)
        painter.drawText(self.width() - 360, 36, self.shell.status_right)

    def _orb(self, painter, x, y, radius, color, text, bright):
        glow = QRadialGradient(x, y, radius * 1.8)
        c = QColor(color)
        c.setAlpha(90 if bright else 30)
        glow.setColorAt(0, c)
        glow.setColorAt(1, QColor(0, 0, 0, 0))
        painter.setPen(Qt.PenStyle.NoPen)
        painter.setBrush(glow)
        painter.drawEllipse(QPointF(x, y), radius * 1.7, radius * 1.7)
        body = QRadialGradient(x - radius * 0.3, y - radius * 0.35, radius * 1.4)
        body.setColorAt(0, QColor("#ffffff"))
        body.setColorAt(0.25, QColor(color).lighter(130))
        body.setColorAt(1, QColor(color).darker(160))
        painter.setBrush(body)
        painter.setPen(QPen(QColor("#ffffff") if bright else QColor(color), 2))
        painter.drawEllipse(QPointF(x, y), radius, radius)
        painter.setPen(QColor("#05060f") if bright else QColor("#ffffff"))
        painter.setFont(QFont("DejaVu Sans", max(8, int(radius * 0.36)), QFont.Weight.Bold))
        painter.drawText(QRectF(x - radius, y - radius, radius * 2, radius * 2), Qt.AlignmentFlag.AlignCenter, text[:2])

    def _layout(self):
        width, height = max(self.width(), 640), max(self.height(), 480)
        spacing = min(150, max(108, (width - 220) / 4))
        anchor = max(170, min(width * 0.30, width * 0.5))
        cat_y = max(100, int(height * 0.16))
        pitch = min(72, max(54, (height - cat_y - 150) / 7))
        item_y = cat_y + 108
        return spacing, anchor, cat_y, pitch, item_y

    def _categories(self, painter):
        shell = self.shell
        spacing, anchor, y, _pitch, _item_y = self._layout()
        self.hits = []
        for index, cat in enumerate(shell.categories):
            x = anchor + (index - self.anim_cat) * spacing
            if x < -40 or x > self.width() + 40:
                continue
            active = index == shell.cat_index
            color = CAT_COLOR.get(cat["id"], "#00ffff")
            self._orb(painter, x, y, 32 if active else 24, color, cat["title"][:1], active)
            if 90 < x < self.width() - 90:
                painter.setPen(QColor("#ffffff") if active else QColor("#8d93a8"))
                painter.setFont(QFont("DejaVu Sans", 15 if active else 12, QFont.Weight.Bold))
                painter.drawText(QRectF(x - 70, y + 40, 140, 26), Qt.AlignmentFlag.AlignCenter, cat["title"])
            self.hits.append((QRectF(x - 36, y - 36, 72, 100), "cat", index))

    def _items(self, painter):
        shell = self.shell
        items = shell.categories[shell.cat_index]["items"]
        spacing, anchor, _cat_y, pitch, anchor_y = self._layout()
        x = anchor + (shell.cat_index - self.anim_cat) * spacing
        if not items:
            painter.setPen(QColor("#8d93a8"))
            painter.setFont(QFont("DejaVu Sans", 16))
            painter.drawText(int(x) - 20, int(anchor_y), "Пусто")
            return
        color = shell.color()
        for index, item in enumerate(items):
            y = anchor_y + (index - self.anim_item) * pitch
            if y < _cat_y + 70 or y > self.height() - 16:
                continue
            active = index == shell.item_index
            radius = 26 if active else 18
            self._orb(painter, x, y, radius, color, item.get("icon", "•"), active)
            painter.setPen(QColor("#ffffff") if active else QColor("#c5c8d4"))
            painter.setFont(QFont("DejaVu Sans", 20 if active else 15, QFont.Weight.Bold))
            painter.drawText(
                QRectF(x + 44, y - 16, self.width() - x - 60, 32),
                Qt.AlignmentFlag.AlignVCenter | Qt.AlignmentFlag.AlignLeft,
                item["name"],
            )
            self.hits.append((QRectF(x - 34, y - 30, self.width() - x, pitch - 4), "item", index))

    def mousePressEvent(self, event):
        point = event.position()
        for rect, kind, index in self.hits:
            if rect.contains(point):
                if kind == "cat":
                    self.shell.show_category(index)
                else:
                    self.shell.item_index = index
                    self.shell.activate()
                return


class DebTvXMB(QMainWindow):
    def __init__(self):
        super().__init__()
        self.setWindowTitle("DebTv")
        self.setWindowFlags(Qt.WindowType.FramelessWindowHint)
        self.showFullScreen()
        self.cat_index = 0
        self.item_index = 0
        self.pad = PadReader()
        self._pad_until = 0.0
        self.categories = build_categories()
        self.status_left = ""
        self.status_right = ""
        self.view = XMBView(self)
        self.setCentralWidget(self.view)
        clock = QTimer(self)
        clock.timeout.connect(self.tick)
        clock.start(1000)
        self.tick()
        anim = QTimer(self)
        anim.timeout.connect(self.animate)
        anim.start(16)
        pad_timer = QTimer(self)
        pad_timer.timeout.connect(self.poll_pad)
        pad_timer.start(40)
        self.setFocus()

    def color(self):
        cat = self.categories[self.cat_index]
        return CAT_COLOR.get(cat["id"], "#00ffff")

    def tick(self):
        who = os.environ.get("DEBTV_PROFILE_NAME", "Гость")
        try:
            bat = psutil.sensors_battery()
            power = f"{int(bat.percent)}%" if bat else "сеть"
        except Exception:
            power = "сеть"
        job = status_text()
        self.status_left = who
        self.status_right = time.strftime("%H:%M") + "   " + power
        if job.startswith("идёт"):
            self.status_right += "   " + job
        self.view.update()

    def animate(self):
        view = self.view
        view.phase += 0.035
        view.anim_cat = _lerp(view.anim_cat, self.cat_index, 0.18)
        view.anim_item = _lerp(view.anim_item, self.item_index, 0.22)
        view.update()

    def show_category(self, index):
        self.cat_index = index % len(self.categories)
        self.item_index = 0
        self.view.update()

    def _move(self, delta):
        items = self.categories[self.cat_index]["items"]
        if not items:
            return
        self.item_index = max(0, min(len(items) - 1, self.item_index + delta))

    def activate(self):
        items = self.categories[self.cat_index]["items"]
        if 0 <= self.item_index < len(items):
            self.launch(items[self.item_index])

    def poll_pad(self):
        now = time.monotonic()
        for etype, number, value in self.pad.poll():
            if etype == 1 and value == 1 and number == 0:
                self.activate()
                continue
            if etype == 1 and value == 1 and number == 7:
                PowerMenu(self).exec()
                continue
            dx = dy = 0
            if etype == 1 and value == 1:
                dx, dy = {11: (0, -1), 12: (0, 1), 13: (-1, 0), 14: (1, 0)}.get(number, (0, 0))
            elif etype == 2 and number in (0, 1, 6, 7) and abs(value) > 20000:
                if number in (0, 6):
                    dx = 1 if value > 0 else -1
                else:
                    dy = 1 if value > 0 else -1
            if not dx and not dy:
                continue
            if now < self._pad_until:
                continue
            self._pad_until = now + 0.22
            if dx:
                self.show_category(self.cat_index + dx)
            if dy:
                self._move(dy)

    def launch(self, item):
        kind = item["kind"]
        try:
            if kind == "web":
                open_web(item["url"], drm=item.get("drm", False))
                self.lower()
                return
            if kind == "py":
                self._spawn([sys.executable, item["path"]])
                return
            if kind == "bin":
                exe = item["cmd"][0]
                if exe == "bash" and not shutil.which("xterm"):
                    self.status_left = "Нет xterm"
                    return
                if shutil.which(exe):
                    self._spawn(item["cmd"])
                    return
                fallback = item.get("fallback")
                if fallback:
                    self.launch(fallback)
                    return
                apt = item.get("apt")
                if apt:
                    start_job("apt", apt)
                    self.status_left = "Ставлю " + apt
                else:
                    self.status_left = "Не найдено: " + exe
                return
            if kind == "flatpak":
                if shutil.which("flatpak") and _flatpak_installed(item["app"]):
                    self._spawn(["flatpak", "run", item["app"]])
                    return
                fallback = item.get("fallback")
                if fallback:
                    self.launch(fallback)
                return
            if kind == "dialog":
                self._open_dialog(item["dialog"])
        except Exception as exc:
            self.status_left = "Ошибка: " + str(exc)[:60]
            self._show_again()

    def _spawn(self, args):
        child = getattr(self, "_child", None)
        if child is not None and child.state() != QProcess.ProcessState.NotRunning:
            child.kill()
        self.hide()
        proc = QProcess(self)
        proc.setProcessChannelMode(QProcess.ProcessChannelMode.ForwardedChannels)
        proc.finished.connect(self._show_again)
        proc.errorOccurred.connect(lambda *_: self._show_again())
        self._child = proc
        proc.start(args[0], args[1:])

    def _show_again(self, *_args):
        if not self.isVisible():
            self.showFullScreen()
        self.raise_()
        self.activateWindow()
        self.setFocus()

    def _open_dialog(self, name):
        if name == "settings":
            dialog = SettingsDialog(self)
        elif name == "store":
            dialog = StoreDialog(self)
        elif name == "power":
            dialog = PowerMenu(self)
        elif name == "account":
            os.execv(sys.executable, [sys.executable, "/opt/DebTv/shell/xmb.py"])
            return
        elif name == "shortcut":
            self.add_shortcut()
            return
        else:
            self.status_left = "Нет такого пункта"
            return
        dialog.setWindowModality(Qt.WindowModality.ApplicationModal)
        dialog.raise_()
        dialog.activateWindow()
        dialog.exec()
        self._show_again()

    def add_shortcut(self):
        dialog = ShortcutDialog(self)
        if not dialog.exec():
            return
        from shortcuts import add as add_shortcut
        created = add_shortcut(dialog.result["name"], dialog.result["url"], dialog.result["category"])
        self.categories = build_categories()
        for index, cat in enumerate(self.categories):
            if cat["id"] == created["category"]:
                self.show_category(index)
                return
        self.show_category(self.cat_index)

    def delete_focused_shortcut(self):
        items = self.categories[self.cat_index]["items"]
        if not (0 <= self.item_index < len(items)):
            return
        sid = items[self.item_index].get("shortcut_id")
        if not sid:
            return
        delete_shortcut(sid)
        self.categories = build_categories()
        self._move(0)

    def handle_nav(self, event):
        key = event.key()
        if key == Qt.Key.Key_Left:
            self.show_category(self.cat_index - 1)
            return
        if key == Qt.Key.Key_Right:
            self.show_category(self.cat_index + 1)
            return
        if key == Qt.Key.Key_Down:
            self._move(1)
            return
        if key == Qt.Key.Key_Up:
            self._move(-1)
            return
        if key == Qt.Key.Key_F12:
            PowerMenu(self).exec()
            return
        if key in (Qt.Key.Key_Escape, Qt.Key.Key_F4):
            event.accept()
            return
        if key == Qt.Key.Key_Delete:
            self.delete_focused_shortcut()

    def keyPressEvent(self, event):
        if event.key() in (Qt.Key.Key_Return, Qt.Key.Key_Enter):
            self.activate()
            return
        if event.key() in NAV_KEYS or event.key() in (Qt.Key.Key_Left, Qt.Key.Key_Right, Qt.Key.Key_Delete):
            self.handle_nav(event)
            return
        super().keyPressEvent(event)


def _flatpak_installed(app_id):
    try:
        out = subprocess.check_output(
            ["flatpak", "list", "--app", "--columns=application"], text=True,
        )
    except Exception:
        return False
    return app_id in out.split()


def main():
    app = QApplication(sys.argv)
    boot(app)
    splash = SplashScreen()
    splash.show()
    app.processEvents()

    def start():
        splash.close()
        pick_profile()
        app.shell = DebTvXMB()
        app.shell.show()
        QTimer.singleShot(8000, lambda: start_job("upgrade"))

    QTimer.singleShot(1600, start)
    sys.exit(app.exec())


if __name__ == "__main__":
    main()
