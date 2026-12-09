#!/usr/bin/env python3
"""Магазин DebTv. Вкладки по категориям, установка и обновление в фоне."""

import subprocess

from PyQt6.QtCore import Qt, QProcess, QTimer
from PyQt6.QtGui import QFont
from PyQt6.QtWidgets import (
    QDialog, QHBoxLayout, QLabel, QLineEdit, QListWidget, QPushButton,
    QTabWidget, QVBoxLayout, QWidget,
)

from jobs import log_tail, start_job, status_text

CATS = ["Фильмы", "Музыка", "ТВ", "Игры", "Система"]

APPS = [
    {"cat": "Фильмы", "name": "Kodi", "source": "Debian", "kind": "apt", "pkg": "kodi"},
    {"cat": "Фильмы", "name": "VLC", "source": "Debian", "kind": "apt", "pkg": "vlc"},
    {"cat": "Фильмы", "name": "SMPlayer", "source": "Debian", "kind": "apt", "pkg": "smplayer"},
    {"cat": "Фильмы", "name": "FreeTube", "source": "Flathub", "kind": "flatpak", "pkg": "io.freetubeapp.FreeTube"},
    {"cat": "Фильмы", "name": "Google Chrome (DRM)", "source": "Google", "kind": "apt", "pkg": "google-chrome-stable"},
    {"cat": "Музыка", "name": "Яндекс Музыка", "source": "Официальный deb", "kind": "script", "pkg": "/opt/DebTv/scripts/install_yandex_music.sh"},
    {"cat": "Музыка", "name": "YouTube Music Desktop", "source": "Flathub", "kind": "flatpak", "pkg": "app.ytmdesktop.ytmdesktop"},
    {"cat": "Музыка", "name": "Strawberry", "source": "Debian", "kind": "apt", "pkg": "strawberry"},
    {"cat": "Музыка", "name": "Audacious", "source": "Debian", "kind": "apt", "pkg": "audacious"},
    {"cat": "ТВ", "name": "MPV", "source": "Debian", "kind": "apt", "pkg": "mpv"},
    {"cat": "ТВ", "name": "Celluloid", "source": "Debian", "kind": "apt", "pkg": "celluloid"},
    {"cat": "ТВ", "name": "IPTVnator", "source": "GitHub deb", "kind": "script", "pkg": "/opt/DebTv/scripts/install_iptvnator.sh"},
    {"cat": "Игры", "name": "RetroArch", "source": "Debian", "kind": "apt", "pkg": "retroarch"},
    {"cat": "Игры", "name": "Ядро SNES", "source": "Debian", "kind": "apt", "pkg": "libretro-snes9x"},
    {"cat": "Игры", "name": "Ядро NES", "source": "Debian", "kind": "apt", "pkg": "libretro-nestopia"},
    {"cat": "Игры", "name": "Ядро GBA", "source": "Debian", "kind": "apt", "pkg": "libretro-mgba"},
    {"cat": "Игры", "name": "Ядро Sega", "source": "Debian", "kind": "apt", "pkg": "libretro-genesisplusgx"},
    {"cat": "Игры", "name": "Ядро PlayStation", "source": "Debian", "kind": "apt", "pkg": "libretro-pcsx-rearmed"},
    {"cat": "Игры", "name": "SuperTux", "source": "Debian", "kind": "apt", "pkg": "supertux"},
    {"cat": "Игры", "name": "Neverball", "source": "Debian", "kind": "apt", "pkg": "neverball"},
    {"cat": "Игры", "name": "Pingus", "source": "Debian", "kind": "apt", "pkg": "pingus"},
    {"cat": "Игры", "name": "Frozen Bubble", "source": "Debian", "kind": "apt", "pkg": "frozen-bubble"},
    {"cat": "Игры", "name": "Wesnoth", "source": "Debian", "kind": "apt", "pkg": "wesnoth"},
    {"cat": "Игры", "name": "ScummVM", "source": "Debian", "kind": "apt", "pkg": "scummvm"},
    {"cat": "Игры", "name": "DOSBox", "source": "Debian", "kind": "apt", "pkg": "dosbox"},
    {"cat": "Игры", "name": "Flare", "source": "Debian", "kind": "apt", "pkg": "flare-game"},
    {"cat": "Система", "name": "Flathub (подключить)", "source": "Flatpak", "kind": "flathub", "pkg": "flathub"},
    {"cat": "Система", "name": "Firefox ESR", "source": "Debian", "kind": "apt", "pkg": "firefox-esr"},
    {"cat": "Система", "name": "Chromium", "source": "Debian", "kind": "apt", "pkg": "chromium"},
]


