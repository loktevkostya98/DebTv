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
    QBrush, QColor, QFont, QLinearGradient, QPainter, QPainterPath, QPen,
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
from store import StoreDialog  # noqa: E402
from theme import boot  # noqa: E402
from web import browser_command  # noqa: E402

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
        try:
            self._background(painter)
            self._status(painter)
            self._categories(painter)
            self._items(painter)
        except Exception as exc:
            painter.setPen(QColor("#ff5566"))
            painter.setFont(QFont("DejaVu Sans", 18))
            painter.drawText(40, 80, "Ошибка отрисовки: " + str(exc)[:180])
        painter.end()

    def _background(self, painter):
        width, height = self.width(), self.height()
        gradient = QLinearGradient(0, 0, 0, height)
        gradient.setColorAt(0, QColor("#02030a"))
        gradient.setColorAt(0.5, QColor("#071428"))
        gradient.setColorAt(1, QColor("#120818"))
        painter.fillRect(self.rect(), QBrush(gradient))
        accent = QColor(self.shell.color())
        spacing, anchor, _y, _pitch, _item = self._layout()
        column_x = anchor + (self.shell.cat_index - self.anim_cat) * spacing
        glow = QLinearGradient(column_x, 0, column_x, height)
        soft = QColor(accent)
        soft.setAlpha(80)
        glow.setColorAt(0, QColor(0, 0, 0, 0))
        glow.setColorAt(0.5, soft)
        glow.setColorAt(1, QColor(0, 0, 0, 0))
        painter.fillRect(QRectF(column_x - 100, 0, 200, height), QBrush(glow))
        for band in range(6):
            path = QPainterPath()
            base = height * (0.18 + band * 0.13)
            path.moveTo(-40, height + 30)
            path.lineTo(-40, base)
            x = -40
            while x <= width + 40:
                wave = math.sin(x * 0.0032 + self.phase * 0.65 + band * 0.85) * (78 + band * 14)
                wave += math.sin(x * 0.0105 - self.phase * 1.25 + band) * 24
                path.lineTo(x, base + wave)
                x += 32
            path.lineTo(width + 40, height + 30)
            path.closeSubpath()
            fill = QColor(accent)
            fill.setAlpha(14 + band * 8)
            painter.fillPath(path, fill)

    def _status(self, painter):
        painter.setPen(QColor("#8d93a8"))
        painter.setFont(QFont("DejaVu Sans", 12))
        painter.drawText(28, 36, self.shell.status_left)
        painter.drawText(self.width() - 360, 36, self.shell.status_right)

    def _shape_for(self, cat_id):
        return {"films": "film", "music": "note", "tv": "tv", "games": "pad"}.get(cat_id, "gear")

    def _stroke(self, painter, color, width, alpha):
        pen_color = QColor(color)
        pen_color.setAlpha(alpha)
        painter.setPen(QPen(
            pen_color, width, Qt.PenStyle.SolidLine,
            Qt.PenCapStyle.RoundCap, Qt.PenJoinStyle.RoundJoin,
        ))
        painter.setBrush(Qt.BrushStyle.NoBrush)

    def _shape(self, painter, shape, x, y, s):
        if shape == "film":
            painter.drawRoundedRect(QRectF(x - s, y - s * 0.72, s * 2, s * 1.44), 4, 4)
            painter.drawLine(QPointF(x - s * 0.45, y - s * 0.72), QPointF(x - s * 0.45, y + s * 0.72))
            painter.drawLine(QPointF(x + s * 0.45, y - s * 0.72), QPointF(x + s * 0.45, y + s * 0.72))
        elif shape == "note":
            painter.drawLine(QPointF(x + s * 0.42, y - s), QPointF(x + s * 0.42, y + s * 0.2))
            painter.drawLine(QPointF(x + s * 0.42, y - s), QPointF(x - s * 0.2, y - s * 0.5))
            painter.drawEllipse(QPointF(x - s * 0.05, y + s * 0.4), s * 0.42, s * 0.28)
        elif shape == "tv":
            painter.drawRoundedRect(QRectF(x - s, y - s * 0.72, s * 2, s * 1.2), 4, 4)
            painter.drawLine(QPointF(x - s * 0.35, y + s * 0.55), QPointF(x, y + s))
            painter.drawLine(QPointF(x + s * 0.35, y + s * 0.55), QPointF(x, y + s))
        elif shape == "pad":
            painter.drawRoundedRect(QRectF(x - s, y - s * 0.55, s * 2, s * 1.1), s * 0.45, s * 0.45)
            painter.drawLine(QPointF(x - s * 0.5, y), QPointF(x - s * 0.05, y))
            painter.drawLine(QPointF(x - s * 0.28, y - s * 0.22), QPointF(x - s * 0.28, y + s * 0.22))
            painter.drawEllipse(QPointF(x + s * 0.35, y - s * 0.12), s * 0.09, s * 0.09)
            painter.drawEllipse(QPointF(x + s * 0.55, y + s * 0.14), s * 0.09, s * 0.09)
        else:
            painter.drawEllipse(QPointF(x, y), s * 0.7, s * 0.7)
            painter.drawEllipse(QPointF(x, y), s * 0.25, s * 0.25)

    def _icon(self, painter, shape, x, y, size, color, bright):
        self._stroke(painter, color, 8 if bright else 5, 180 if bright else 90)
        self._shape(painter, shape, x, y, size)
        self._stroke(painter, "#f4ffff" if bright else color, 2.3, 255)
        self._shape(painter, shape, x, y, size)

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
            self._icon(painter, self._shape_for(cat["id"]), x, y, 26 if active else 20, color, active)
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
            self._icon(painter, self._shape_for(shell.categories[shell.cat_index]["id"]), x, y, 18 if active else 13, color, active)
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
                self._spawn(browser_command(item["url"], drm=item.get("drm", False), tablet=item.get("tablet", False)))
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
    try:
        pick_profile()
        app.shell = DebTvXMB()
        app.shell.showFullScreen()
        QTimer.singleShot(8000, lambda: start_job("upgrade"))
    except Exception:
        import traceback
        from PyQt6.QtWidgets import QLabel
        label = QLabel(traceback.format_exc())
        label.setWordWrap(True)
        label.setStyleSheet("background:#140810; color:#ff6677; font-size:18px; padding:24px;")
        label.showFullScreen()
        app.crash = label
        Path = __import__("pathlib").Path
        log = Path.home() / ".config" / "debtv" / "shell.log"
        log.parent.mkdir(parents=True, exist_ok=True)
        log.write_text(traceback.format_exc(), encoding="utf-8")
    sys.exit(app.exec())


if __name__ == "__main__":
    main()
