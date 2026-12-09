#!/usr/bin/env python3
"""XMB игр. Системы по вкладкам, справа обложка и описание. Свои образы в ~/ROMs."""

import json
import os
import sys
from pathlib import Path

from PyQt6.QtCore import Qt, QEvent, QTimer
from PyQt6.QtGui import QColor, QFont, QPainter, QPixmap
from PyQt6.QtWidgets import (
    QApplication, QDialog, QHBoxLayout, QLabel, QLineEdit, QListWidget,
    QMainWindow, QPushButton, QPlainTextEdit, QVBoxLayout, QWidget,
)

sys.path.insert(0, str(Path(__file__).resolve().parents[1] / "clients"))
sys.path.insert(0, str(Path(__file__).resolve().parent))

from theme import boot  # noqa: E402
from xmb import PadReader  # noqa: E402

SYSTEMS = [
    {"id": "nes", "title": "Dendy / NES", "folder": "nes",
     "ext": {".nes", ".unf", ".unif"}, "cores": ["nestopia_libretro.so"]},
    {"id": "snes", "title": "Super Nintendo", "folder": "snes",
     "ext": {".sfc", ".smc"}, "cores": ["snes9x_libretro.so"]},
    {"id": "md", "title": "Sega Mega Drive", "folder": "megadrive",
     "ext": {".md", ".gen", ".smd"}, "cores": ["genesis_plus_gx_libretro.so"]},
    {"id": "gb", "title": "Game Boy", "folder": "gb",
     "ext": {".gb", ".gbc"}, "cores": ["gambatte_libretro.so"]},
    {"id": "gba", "title": "Game Boy Advance", "folder": "gba",
     "ext": {".gba"}, "cores": ["mgba_libretro.so"]},
    {"id": "psx", "title": "PlayStation", "folder": "psx",
     "ext": {".cue", ".chd", ".pbp", ".iso"}, "cores": ["pcsx_rearmed_libretro.so", "mednafen_psx_libretro.so"]},
]

CORE_DIRS = [
    "/usr/lib/x86_64-linux-gnu/libretro",
    "/usr/lib/i386-linux-gnu/libretro",
    "/usr/lib/libretro",
    "/usr/lib/aarch64-linux-gnu/libretro",
]


def roms_root():
    env = os.environ.get("DEBTV_ROMS")
    if env:
        return Path(env)
    home = Path.home() / "ROMs"
    if home.exists() or not Path("/home/debtv/ROMs").exists():
        return home
    return Path("/home/debtv/ROMs")


def find_core(names):
    for folder in CORE_DIRS:
        for name in names:
            path = Path(folder) / name
            if path.is_file():
                return str(path)
    return None


def meta_path(rom):
    return rom.with_suffix(".json")


def load_meta(rom):
    path = meta_path(rom)
    data = {"title": rom.stem, "description": "", "year": ""}
    if path.is_file():
        try:
            raw = json.loads(path.read_text(encoding="utf-8"))
            if isinstance(raw, dict):
                data["title"] = str(raw.get("title") or data["title"])
                data["description"] = str(raw.get("description") or "")
                data["year"] = str(raw.get("year") or "")
        except Exception:
            pass
    return data


def save_meta(rom, data):
    meta_path(rom).write_text(json.dumps(data, ensure_ascii=False, indent=2), encoding="utf-8")


def cover_path(rom):
    for ext in (".png", ".jpg", ".jpeg", ".webp"):
        candidate = rom.with_suffix(ext)
        if candidate.is_file():
            return candidate
    return None


def scan(system):
    folder = roms_root() / system["folder"]
    folder.mkdir(parents=True, exist_ok=True)
    found = []
    stems_with_cue = set()
    files = [path for path in folder.iterdir() if path.is_file()] if folder.exists() else []
    for path in files:
        if path.suffix.lower() == ".cue":
            stems_with_cue.add(path.stem.lower())
    for path in sorted(files, key=lambda item: item.name.lower()):
        ext = path.suffix.lower()
        if ext not in system["ext"]:
            continue
        if ext == ".iso" and path.stem.lower() in stems_with_cue:
            continue
        info = load_meta(path)
        found.append({"path": path, "title": info["title"], "description": info["description"], "year": info["year"]})
    return found