class StoreDialog(QDialog):
    def __init__(self, parent=None):
        super().__init__(parent)
        self.setWindowTitle("Магазин DebTv")
        self.setWindowFlags(Qt.WindowType.FramelessWindowHint | Qt.WindowType.Dialog)
        self.showFullScreen()
        self.visible = []
        self.updates = []
        self.installed = _installed_packages()
        self._proc = None

        root = QVBoxLayout(self)
        title = QLabel("Магазин")
        title.setObjectName("accent")
        root.addWidget(title)

        self.search = QLineEdit()
        self.search.setPlaceholderText("Поиск по вкладке и репозиториям")
        self.search.returnPressed.connect(self.run_search)
        root.addWidget(self.search)

        self.tabs = QTabWidget()
        self.lists = {}
        for cat in CATS:
            page, listing = self._page()
            self.lists[cat] = listing
            self.tabs.addTab(page, cat)
        updates_page, self.update_list = self._page()
        self.tabs.addTab(updates_page, "Обновления")
        jobs_page = QWidget()
        jobs_lay = QVBoxLayout(jobs_page)
        self.jobs = QLabel("Фон ещё ничего не делал")
        self.jobs.setWordWrap(True)
        self.jobs.setAlignment(Qt.AlignmentFlag.AlignTop)
        jobs_lay.addWidget(self.jobs)
        self.tabs.addTab(jobs_page, "Загрузки")
        self.tabs.currentChanged.connect(self._tab_changed)
        root.addWidget(self.tabs, 1)

        row = QHBoxLayout()
        self.action = QPushButton("Установить в фоне")
        self.action.setFixedHeight(64)
        self.action.clicked.connect(self.install_selected)
        refresh = QPushButton("Проверить обновления")
        refresh.setFixedHeight(64)
        refresh.clicked.connect(self.refresh_updates)
        row.addWidget(self.action)
        row.addWidget(refresh)
        root.addLayout(row)

        self.status = QLabel("")
        self.status.setObjectName("hint")
        root.addWidget(self.status)

        self._fill_categories()
        self._tab_changed(0)
        timer = QTimer(self)
        timer.timeout.connect(self._poll)
        timer.start(1500)
        self._poll()

    def _page(self):
        page = QWidget()
        lay = QVBoxLayout(page)
        listing = QListWidget()
        listing.setFont(QFont("Arial", 18))
        lay.addWidget(listing)
        return page, listing

    def _fill_categories(self):
        for cat in CATS:
            listing = self.lists[cat]
            listing.clear()
            for app in APPS:
                if app["cat"] != cat:
                    continue
                mark = "установлено" if app["kind"] == "apt" and app["pkg"] in self.installed else app["source"]
                listing.addItem(f"{app['name']}   —   {mark}")

    def current_cat(self):
        index = self.tabs.currentIndex()
        if 0 <= index < len(CATS):
            return CATS[index]
        return None

    def run_search(self):
        cat = self.current_cat()
        listing = self.lists.get(cat)
        if listing is None:
            return
        query = self.search.text().strip()
        if len(query) < 2:
            self._fill_categories()
            self.visible = [app for app in APPS if app["cat"] == cat]
            return
        folded = query.lower()
        own = [app for app in APPS if app["cat"] == cat and folded in (app["name"] + app["pkg"]).lower()]
        seen = {(app["kind"], app["pkg"]) for app in own}
        extra = []
        for app in repo_search(query):
            if app.get("cat") not in (None, cat):
                continue
            key = (app["kind"], app["pkg"])
            if key in seen:
                continue
            seen.add(key)
            extra.append(app)
        self.visible = own + extra
        listing.clear()
        if not self.visible:
            listing.addItem("Ничего не нашлось")
            return
        for app in self.visible:
            listing.addItem(f"{app['name']}   —   {app['source']}")
        listing.setCurrentRow(0)

    def _tab_changed(self, index):
        self.search.clear()
        if index < len(CATS):
            self.visible = [app for app in APPS if app["cat"] == CATS[index]]
            self.action.setText("Установить в фоне")
            self._fill_categories()
        elif self.tabs.tabText(index) == "Обновления":
            self.visible = self.updates
            self.action.setText("Обновить в фоне")
            if not self.updates:
                self.refresh_updates()
        else:
            self.action.setText("Обновить всё в фоне")

    def refresh_updates(self):
        if self._proc is not None and self._proc.state() != QProcess.ProcessState.NotRunning:
            return
        self.status.setText("Смотрю, есть ли обновления…")
        self._proc = QProcess(self)
        self._proc.finished.connect(self._updates_ready)
        self._proc.start("bash", ["-lc", "apt list --upgradable 2>/dev/null | awk 'NR>1 && NF{print}'"])

    def _updates_ready(self):
        text = bytes(self._proc.readAllStandardOutput()).decode("utf-8", "replace")
        self.updates = []
        self.update_list.clear()
        for line in text.splitlines():
            pkg = line.split("/", 1)[0].strip()
            if not pkg:
                continue
            self.updates.append({"name": line.strip(), "source": "Debian", "kind": "upgrade-one", "pkg": pkg})
            self.update_list.addItem(line.strip())
        if not self.updates:
            self.update_list.addItem("Обновлений пакетов нет")
        else:
            self.status.setText(f"Есть обновления: {len(self.updates)}. Их можно поставить в фоне.")
        if self.tabs.tabText(self.tabs.currentIndex()) == "Обновления":
            self.visible = self.updates

    def install_selected(self):
        name = self.tabs.tabText(self.tabs.currentIndex())
        if name == "Загрузки":
            start_job("upgrade")
            self.status.setText("Обновление всего запущено в фоне")
            return
        if name == "Обновления":
            row = self.update_list.currentRow()
            if self.updates and 0 <= row < len(self.updates):
                app = self.updates[row]
                start_job(app["kind"], app["pkg"])
                self.status.setText(f"В фоне: {app['pkg']}")
            else:
                start_job("upgrade")
                self.status.setText("Обновление всего запущено в фоне")
            return
        listing = self.lists.get(name)
        if listing is None:
            return
        row = listing.currentRow()
        if not (0 <= row < len(self.visible)):
            return
        app = self.visible[row]
        start_job(app["kind"], app["pkg"])
        self.status.setText(f"В фоне: {app['name']}")

    def _poll(self):
        text = status_text() or "фон свободен"
        self.status.setText(text)
        if self.tabs.tabText(self.tabs.currentIndex()) == "Загрузки":
            self.jobs.setText(log_tail() or "Журнал пуст")

    def keyPressEvent(self, event):
        if event.key() == Qt.Key.Key_Escape:
            self.close()
            return
        if self.search.hasFocus():
            super().keyPressEvent(event)
            return
        if event.key() == Qt.Key.Key_Left:
            self.tabs.setCurrentIndex((self.tabs.currentIndex() - 1) % self.tabs.count())
            return
        if event.key() == Qt.Key.Key_Right:
            self.tabs.setCurrentIndex((self.tabs.currentIndex() + 1) % self.tabs.count())
            return
        if event.key() in (Qt.Key.Key_Return, Qt.Key.Key_Enter):
            self.install_selected()
            return
        super().keyPressEvent(event)


