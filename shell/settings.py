#!/usr/bin/env python3
"""Настройки, которые правда что-то делают: сеть, экран, звук, питание."""

import subprocess

from PyQt6.QtCore import Qt, QTimer
from PyQt6.QtWidgets import (
    QDialog, QHBoxLayout, QLabel, QLineEdit, QListWidget, QPushButton,
    QSlider, QStackedWidget, QVBoxLayout, QWidget,
)


def run(args, timeout=12):
    try:
        out = subprocess.check_output(args, text=True, stderr=subprocess.STDOUT, timeout=timeout)
        return out.strip()
    except Exception as exc:
        return str(exc)


class SettingsDialog(QDialog):
    def __init__(self, parent=None):
        super().__init__(parent)
        self.setWindowTitle("Настройки")
        self.setWindowFlags(Qt.WindowType.FramelessWindowHint | Qt.WindowType.Dialog)
        self.showFullScreen()
        self.output = ""
        self.ssids = []

        root = QHBoxLayout(self)
        self.menu = QListWidget()
        self.menu.setFixedWidth(280)
        self.menu.addItems(["Сеть", "Экран", "Звук", "Геймпады", "Обновления", "Флешка", "Питание"])
        self.menu.currentRowChanged.connect(lambda i: self.stack.setCurrentIndex(i))
        self.stack = QStackedWidget()
        self.stack.addWidget(self.network_page())
        self.stack.addWidget(self.display_page())
        self.stack.addWidget(self.sound_page())
        self.stack.addWidget(self.pad_page())
        self.stack.addWidget(self.update_page())
        self.stack.addWidget(self.flash_page())
        self.stack.addWidget(self.power_page())
        root.addWidget(self.menu)
        root.addWidget(self.stack, 1)
        self.menu.setCurrentRow(0)
        self.menu.setFocus()
        QTimer.singleShot(200, self.scan_wifi)

    def network_page(self):
        page = QWidget()
        lay = QVBoxLayout(page)
        title = QLabel("Сеть")
        title.setObjectName("accent")
        lay.addWidget(title)
        self.wifi = QListWidget()
        lay.addWidget(self.wifi)
        self.password = QLineEdit()
        self.password.setPlaceholderText("Пароль сети, если просит")
        self.password.setEchoMode(QLineEdit.EchoMode.Password)
        lay.addWidget(self.password)
        row = QHBoxLayout()
        scan = QPushButton("Найти сети")
        scan.clicked.connect(self.scan_wifi)
        connect = QPushButton("Подключить")
        connect.clicked.connect(self.connect_wifi)
        row.addWidget(scan)
        row.addWidget(connect)
        lay.addLayout(row)
        self.net_status = QLabel("")
        self.net_status.setWordWrap(True)
        self.net_status.setObjectName("hint")
        lay.addWidget(self.net_status)
        return page

    def scan_wifi(self):
        try:
            subprocess.run(
                ["nmcli", "dev", "wifi", "rescan"],
                stdout=subprocess.DEVNULL, stderr=subprocess.DEVNULL, timeout=4,
            )
        except Exception:
            pass
        text = run(["nmcli", "-t", "-f", "SSID,SIGNAL,SECURITY", "dev", "wifi", "list"])
        self.wifi.clear()
        self.ssids = []
        for line in text.splitlines():
            parts = line.split(":")
            if len(parts) < 2 or not parts[0] or parts[0] in self.ssids:
                continue
            self.ssids.append(parts[0])
            self.wifi.addItem(f"{parts[0]}   {parts[1]}%   {parts[2] if len(parts) > 2 else ''}")
        if not self.ssids:
            self.net_status.setText(text or "Сетей нет. Проверь адаптер.")
        else:
            self.wifi.setCurrentRow(0)
            self.net_status.setText(run(["nmcli", "-t", "-f", "NAME,TYPE,DEVICE", "con", "show", "--active"]))

    def connect_wifi(self):
        row = self.wifi.currentRow()
        if not (0 <= row < len(self.ssids)):
            return
        ssid = self.ssids[row]
        cmd = ["nmcli", "dev", "wifi", "connect", ssid]
        if self.password.text():
            cmd += ["password", self.password.text()]
        self.net_status.setText(run(cmd, timeout=40))

    def display_page(self):
        page = QWidget()
        lay = QVBoxLayout(page)
        title = QLabel("Экран")
        title.setObjectName("accent")
        lay.addWidget(title)
        self.modes = QListWidget()
        lay.addWidget(self.modes)
        self.mode_ids = []
        bright = QSlider(Qt.Orientation.Horizontal)
        bright.setRange(30, 100)
        bright.setValue(100)
        bright.valueChanged.connect(self.set_brightness)
        lay.addWidget(QLabel("Яркость"))
        lay.addWidget(bright)
        apply = QPushButton("Поставить режим")
        apply.clicked.connect(self.apply_mode)
        lay.addWidget(apply)
        self.screen_status = QLabel("")
        self.screen_status.setObjectName("hint")
        lay.addWidget(self.screen_status)
        self.load_modes()
        return page

    def load_modes(self):
        text = run(["xrandr"])
        self.output = ""
        self.modes.clear()
        self.mode_ids = []
        current = ""
        for line in text.splitlines():
            if " connected" in line:
                current = line.split()[0]
                self.output = current
            elif current and line.startswith("   "):
                mode = line.split()[0]
                self.mode_ids.append((current, mode))
                self.modes.addItem(f"{current}   {mode}")
        if self.mode_ids:
            self.modes.setCurrentRow(0)
        else:
            self.screen_status.setText("xrandr не ответил")

    def apply_mode(self):
        row = self.modes.currentRow()
        if not (0 <= row < len(self.mode_ids)):
            return
        output, mode = self.mode_ids[row]
        self.screen_status.setText(run(["xrandr", "--output", output, "--mode", mode]))

    def set_brightness(self, value):
        if not self.output:
            return
        level = max(0.3, value / 100)
        subprocess.Popen(["xrandr", "--output", self.output, "--brightness", f"{level:.2f}"])

    def sound_page(self):
        page = QWidget()
        lay = QVBoxLayout(page)
        title = QLabel("Звук")
        title.setObjectName("accent")
        lay.addWidget(title)
        self.volume = QSlider(Qt.Orientation.Horizontal)
        self.volume.setRange(0, 100)
        self.volume.setValue(self.read_volume())
        self.volume.valueChanged.connect(self.set_volume)
        lay.addWidget(self.volume)
        mute = QPushButton("Без звука / вернуть")
        mute.clicked.connect(lambda: subprocess.Popen(["wpctl", "set-mute", "@DEFAULT_AUDIO_SINK@", "toggle"]))
        lay.addWidget(mute)
        test = QPushButton("Проверка")
        test.clicked.connect(lambda: subprocess.Popen(["speaker-test", "-t", "sine", "-f", "440", "-l", "1"]))
        lay.addWidget(test)
        lay.addStretch()
        return page

    def read_volume(self):
        text = run(["wpctl", "get-volume", "@DEFAULT_AUDIO_SINK@"])
        for part in text.split():
            try:
                return int(float(part) * 100)
            except ValueError:
                continue
        return 50

    def set_volume(self, value):
        subprocess.Popen(["wpctl", "set-volume", "@DEFAULT_AUDIO_SINK@", f"{value / 100:.2f}"])

    def pad_page(self):
        page = QWidget()
        lay = QVBoxLayout(page)
        title = QLabel("Геймпады")
        title.setObjectName("accent")
        lay.addWidget(title)
        self.pads = QLabel("Нажми «Проверить»")
        self.pads.setWordWrap(True)
        lay.addWidget(self.pads)
        button = QPushButton("Проверить")
        button.clicked.connect(self.scan_pads)
        lay.addWidget(button)
        lay.addStretch()
        self.scan_pads()
        return page

    def scan_pads(self):
        import glob
        found = sorted(glob.glob("/dev/input/js*"))
        if not found:
            self.pads.setText("Джойстиков нет. Воткни в USB и нажми ещё раз.")
            return
        lines = []
        for path in found:
            name = path
            sysfs = "/sys/class/input/" + path.rsplit("/", 1)[-1] + "/device/name"
            try:
                name = open(sysfs, encoding="utf-8", errors="replace").read().strip()
            except OSError:
                pass
            lines.append(f"{path}   {name}")
        self.pads.setText("\n".join(lines))

    def update_page(self):
        page = QWidget()
        lay = QVBoxLayout(page)
        title = QLabel("Обновления")
        title.setObjectName("accent")
        lay.addWidget(title)
        button = QPushButton("Обновить в фоне")
        button.clicked.connect(self.background_update)
        lay.addWidget(button)
        self.upd = QLabel("Ставится само, если нет фильма или игры.")
        self.upd.setObjectName("hint")
        lay.addWidget(self.upd)
        lay.addStretch()
        return page

    def background_update(self):
        from jobs import start_job
        start_job("upgrade")
        self.upd.setText("Запустил. Статус будет в верхней строке меню.")

    def flash_page(self):
        page = QWidget()
        lay = QVBoxLayout(page)
        title = QLabel("Флешка")
        title.setObjectName("accent")
        lay.addWidget(title)
        button = QPushButton("Сканировать флешку")
        button.clicked.connect(self.open_flash)
        lay.addWidget(button)
        lay.addStretch()
        return page

    def open_flash(self):
        from rom_import import RomImportDialog
        RomImportDialog(self).exec()

    def power_page(self):
        page = QWidget()
        lay = QVBoxLayout(page)
        title = QLabel("Питание")
        title.setObjectName("accent")
        lay.addWidget(title)
        for text, action in (("Перезагрузка", "reboot"), ("Выключение", "poweroff"), ("Сон", "suspend")):
            button = QPushButton(text)
            button.clicked.connect(lambda _=False, action=action: subprocess.Popen(["sudo", "-n", "systemctl", action]))
            lay.addWidget(button)
        lay.addStretch()
        return page

    def keyPressEvent(self, event):
        if event.key() == Qt.Key.Key_Escape:
            self.close()
            return
        if event.key() == Qt.Key.Key_Left:
            row = max(0, self.menu.currentRow() - 1)
            self.menu.setCurrentRow(row)
            return
        if event.key() == Qt.Key.Key_Right:
            row = min(self.menu.count() - 1, self.menu.currentRow() + 1)
            self.menu.setCurrentRow(row)
            return
        super().keyPressEvent(event)
