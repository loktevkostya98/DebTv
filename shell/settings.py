#!/usr/bin/env python3
"""Настройки DebTv. Слева разделы со значками, справа рабочие пункты."""

import glob
import shutil
import subprocess

from PyQt6.QtCore import Qt, QSize, QTimer
from PyQt6.QtGui import QColor, QIcon, QPainter, QPen, QPixmap
from PyQt6.QtWidgets import (
    QDialog, QHBoxLayout, QLabel, QLineEdit, QListWidget, QListWidgetItem,
    QPushButton, QSlider, QStackedWidget, QVBoxLayout, QWidget,
)

SECTIONS = [
    ("wifi", "Сеть", "Wi-Fi и кабель"),
    ("screen", "Экран", "Режим и яркость"),
    ("sound", "Звук", "Громкость"),
    ("pad", "Геймпады", "USB-джойстики"),
    ("update", "Обновления", "Система"),
    ("usb", "Флешка", "Образы игр"),
    ("power", "Питание", "Выключение"),
]


def sh(args, timeout=20):
    try:
        done = subprocess.run(args, text=True, capture_output=True, timeout=timeout)
    except Exception as exc:
        return 1, str(exc)
    text = ((done.stdout or "") + (done.stderr or "")).strip()
    return done.returncode, text


def nm(*args, timeout=25):
    code, text = sh(["sudo", "-n", "nmcli", *args], timeout=timeout)
    if code != 0 and "password is required" in text.lower():
        code, text = sh(["nmcli", *args], timeout=timeout)
    return code, text


def paint_icon(kind):
    pix = QPixmap(64, 64)
    pix.fill(Qt.GlobalColor.transparent)
    pen = QPen(QColor("#00ffff"), 4)
    pen.setCapStyle(Qt.PenCapStyle.RoundCap)
    pen.setJoinStyle(Qt.PenJoinStyle.RoundJoin)
    painter = QPainter(pix)
    painter.setRenderHint(QPainter.RenderHint.Antialiasing)
    painter.setPen(pen)
    painter.setBrush(Qt.BrushStyle.NoBrush)
    if kind == "wifi":
        painter.drawArc(14, 14, 36, 36, 45 * 16, 90 * 16)
        painter.drawArc(20, 22, 24, 24, 45 * 16, 90 * 16)
        painter.drawPoint(32, 44)
    elif kind == "screen":
        painter.drawRoundedRect(10, 12, 44, 30, 4, 4)
        painter.drawLine(24, 48, 40, 48)
        painter.drawLine(32, 42, 32, 48)
    elif kind == "sound":
        painter.drawLine(16, 28, 16, 36)
        painter.drawLine(16, 28, 26, 20)
        painter.drawLine(16, 36, 26, 44)
        painter.drawLine(26, 20, 26, 44)
        painter.drawArc(28, 22, 16, 20, -40 * 16, 80 * 16)
    elif kind == "pad":
        painter.drawRoundedRect(10, 22, 44, 22, 10, 10)
        painter.drawLine(20, 33, 30, 33)
        painter.drawLine(25, 28, 25, 38)
        painter.drawEllipse(38, 28, 6, 6)
    elif kind == "update":
        painter.drawArc(14, 14, 36, 36, 40 * 16, 280 * 16)
        painter.drawLine(44, 14, 44, 24)
        painter.drawLine(44, 14, 34, 14)
    elif kind == "usb":
        painter.drawRoundedRect(26, 10, 12, 22, 2, 2)
        painter.drawLine(32, 32, 32, 50)
        painter.drawLine(22, 42, 32, 50)
        painter.drawLine(42, 42, 32, 50)
    else:
        painter.drawEllipse(16, 16, 32, 32)
        painter.drawLine(32, 10, 32, 18)
        painter.drawLine(32, 46, 32, 54)
    painter.end()
    return QIcon(pix)