def _installed_packages():
    try:
        out = subprocess.check_output(["dpkg-query", "-W", "-f", "${Package}\\n"], text=True, timeout=8)
    except Exception:
        return set()
    return set(out.splitlines())


def repo_search(query):
    found = []
    seen = set()
    folded = query.lower()
    for app in APPS:
        if folded in app["name"].lower() or folded in app["pkg"].lower():
            found.append(app)
            seen.add((app["kind"], app["pkg"]))
    try:
        out = subprocess.check_output(["apt-cache", "search", "--names-only", query], text=True, timeout=25)
    except Exception:
        try:
            out = subprocess.check_output(["apt-cache", "search", query], text=True, timeout=25)
        except Exception:
            out = ""
    for line in out.splitlines():
        if " - " not in line:
            continue
        pkg, desc = line.split(" - ", 1)
        pkg = pkg.strip()
        if not pkg or folded not in (pkg + " " + desc).lower():
            continue
        if ("apt", pkg) in seen:
            continue
        seen.add(("apt", pkg))
        found.append({
            "name": f"{pkg} — {desc.strip()[:70]}",
            "source": "Debian",
            "kind": "apt",
            "pkg": pkg,
        })
        if len(found) >= 40:
            return found
    try:
        flat = subprocess.check_output(
            ["flatpak", "search", "--columns=application,name", query],
            text=True, timeout=30,
        )
    except Exception:
        flat = ""
    for line in flat.splitlines():
        parts = line.split("\t")
        if len(parts) < 2 or parts[0] in {"", "Application"}:
            continue
        if ("flatpak", parts[0]) in seen:
            continue
        seen.add(("flatpak", parts[0]))
        found.append({"name": parts[1], "source": "Flathub", "kind": "flatpak", "pkg": parts[0]})
        if len(found) >= 40:
            break
    return found
