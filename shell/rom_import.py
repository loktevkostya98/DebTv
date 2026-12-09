"""Скан флешки и копирование образов в папку своей приставки."""

import shutil
import sys
import zipfile
from pathlib import Path

sys.path.insert(0, str(Path(__file__).resolve().parents[1] / "clients"))

from PyQt6.QtCore import Qt
from PyQt6.QtWidgets import (
    QComboBox, QDialog, QHBoxLayout, QLabel, QListWidget, QListWidgetItem,
    QPushButton, QVBoxLayout,
)

from roms import BY_ID, SYSTEMS, roms_root, system_for_ext

ROM_EXT = set()
for system in SYSTEMS:
    ROM_EXT.update(system["ext"])
ROM_EXT.discard(".zip")
ROM_EXT.discard(".7z")
ROM_EXT.add(".bin")

SKIP_DIRS = {
    "$recycle.bin", "system volume information", ".git", "node_modules",
    ".trash", "lost+found",
}
SIDE_EXT = (".png", ".jpg", ".jpeg", ".json")


def usb_roots():
    found = []
    mounts = Path("/proc/mounts")
    if not mounts.is_file():
        return found
    for line in mounts.read_text(encoding="utf-8", errors="replace").splitlines():
        parts = line.split()
        if len(parts) < 2:
            continue
        device, folder = parts[0], parts[1].replace("\\040", " ")
        path = Path(folder)
        if not path.is_dir():
            continue
        media = folder.startswith(("/media/", "/run/media/", "/mnt/"))
        if media or _removable(device):
            if path not in found and path != Path("/"):
                found.append(path)
    return found


def _removable(device):
    name = Path(device).name
    while name and name[-1].isdigit():
        name = name[:-1]
    if name.endswith("p"):
        name = name[:-1]
    flag = Path("/sys/block") / name / "removable"
    try:
        return flag.read_text().strip() == "1"
    except OSError:
        return False


def _system_of_names(names):
    systems = set()
    for name in names:
        ext = Path(name).suffix.lower()
        system_id = system_for_ext(ext)
        if system_id and ext not in {".zip", ".7z"}:
            systems.add(system_id)
        elif ext == ".bin":
            systems.add("md")
    if len(systems) == 1:
        return systems.pop()
    return None


def _zip_system(path):
    try:
        with zipfile.ZipFile(path) as archive:
            names = [info.filename for info in archive.infolist() if not info.is_dir()]
    except (OSError, zipfile.BadZipFile):
        return None
    return _system_of_names(names)


def scan_usb():
    items = []
    for root in usb_roots():
        seen = 0
        for dirpath, dirnames, filenames in os_walk(root):
            dirnames[:] = [name for name in dirnames if name.lower() not in SKIP_DIRS]
            for filename in filenames:
                if seen > 2000:
                    return items
                path = Path(dirpath) / filename
                ext = path.suffix.lower()
                if ext not in ROM_EXT and ext not in {".zip", ".7z"}:
                    continue
                try:
                    if path.stat().st_size < 1024:
                        continue
                except OSError:
                    continue
                system_id = None
                if ext == ".zip":
                    system_id = _zip_system(path)
                elif ext == ".7z":
                    system_id = None
                elif ext == ".bin":
                    if path.with_suffix(".cue").is_file():
                        continue
                    system_id = "md"
                else:
                    system_id = system_for_ext(ext)
                items.append({"path": path, "system": system_id, "root": root})
                seen += 1
    return items


def os_walk(root):
    import os
    return os.walk(root)


def copy_item(item):
    system = BY_ID.get(item.get("system") or "")
    if system is None:
        return "не выбрана приставка"
    dest_dir = roms_root() / system["folder"]
    dest_dir.mkdir(parents=True, exist_ok=True)
    src = item["path"]
    if src.suffix.lower() == ".zip":
        return _copy_zip(src, dest_dir)
    dest = dest_dir / src.name
    if dest.exists():
        return "уже есть"
    shutil.copy2(src, dest)
    if src.suffix.lower() == ".cue":
        for extra in src.parent.glob(src.stem + ".*"):
            if extra.suffix.lower() in {".bin", ".img"} and not (dest_dir / extra.name).exists():
                shutil.copy2(extra, dest_dir / extra.name)
    for ext in SIDE_EXT:
        side = src.with_suffix(ext)
        if side.is_file() and not dest.with_suffix(ext).exists():
            shutil.copy2(side, dest.with_suffix(ext))
    return "скопировано"


def _copy_zip(src, dest_dir):
    copied = 0
    try:
        with zipfile.ZipFile(src) as archive:
            for info in archive.infolist():
                if info.is_dir():
                    continue
                name = Path(info.filename).name
                ext = Path(name).suffix.lower()
                if ext not in ROM_EXT and ext not in SIDE_EXT and ext != ".bin":
                    continue
                dest = dest_dir / name
                if dest.exists():
                    continue
                with archive.open(info) as incoming, dest.open("wb") as out:
                    shutil.copyfileobj(incoming, out)
                copied += 1
    except (OSError, zipfile.BadZipFile):
        return "битый архив"
    if copied:
        return f"из архива {copied}"
    dest = dest_dir / src.name
    if dest.exists():
        return "уже есть"
    shutil.copy2(src, dest)
    return "архив целиком"


