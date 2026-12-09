#!/usr/bin/env python3
"""Онлайн ТВ. Поток m3u8 открывается в mpv, страница канала — в браузере."""

import os
import re
import shutil
import subprocess
import sys
import urllib.request
from pathlib import Path

from PyQt6.QtCore import Qt, QProcess
from PyQt6.QtWidgets import (
    QApplication, QHBoxLayout, QLabel, QLineEdit, QListWidget,
    QMainWindow, QPushButton, QVBoxLayout, QWidget,
)

from theme import boot
from web import browser_command

PLAYLISTS = [
    Path("/opt/DebTv/configs/iptv.m3u"),
    Path.home() / ".config" / "debtv" / "iptv.m3u",
]
REMOTE = [("Россия", "https://smart-iptv.ru/russia.m3u")]


def fetch_remote():
    paths = []
    folder = Path.home() / ".config" / "debtv"
    folder.mkdir(parents=True, exist_ok=True)
    for name, url in REMOTE:
        dest = folder / (name + ".m3u")
        try:
            req = urllib.request.Request(url, headers={"User-Agent": "Mozilla/5.0"})
            with urllib.request.urlopen(req, timeout=20) as resp:
                dest.write_bytes(resp.read())
        except Exception:
            pass
        if dest.exists() and dest.stat().st_size > 0:
            paths.append((dest, name))
    return paths


def load_channels():
    channels = []
    seen = set()
    sources = [(path, "Свои") for path in PLAYLISTS] + fetch_remote()
    for path, fallback in sources:
        if not path.exists():
            continue
        name = "Канал"
        group = fallback
        for raw in path.read_text(encoding="utf-8", errors="replace").splitlines():
            line = raw.strip()
            if not line or line.startswith("#EXTM3U"):
                continue
            if line.startswith("#EXTINF"):
                found = re.search(r'group-title="([^"]*)"', line)
                group = found.group(1) if found else fallback
                name = line.split(",", 1)[-1].strip() or "Канал"
                continue
            if line.startswith("#"):
                continue
            if line in seen:
                continue
            seen.add(line)
            channels.append({"name": name, "url": line, "group": group})
    return channels


def is_stream(url):
    low = url.lower()
    return low.endswith(".m3u8") or low.endswith(".m3u") or low.endswith(".ts") or "m3u8" in low


class IptvClient(QMainWindow):
    def __init__(self):
        super().__init__()
        self.setWindowTitle("Онлайн ТВ")
        self.setWindowFlags(Qt.WindowType.FramelessWindowHint)
        self.showFullScreen()
        self.all_channels = load_channels()
        self.groups = []
        for channel in self.all_channels:
            if channel["group"] not in self.groups:
                self.groups.append(channel["group"])
        if not self.groups:
            self.groups = ["Свои"]
        if "Россия" in self.groups:
            self.group_index = self.groups.index("Россия")
        self.visible = []

        root = QWidget()
        self.setCentralWidget(root)
        lay = QVBoxLayout(root)
        title = QLabel("Онлайн ТВ")
        title.setObjectName("accent")
        lay.addWidget(title)
        self.group_label = QLabel("")
        self.group_label.setObjectName("accent")
        lay.addWidget(self.group_label)
        self.list = QListWidget()
        self.list.itemActivated.connect(lambda _item: self.play_selected())
        lay.addWidget(self.list)
        row = QHBoxLayout()
        self.url = QLineEdit()
        self.url.setPlaceholderText("Своя ссылка: поток m3u8 или страница канала")
        row.addWidget(self.url)
        add = QPushButton("Открыть")
        add.clicked.connect(self.play_typed)
        row.addWidget(add)
        lay.addLayout(row)
        self.status = QLabel("Влево и вправо — раздел. Enter — смотреть.")
        self.status.setObjectName("hint")
        lay.addWidget(self.status)
        self.player = None
        self.show_group()
        self.list.setFocus()

    def show_group(self):
        group = self.groups[self.group_index]
        self.group_label.setText(group)
        self.visible = [channel for channel in self.all_channels if channel["group"] == group]
        self.list.clear()
        for channel in self.visible:
            mark = "эфир" if is_stream(channel["url"]) else "сайт"
            self.list.addItem(f"{channel['name']}   —   {mark}")
        if self.visible:
            self.list.setCurrentRow(0)
        else:
            self.list.addItem("В этом разделе пусто")

    def play_selected(self):
        row = self.list.currentRow()
        if not (0 <= row < len(self.visible)):
            return
        self.open_channel(self.visible[row]["url"])

    def play_typed(self):
        url = self.url.text().strip()
        if url:
            self.open_channel(url)

    def open_channel(self, url):
        if self.player is not None and self.player.state() != QProcess.ProcessState.NotRunning:
            self.player.kill()
        if is_stream(url):
            mpv = shutil.which("mpv")
            if not mpv:
                self.status.setText("mpv не установлен")
                return
            args = [
                "--fullscreen", "--no-terminal", "--ytdl=no", "--cache=yes",
                "--user-agent=Mozilla/5.0", url,
            ]
            program = mpv
        else:
            try:
                cmd = browser_command(url, tablet=True)
            except Exception as exc:
                self.status.setText(str(exc))
                return
            program, args = cmd[0], cmd[1:]
        self.hide()
        proc = QProcess(self)
        proc.finished.connect(self._player_done)
        proc.errorOccurred.connect(lambda *_: self._player_done())
        self.player = proc
        proc.start(program, args)

    def _player_done(self, *_args):
        self.showFullScreen()
        self.list.setFocus()

    def keyPressEvent(self, event):
        if event.key() == Qt.Key.Key_Escape:
            self.close()
            return
        if self.url.hasFocus():
            if event.key() in (Qt.Key.Key_Return, Qt.Key.Key_Enter):
                self.play_typed()
                return
            super().keyPressEvent(event)
            return
        if event.key() == Qt.Key.Key_Left:
            self.group_index = (self.group_index - 1) % len(self.groups)
            self.show_group()
            return
        if event.key() == Qt.Key.Key_Right:
            self.group_index = (self.group_index + 1) % len(self.groups)
            self.show_group()
            return
        if event.key() in (Qt.Key.Key_Return, Qt.Key.Key_Enter):
            self.play_selected()
            return
        super().keyPressEvent(event)


if __name__ == "__main__":
    os.environ.setdefault("QT_QPA_PLATFORM", os.environ.get("QT_QPA_PLATFORM", "xcb"))
    app = QApplication(sys.argv)
    boot(app)
    win = IptvClient()
    sys.exit(app.exec())