def placeholder(title, system):
    pix = QPixmap(240, 320)
    pix.fill(QColor("#10182a"))
    painter = QPainter(pix)
    painter.setPen(QColor("#00ffff"))
    painter.drawRect(6, 6, 227, 307)
    painter.setPen(QColor("#8d93a8"))
    painter.setFont(QFont("DejaVu Sans", 12))
    painter.drawText(16, 36, system)
    painter.setPen(QColor("#ffffff"))
    painter.setFont(QFont("DejaVu Sans", 16))
    words = title.split()
    line = ""
    y = 150
    for word in words:
        trial = (line + " " + word).strip()
        if len(trial) > 16:
            painter.drawText(16, y, line)
            line = word
            y += 26
        else:
            line = trial
    if line:
        painter.drawText(16, y, line)
    painter.end()
    return pix


class InfoDialog(QDialog):
    def __init__(self, game, parent=None):
        super().__init__(parent)
        self.setWindowTitle("Об игре")
        self.setWindowFlags(Qt.WindowType.FramelessWindowHint | Qt.WindowType.Dialog)
        self.showFullScreen()
        self.game = game
        lay = QVBoxLayout(self)
        title = QLabel("Карточка игры")
        title.setObjectName("accent")
        lay.addWidget(title)
        self.name = QLineEdit(game["title"])
        lay.addWidget(self.name)
        self.year = QLineEdit(game["year"])
        self.year.setPlaceholderText("Год")
        lay.addWidget(self.year)
        self.text = QPlainTextEdit(game["description"])
        self.text.setPlaceholderText("Описание")
        lay.addWidget(self.text)
        hint = QLabel("Обложка: файл с тем же именем и расширением .png рядом с образом.")
        hint.setObjectName("hint")
        hint.setWordWrap(True)
        lay.addWidget(hint)
        row = QHBoxLayout()
        ok = QPushButton("Сохранить")
        ok.clicked.connect(self._save)
        cancel = QPushButton("Отмена")
        cancel.clicked.connect(self.reject)
        row.addWidget(ok)
        row.addWidget(cancel)
        lay.addLayout(row)

    def _save(self):
        data = {
            "title": self.name.text().strip() or self.game["path"].stem,
            "year": self.year.text().strip(),
            "description": self.text.toPlainText().strip(),
        }
        save_meta(self.game["path"], data)
        self.game.update(data)
        self.accept()