class SettingsDialog(QDialog):
    def __init__(self, parent=None):
        super().__init__(parent)
        self.setWindowTitle("Настройки")
        self.setWindowFlags(Qt.WindowType.FramelessWindowHint | Qt.WindowType.Dialog)
        self.showFullScreen()
        self.ssids = []
        self.output = ""
        self.mode_ids = []

        root = QHBoxLayout(self)
        root.setContentsMargins(28, 24, 28, 24)
        root.setSpacing(22)

        self.menu = QListWidget()
        self.menu.setFixedWidth(360)
        self.menu.setIconSize(QSize(48, 48))
        self.menu.setSpacing(6)
        for kind, title, sub in SECTIONS:
            item = QListWidgetItem(paint_icon(kind), f"{title}\n{sub}")
            item.setSizeHint(QSize(340, 76))
            self.menu.addItem(item)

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
        self.menu.currentRowChanged.connect(self.stack.setCurrentIndex)
        self.menu.setCurrentRow(0)
        self.menu.setFocus()
        QTimer.singleShot(300, self.scan_wifi)

    def head(self, layout, kind, title, hint):
        row = QHBoxLayout()
        icon = QLabel()
        icon.setPixmap(paint_icon(kind).pixmap(56, 56))
        text = QVBoxLayout()
        name = QLabel(title)
        name.setObjectName("accent")
        sub = QLabel(hint)
        sub.setObjectName("hint")
        text.addWidget(name)
        text.addWidget(sub)
        row.addWidget(icon)
        row.addLayout(text)
        row.addStretch()
        layout.addLayout(row)

    def network_page(self):
        page = QWidget()
        lay = QVBoxLayout(page)
        self.head(lay, "wifi", "Сеть", "Скан включает Wi-Fi и читает точки вокруг")
        self.wifi = QListWidget()
        lay.addWidget(self.wifi, 1)
        self.password = QLineEdit()
        self.password.setPlaceholderText("Пароль. Для открытой сети оставь пустым")
        self.password.setEchoMode(QLineEdit.EchoMode.Password)
        lay.addWidget(self.password)
        row = QHBoxLayout()
        scan = QPushButton("Сканировать")
        scan.clicked.connect(self.scan_wifi)
        link = QPushButton("Подключить")
        link.clicked.connect(self.connect_wifi)
        forget = QPushButton("Отключить")
        forget.clicked.connect(self.disconnect_wifi)
        row.addWidget(scan)
        row.addWidget(link)
        row.addWidget(forget)
        lay.addLayout(row)
        self.net_status = QLabel("Жду сканер")
        self.net_status.setWordWrap(True)
        self.net_status.setObjectName("hint")
        lay.addWidget(self.net_status)
        return page

    def scan_wifi(self):
        self.net_status.setText("Включаю Wi-Fi и сканирую…")
        nm("radio", "wifi", "on")
        code, text = nm(
            "-m", "multiline", "-f", "SSID,SIGNAL,SECURITY,IN-USE",
            "dev", "wifi", "list", "--rescan", "yes",
            timeout=30,
        )
        self.wifi.clear()
        self.ssids = []
        current = {}
        found = []

        def push():
            ssid = current.get("SSID", "").strip()
            if ssid and ssid not in {item["SSID"] for item in found}:
                found.append(dict(current))

        for line in text.splitlines():
            if not line.strip():
                push()
                current = {}
                continue
            if ":" not in line:
                continue
            key, value = line.split(":", 1)
            current[key.strip()] = value.strip()
        push()
        if not found:
            self.net_status.setText(text or "Адаптер Wi-Fi не ответил")
            return
        for net in found:
            mark = "  подключено" if net.get("IN-USE") == "*" else ""
            security = net.get("SECURITY") or "открытая"
            signal = net.get("SIGNAL") or "?"
            self.ssids.append(net["SSID"])
            self.wifi.addItem(f"{net['SSID']}{mark}    {signal}%    {security}")
        self.wifi.setCurrentRow(0)
        active_code, active = nm("-t", "-f", "NAME,TYPE,DEVICE", "con", "show", "--active")
        self.net_status.setText(f"Найдено сетей: {len(self.ssids)}\n{active if active_code == 0 else ''}")
        self.menu.item(0).setText(f"Сеть\nсетей: {len(self.ssids)}")

    def connect_wifi(self):
        row = self.wifi.currentRow()
        if not (0 <= row < len(self.ssids)):
            self.net_status.setText("Сначала выбери сеть")
            return
        ssid = self.ssids[row]
        args = ["dev", "wifi", "connect", ssid]
        password = self.password.text()
        if password:
            args += ["password", password]
        self.net_status.setText(f"Подключаюсь к {ssid}…")
        code, text = nm(*args, timeout=45)
        self.net_status.setText(text or ("Готово" if code == 0 else "Не подключилось"))
        if code == 0:
            self.scan_wifi()

    def disconnect_wifi(self):
        _code, devices = nm("-t", "-f", "DEVICE,TYPE", "dev")
        wifi = ""
        for line in devices.splitlines():
            if line.endswith(":wifi"):
                wifi = line.split(":", 1)[0]
                break
        if not wifi:
            self.net_status.setText("Wi-Fi адаптера нет")
            return
        code, text = nm("dev", "disconnect", wifi)
        self.net_status.setText(text or ("Отключено" if code == 0 else "Не вышло"))

    def display_page(self):
        page = QWidget()
        lay = QVBoxLayout(page)
        self.head(lay, "screen", "Экран", "Режим ставится сразу через xrandr")
        self.modes = QListWidget()
        lay.addWidget(self.modes, 1)
        lay.addWidget(QLabel("Яркость"))
        bright = QSlider(Qt.Orientation.Horizontal)
        bright.setRange(30, 100)
        bright.setValue(100)
        bright.valueChanged.connect(self.set_brightness)
        lay.addWidget(bright)
        apply = QPushButton("Поставить выбранный режим")
        apply.clicked.connect(self.apply_mode)
        lay.addWidget(apply)
        self.screen_status = QLabel("")
        self.screen_status.setObjectName("hint")
        lay.addWidget(self.screen_status)
        self.load_modes()
        return page

    def load_modes(self):
        code, text = sh(["xrandr"])
        self.output = ""
        self.modes.clear()
        self.mode_ids = []
        seen = set()
        current = ""
        if code != 0:
            self.screen_status.setText(text or "xrandr не ответил")
            return
        for line in text.splitlines():
            if " connected" in line:
                current = line.split()[0]
                self.output = current
            elif current and line.startswith("   "):
                mode = line.split()[0]
                if (current, mode) in seen:
                    continue
                seen.add((current, mode))
                star = "*" if "*" in line else ""
                self.mode_ids.append((current, mode))
                self.modes.addItem(f"{current}   {mode} {star}")
        if self.mode_ids:
            self.modes.setCurrentRow(0)
            self.screen_status.setText(f"Выход: {self.output}")
        else:
            self.screen_status.setText("Режимов нет")

    def apply_mode(self):
        row = self.modes.currentRow()
        if not (0 <= row < len(self.mode_ids)):
            return
        output, mode = self.mode_ids[row]
        code, text = sh(["xrandr", "--output", output, "--mode", mode])
        self.screen_status.setText(text or (f"Стоит {mode}" if code == 0 else "Режим не встал"))

    def set_brightness(self, value):
        if not self.output:
            return
        level = max(0.3, value / 100)
        subprocess.Popen(["xrandr", "--output", self.output, "--brightness", f"{level:.2f}"])

    def sound_page(self):
        page = QWidget()
        lay = QVBoxLayout(page)
        self.head(lay, "sound", "Звук", "Громкость системного выхода")
        self.volume = QSlider(Qt.Orientation.Horizontal)
        self.volume.setRange(0, 100)
        self.volume.setValue(self.read_volume())
        self.volume.valueChanged.connect(self.set_volume)
        lay.addWidget(self.volume)
        self.sound_status = QLabel(f"{self.volume.value()}%")
        self.sound_status.setObjectName("hint")
        lay.addWidget(self.sound_status)
        mute = QPushButton("Без звука / вернуть")
        mute.clicked.connect(self.toggle_mute)
        lay.addWidget(mute)
        test = QPushButton("Проверить динамик")
        test.clicked.connect(self.test_sound)
        lay.addWidget(test)
        lay.addStretch()
        return page

    def read_volume(self):
        if shutil.which("wpctl"):
            code, text = sh(["wpctl", "get-volume", "@DEFAULT_AUDIO_SINK@"])
            if code == 0:
                for part in text.split():
                    try:
                        return max(0, min(100, int(float(part) * 100)))
                    except ValueError:
                        continue
        return 50

    def set_volume(self, value):
        self.sound_status.setText(f"{value}%")
        if shutil.which("wpctl"):
            subprocess.Popen(["wpctl", "set-volume", "@DEFAULT_AUDIO_SINK@", f"{value / 100:.2f}"])
        elif shutil.which("pactl"):
            subprocess.Popen(["pactl", "set-sink-volume", "@DEFAULT_SINK@", f"{value}%"])

    def toggle_mute(self):
        if shutil.which("wpctl"):
            subprocess.Popen(["wpctl", "set-mute", "@DEFAULT_AUDIO_SINK@", "toggle"])
        elif shutil.which("pactl"):
            subprocess.Popen(["pactl", "set-sink-mute", "@DEFAULT_SINK@", "toggle"])

    def test_sound(self):
        if shutil.which("speaker-test"):
            subprocess.Popen(["speaker-test", "-t", "sine", "-f", "440", "-l", "1"])
        else:
            self.sound_status.setText("Нет speaker-test")

    def pad_page(self):
        page = QWidget()
        lay = QVBoxLayout(page)
        self.head(lay, "pad", "Геймпады", "Что реально воткнуто в USB")
        self.pads = QLabel("")
        self.pads.setWordWrap(True)
        lay.addWidget(self.pads)
        button = QPushButton("Проверить снова")
        button.clicked.connect(self.scan_pads)
        lay.addWidget(button)
        lay.addStretch()
        self.scan_pads()
        return page

    def scan_pads(self):
        found = sorted(glob.glob("/dev/input/js*"))
        if not found:
            self.pads.setText("Джойстиков нет. Воткни геймпад и нажми проверку.")
            self.menu.item(3).setText("Геймпады\nнет устройств")
            return
        lines = []
        for path in found:
            name = path
            sysfs = "/sys/class/input/" + path.rsplit("/", 1)[-1] + "/device/name"
            try:
                name = open(sysfs, encoding="utf-8", errors="replace").read().strip()
            except OSError:
                pass
            lines.append(f"{name}\n{path}")
        self.pads.setText("\n\n".join(lines))
        self.menu.item(3).setText(f"Геймпады\nнайдено: {len(found)}")

    def update_page(self):
        page = QWidget()
        lay = QVBoxLayout(page)
        self.head(lay, "update", "Обновления", "Ставится в фоне и не закрывает меню")
        button = QPushButton("Проверить и обновить")
        button.clicked.connect(self.background_update)
        lay.addWidget(button)
        self.upd = QLabel("Если идёт фильм или игра, пакеты подождут.")
        self.upd.setWordWrap(True)
        self.upd.setObjectName("hint")
        lay.addWidget(self.upd)
        lay.addStretch()
        return page

    def background_update(self):
        from jobs import start_job
        start_job("upgrade")
        self.upd.setText("Запустил. Ход будет в верхней строке главного меню.")

    def flash_page(self):
        page = QWidget()
        lay = QVBoxLayout(page)
        self.head(lay, "usb", "Флешка", "Ищет образы и копирует в папку своей приставки")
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
        self.head(lay, "power", "Питание", "Команды идут через systemctl")
        for text, action in (("Сон", "suspend"), ("Перезагрузка", "reboot"), ("Выключение", "poweroff")):
            button = QPushButton(text)
            button.setFixedHeight(64)
            button.clicked.connect(lambda _=False, action=action: subprocess.Popen(
                ["sudo", "-n", "systemctl", action]
            ))
            lay.addWidget(button)
        lay.addStretch()
        return page

    def keyPressEvent(self, event):
        if event.key() == Qt.Key.Key_Escape:
            self.close()
            return
        super().keyPressEvent(event)