class RomImportDialog(QDialog):
    def __init__(self, parent=None):
        super().__init__(parent)
        self.setWindowTitle("Игры с флешки")
        self.setWindowFlags(Qt.WindowType.FramelessWindowHint | Qt.WindowType.Dialog)
        self.showFullScreen()
        self.items = []

        lay = QVBoxLayout(self)
        title = QLabel("Игры с флешки")
        title.setObjectName("accent")
        lay.addWidget(title)
        hint = QLabel("Флешка ищется сама. Файл копируется в папку своей приставки. Чужие каталоги по сети не качаются.")
        hint.setObjectName("hint")
        hint.setWordWrap(True)
        lay.addWidget(hint)

        self.system_box = QComboBox()
        self.system_box.addItem("Приставка не выбрана", "")
        for system in SYSTEMS:
            self.system_box.addItem(system["title"], system["id"])
        self.system_box.currentIndexChanged.connect(self._assign)
        lay.addWidget(self.system_box)

        self.list = QListWidget()
        self.list.currentRowChanged.connect(self._sync_box)
        lay.addWidget(self.list)

        row = QHBoxLayout()
        rescan = QPushButton("Сканировать")
        rescan.clicked.connect(self.rescan)
        copy_checked = QPushButton("Копировать отмеченные")
        copy_checked.clicked.connect(self.copy_checked)
        copy_all = QPushButton("Копировать распознанные")
        copy_all.clicked.connect(self.copy_known)
        row.addWidget(rescan)
        row.addWidget(copy_checked)
        row.addWidget(copy_all)
        lay.addLayout(row)

        self.status = QLabel("")
        self.status.setObjectName("hint")
        self.status.setWordWrap(True)
        lay.addWidget(self.status)
        self.rescan()

    def rescan(self):
        self.list.clear()
        self.items = scan_usb()
        if not usb_roots():
            self.status.setText("Флешка не смонтирована. Воткни её и нажми «Сканировать». Папки: /media и /run/media.")
            return
        if not self.items:
            self.status.setText("На флешке нет образов известных приставок.")
            return
        for item in self.items:
            system = BY_ID.get(item["system"] or "")
            label = system["title"] if system else "выбери приставку"
            row = QListWidgetItem(f"{item['path'].name}   →   {label}")
            row.setFlags(row.flags() | Qt.ItemFlag.ItemIsUserCheckable)
            row.setCheckState(Qt.CheckState.Checked if system else Qt.CheckState.Unchecked)
            self.list.addItem(row)
        known = sum(1 for item in self.items if item["system"])
        self.status.setText(f"Найдено {len(self.items)}, приставка ясна у {known}. Галка — что копировать.")
        self.list.setCurrentRow(0)

    def _sync_box(self, row):
        if not (0 <= row < len(self.items)):
            return
        system_id = self.items[row]["system"] or ""
        index = self.system_box.findData(system_id)
        self.system_box.blockSignals(True)
        self.system_box.setCurrentIndex(max(0, index))
        self.system_box.blockSignals(False)

    def _assign(self):
        row = self.list.currentRow()
        if not (0 <= row < len(self.items)):
            return
        system_id = self.system_box.currentData() or None
        self.items[row]["system"] = system_id
        system = BY_ID.get(system_id or "")
        label = system["title"] if system else "выбери приставку"
        self.list.item(row).setText(f"{self.items[row]['path'].name}   →   {label}")
        if system:
            self.list.item(row).setCheckState(Qt.CheckState.Checked)

    def _copy_rows(self, rows):
        ok = skip = bad = 0
        notes = []
        for row in rows:
            result = copy_item(self.items[row])
            if result in {"скопировано"} or result.startswith("из архива") or result == "архив целиком":
                ok += 1
            elif result == "уже есть":
                skip += 1
            else:
                bad += 1
                notes.append(self.items[row]["path"].name + ": " + result)
        text = f"Готово. Скопировано {ok}, уже было {skip}, пропущено {bad}."
        if notes:
            text += " " + "; ".join(notes[:4])
        text += f" Папка: {roms_root()}"
        self.status.setText(text)

    def copy_checked(self):
        rows = [
            i for i in range(self.list.count())
            if self.list.item(i).checkState() == Qt.CheckState.Checked
        ]
        self._copy_rows(rows)

    def copy_known(self):
        rows = [i for i, item in enumerate(self.items) if item["system"]]
        self._copy_rows(rows)

    def keyPressEvent(self, event):
        if event.key() == Qt.Key.Key_Escape:
            self.close()
            return
        if event.key() in (Qt.Key.Key_Return, Qt.Key.Key_Enter):
            self.copy_checked()
            return
        super().keyPressEvent(event)