class GamesXMB(QMainWindow):
    def __init__(self):
        super().__init__()
        self.setWindowTitle("Игры")
        self.setWindowFlags(Qt.WindowType.FramelessWindowHint)
        self.showFullScreen()
        self.system_index = 0
        self.games = []
        self.pad = PadReader()
        self._pad_until = 0.0

        root = QWidget()
        self.setCentralWidget(root)
        lay = QVBoxLayout(root)

        head = QLabel("Игры")
        head.setObjectName("accent")
        lay.addWidget(head)

        self.sys_row = QHBoxLayout()
        self.sys_labels = []
        for system in SYSTEMS:
            label = QLabel(system["title"])
            label.setAlignment(Qt.AlignmentFlag.AlignCenter)
            self.sys_row.addWidget(label)
            self.sys_labels.append(label)
        lay.addLayout(self.sys_row)

        body = QHBoxLayout()
        self.list = QListWidget()
        self.list.setFixedWidth(420)
        self.list.installEventFilter(self)
        self.list.currentRowChanged.connect(self.show_info)
        body.addWidget(self.list)

        side = QVBoxLayout()
        self.cover = QLabel()
        self.cover.setFixedSize(240, 320)
        self.cover.setAlignment(Qt.AlignmentFlag.AlignCenter)
        side.addWidget(self.cover)
        self.game_title = QLabel("Нет образов")
        self.game_title.setWordWrap(True)
        self.game_title.setObjectName("accent")
        side.addWidget(self.game_title)
        self.game_text = QLabel("")
        self.game_text.setWordWrap(True)
        self.game_text.setObjectName("hint")
        side.addWidget(self.game_text)
        side.addStretch()
        body.addLayout(side)
        lay.addLayout(body, 1)

        foot = QLabel("Влево и вправо — приставка. Enter — играть. F2 — описание. Esc — назад.")
        foot.setObjectName("hint")
        lay.addWidget(foot)

        self.open_system(0)
        timer = QTimer(self)
        timer.timeout.connect(self.poll_pad)
        timer.start(40)

    def open_system(self, index):
        self.system_index = index % len(SYSTEMS)
        for i, label in enumerate(self.sys_labels):
            if i == self.system_index:
                label.setStyleSheet("color:#00ffff; border-bottom:4px solid #00ffff; padding:6px;")
            else:
                label.setStyleSheet("color:#8d93a8; padding:6px;")
        self.games = scan(SYSTEMS[self.system_index])
        self.list.clear()
        if not self.games:
            folder = roms_root() / SYSTEMS[self.system_index]["folder"]
            self.list.addItem(f"Пусто. Клади образы в {folder}")
            self.show_info(-1)
            return
        for game in self.games:
            year = f"  {game['year']}" if game["year"] else ""
            self.list.addItem(game["title"] + year)
        self.list.setCurrentRow(0)

    def current_game(self):
        row = self.list.currentRow()
        if 0 <= row < len(self.games):
            return self.games[row]
        return None

    def show_info(self, row):
        game = self.games[row] if 0 <= row < len(self.games) else None
        system = SYSTEMS[self.system_index]["title"]
        if game is None:
            self.game_title.setText(system)
            self.game_text.setText(
                "Своих образов нет. Установщик их не скачивает. "
                "Положи файл в папку этой приставки, обложку — рядом, тем же именем .png."
            )
            self.cover.setPixmap(placeholder(system, "DebTv"))
            return
        self.game_title.setText(game["title"])
        text = game["description"] or "Описания нет. F2 — записать его самому."
        if game["year"]:
            text = game["year"] + "\n" + text
        self.game_text.setText(text)
        art = cover_path(game["path"])
        if art:
            pix = QPixmap(str(art)).scaled(240, 320, Qt.AspectRatioMode.KeepAspectRatio,
                                            Qt.TransformationMode.SmoothTransformation)
            self.cover.setPixmap(pix)
        else:
            self.cover.setPixmap(placeholder(game["title"], system))

    def eventFilter(self, obj, event):
        if obj is self.list and event.type() == QEvent.Type.KeyPress:
            key = event.key()
            if key == Qt.Key.Key_Left:
                self.open_system(self.system_index - 1)
                return True
            if key == Qt.Key.Key_Right:
                self.open_system(self.system_index + 1)
                return True
            if key == Qt.Key.Key_F2:
                self.edit()
                return True
            if key in (Qt.Key.Key_Return, Qt.Key.Key_Enter):
                self.play()
                return True
            if key == Qt.Key.Key_Escape:
                self.close()
                return True
        return super().eventFilter(obj, event)

    def play(self):
        game = self.current_game()
        if game is None:
            return
        core = find_core(SYSTEMS[self.system_index]["cores"])
        if core is None:
            self.game_text.setText("Ядро libretro не установлено. Поставь пакет ядра и зайди снова.")
            return
        import subprocess
        subprocess.Popen(["retroarch", "-f", "-L", core, str(game["path"])])

    def edit(self):
        game = self.current_game()
        if game is None:
            return
        dialog = InfoDialog(game, self)
        if dialog.exec():
            row = self.list.currentRow()
            self.open_system(self.system_index)
            self.list.setCurrentRow(min(row, self.list.count() - 1))

    def poll_pad(self):
        import time
        now = time.monotonic()
        for etype, number, value in self.pad.poll():
            dx = dy = 0
            launch = False
            if etype == 1 and value == 1 and number == 0:
                launch = True
            elif etype == 1 and value == 1:
                dx, dy = {11: (0, -1), 12: (0, 1), 13: (-1, 0), 14: (1, 0)}.get(number, (0, 0))
            elif etype == 2 and number in (0, 1, 6, 7) and abs(value) > 20000:
                if number in (0, 6):
                    dx = 1 if value > 0 else -1
                else:
                    dy = 1 if value > 0 else -1
            if not dx and not dy and not launch:
                continue
            if now < self._pad_until:
                continue
            self._pad_until = now + 0.22
            if launch:
                self.play()
            if dx:
                self.open_system(self.system_index + dx)
            if dy:
                row = self.list.currentRow()
                self.list.setCurrentRow(max(0, min(self.list.count() - 1, row + dy)))

    def keyPressEvent(self, event):
        key = event.key()
        if key == Qt.Key.Key_Escape:
            self.close()
            return
        if key == Qt.Key.Key_Left:
            self.open_system(self.system_index - 1)
            return
        if key == Qt.Key.Key_Right:
            self.open_system(self.system_index + 1)
            return
        if key == Qt.Key.Key_F2:
            self.edit()
            return
        if key in (Qt.Key.Key_Return, Qt.Key.Key_Enter):
            self.play()
            return
        super().keyPressEvent(event)


def main():
    app = QApplication(sys.argv)
    boot(app)
    win = GamesXMB()
    sys.exit(app.exec())


if __name__ == "__main__":
    main()
