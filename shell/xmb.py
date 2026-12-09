#!/usr/bin/env python3
"""DebTv XMB. Категории: Фильмы, Музыка, ТВ, Игры, Система."""

import glob
import os
import shutil
import struct
import subprocess
import sys
import time

import psutil
from PyQt6.QtCore import Qt, QTimer
from PyQt6.QtGui import QFont
from PyQt6.QtWidgets import (
    QApplication, QFrame, QHBoxLayout, QLabel, QMainWindow,
    QScrollArea, QVBoxLayout, QWidget,
)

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


class ItemButton(QFrame):
    def __init__(self, item, launch, parent=None):
        super().__init__(parent)
        self.item = item
        self._launch = launch
        self.setFixedSize(420, 64)
        self.setFocusPolicy(Qt.FocusPolicy.StrongFocus)
        self._paint(False)
        lay = QHBoxLayout(self)
        icon = QLabel(item["icon"])
        icon.setFont(QFont("Arial", 14, QFont.Weight.Bold))
        icon.setStyleSheet("color:#00ffff; background:transparent;")
        icon.setFixedWidth(48)
        name = QLabel(item["name"])
        name.setFont(QFont("Arial", 18, QFont.Weight.Bold))
        name.setStyleSheet("color:white; background:transparent;")
        lay.addWidget(icon)
        lay.addWidget(name)

    def _paint(self, focused):
        border = "#00ffff" if focused else "#1d4e89"
        bg = "#16324f" if focused else "#10182a"
        self.setStyleSheet(
            f"background:{bg}; border:3px solid {border}; border-radius:12px;"
        )

    def focusInEvent(self, event):
        self._paint(True)
        super().focusInEvent(event)

    def focusOutEvent(self, event):
        self._paint(False)
        super().focusOutEvent(event)

    def mousePressEvent(self, event):
        self._launch(self.item)

    def keyPressEvent(self, event):
        if event.key() in (Qt.Key.Key_Return, Qt.Key.Key_Enter):
            self._launch(self.item)
            return
        win = self.window()
        if event.key() in NAV_KEYS and hasattr(win, "handle_nav"):
            win.handle_nav(event)
            return
        super().keyPressEvent(event)


class DebTvXMB(QMainWindow):
    def __init__(self):
        super().__init__()
        self.setWindowTitle("DebTv")
        self.setWindowFlags(Qt.WindowType.FramelessWindowHint | Qt.WindowType.WindowStaysOnTopHint)
        self.showFullScreen()
        self.cat_index = 0
        self.buttons = []
        self.pad = PadReader()
        self._pad_until = 0.0
        self.categories = build_categories()

        central = QWidget()
        self.setCentralWidget(central)
        self.root = QVBoxLayout(central)
        self.root.setContentsMargins(36, 16, 36, 16)

        who = os.environ.get("DEBTV_PROFILE_NAME", "Гость")
        self.top = QLabel(who)
        self.top.setFont(QFont("Arial", 16, QFont.Weight.Bold))
        self.top.setStyleSheet("color:#00ffff; background:transparent;")
        self.root.addWidget(self.top)

        self.cat_row = QHBoxLayout()
        self.cat_row.setSpacing(18)
        self.cat_labels = []
        for cat in self.categories:
            lbl = QLabel(cat["title"])
            lbl.setFont(QFont("Arial", 20, QFont.Weight.Bold))
            lbl.setAlignment(Qt.AlignmentFlag.AlignCenter)
            self.cat_row.addWidget(lbl)
            self.cat_labels.append(lbl)
        self.root.addLayout(self.cat_row)

        self.items_host = QWidget()
        self.items_host.setStyleSheet("background: transparent;")
        self.items_col = QVBoxLayout(self.items_host)
        self.items_col.setSpacing(8)
        self.items_col.setAlignment(Qt.AlignmentFlag.AlignTop)
        scroll = QScrollArea()
        scroll.setWidgetResizable(True)
        scroll.setFrameShape(QFrame.Shape.NoFrame)
        scroll.setWidget(self.items_host)
        self.root.addWidget(scroll, 1)

        self.show_category(0)
        timer = QTimer(self)
        timer.timeout.connect(self.tick)
        timer.start(1500)
        self.tick()
        pad_timer = QTimer(self)
        pad_timer.timeout.connect(self.poll_pad)
        pad_timer.start(40)

    def tick(self):
        who = os.environ.get("DEBTV_PROFILE_NAME", "Гость")
        try:
            bat = psutil.sensors_battery()
            power = f"{int(bat.percent)}%" if bat else "сеть"
        except Exception:
            power = "--"
        line = f"{who}    {time.strftime('%H:%M')}    батарея {power}    F12 питание"
        job = status_text()
        if job.startswith("идёт"):
            line += "    " + job
        self.top.setText(line)

    def show_category(self, index):
        self.cat_index = index % len(self.categories)
        for i, lbl in enumerate(self.cat_labels):
            if i == self.cat_index:
                lbl.setStyleSheet("color:#00ffff; border-bottom:4px solid #00ffff; padding:6px;")
            else:
                lbl.setStyleSheet("color:#8d93a8; padding:6px;")
        while self.items_col.count():
            item = self.items_col.takeAt(0)
            if item.widget():
                item.widget().deleteLater()
        self.buttons = []
        for entry in self.categories[self.cat_index]["items"]:
            btn = ItemButton(entry, self.launch)
            self.items_col.addWidget(btn)
            self.buttons.append(btn)
        self.items_col.addStretch()
        if self.buttons:
            self.buttons[0].setFocus()

    def _move(self, delta):
        if not self.buttons:
            return
        focused = self.focusWidget()
        try:
            idx = self.buttons.index(focused)
        except ValueError:
            idx = 0
        nxt = max(0, min(len(self.buttons) - 1, idx + delta))
        self.buttons[nxt].setFocus()

    def _activate(self):
        focused = self.focusWidget()
        if isinstance(focused, ItemButton):
            self.launch(focused.item)

    def poll_pad(self):
        now = time.monotonic()
        for etype, number, value in self.pad.poll():
            if etype == 1 and value == 1 and number == 0:
                self._activate()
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
        if kind == "web":
            open_web(item["url"], drm=item.get("drm", False))
            return
        if kind == "py":
            subprocess.Popen([sys.executable, item["path"]], env=os.environ.copy())
            return
        if kind == "bin":
            exe = item["cmd"][0]
            if shutil.which(exe):
                subprocess.Popen(item["cmd"])
                return
            fallback = item.get("fallback")
            if fallback:
                self.launch(fallback)
                return
            apt = item.get("apt")
            if apt:
                start_job("apt", apt)
            return
        if kind == "flatpak":
            if shutil.which("flatpak") and _flatpak_installed(item["app"]):
                subprocess.Popen(["flatpak", "run", item["app"]])
                return
            fallback = item.get("fallback")
            if fallback:
                self.launch(fallback)
            return
        if kind == "dialog":
            dialog = item["dialog"]
            if dialog == "settings":
                SettingsDialog(self).exec()
            elif dialog == "store":
                StoreDialog(self).exec()
            elif dialog == "power":
                PowerMenu(self).exec()
            elif dialog == "account":
                os.execv(sys.executable, [sys.executable, "/opt/DebTv/shell/xmb.py"])
            elif dialog == "shortcut":
                self.add_shortcut()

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
        focused = self.focusWidget()
        if not isinstance(focused, ItemButton):
            return
        sid = focused.item.get("shortcut_id")
        if not sid:
            return
        delete_shortcut(sid)
        self.categories = build_categories()
        self.show_category(self.cat_index)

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
