#!/usr/bin/env python3
"""Аккаунты DebTv как на Android: выбор профиля, PIN, отдельные данные браузера."""

import hashlib
import json
import os
import uuid
from pathlib import Path

from PyQt6.QtCore import Qt
from PyQt6.QtGui import QFont
from PyQt6.QtWidgets import (
    QDialog, QHBoxLayout, QLabel, QLineEdit, QMessageBox,
    QPushButton, QVBoxLayout, QWidget,
)

CONFIG = Path.home() / ".config" / "debtv"
PROFILES = CONFIG / "profiles.json"
COLORS = ["#00aaff", "#ffcc00", "#ff4466", "#44dd88", "#aa66ff", "#ff8844"]


def _load():
    CONFIG.mkdir(parents=True, exist_ok=True)
    if not PROFILES.exists():
        data = {
            "accounts": [{
                "id": "guest",
                "name": "Гость",
                "color": COLORS[0],
                "pin": None,
            }]
        }
        PROFILES.write_text(json.dumps(data, ensure_ascii=False, indent=2), encoding="utf-8")
        return data
    return json.loads(PROFILES.read_text(encoding="utf-8"))


def _save(data):
    CONFIG.mkdir(parents=True, exist_ok=True)
    PROFILES.write_text(json.dumps(data, ensure_ascii=False, indent=2), encoding="utf-8")


def _hash_pin(pin):
    return hashlib.sha256(pin.encode("utf-8")).hexdigest()


def apply_profile(account):
    os.environ["DEBTV_PROFILE"] = account["id"]
    os.environ["DEBTV_PROFILE_NAME"] = account["name"]
    home = CONFIG / "profiles" / account["id"]
    home.mkdir(parents=True, exist_ok=True)


class AccountPicker(QDialog):
    def __init__(self, parent=None):
        super().__init__(parent)
        self.setWindowTitle("Кто смотрит?")
        self.setWindowFlags(Qt.WindowType.FramelessWindowHint | Qt.WindowType.WindowStaysOnTopHint)
        self.showFullScreen()
        self.setStyleSheet("background:#07070f; color:white;")
        self.chosen = None
        self.data = _load()
        self._build()

    def _build(self):
        layout = self.layout()
        if layout is None:
            layout = QVBoxLayout(self)
        self._wipe(layout)
        layout.setAlignment(Qt.AlignmentFlag.AlignCenter)
        layout.setSpacing(28)

        title = QLabel("Кто смотрит?")
        title.setFont(QFont("Arial", 42, QFont.Weight.Bold))
        title.setStyleSheet("color:#00ffff;")
        title.setAlignment(Qt.AlignmentFlag.AlignCenter)
        layout.addWidget(title)

        row_host = QWidget()
        row = QHBoxLayout(row_host)
        row.setSpacing(36)
        row.setAlignment(Qt.AlignmentFlag.AlignCenter)
        for account in self.data["accounts"]:
            row.addWidget(self._avatar(account))
        layout.addWidget(row_host)

        add = QPushButton("Добавить аккаунт")
        add.setFixedSize(320, 64)
        add.setFont(QFont("Arial", 16, QFont.Weight.Bold))
        add.clicked.connect(self._add)
        layout.addWidget(add, alignment=Qt.AlignmentFlag.AlignCenter)

    def _wipe(self, layout):
        while layout.count():
            item = layout.takeAt(0)
            widget = item.widget()
            if widget is not None:
                widget.deleteLater()
            child = item.layout()
            if child is not None:
                self._wipe(child)


    def _avatar(self, account):
        box = QWidget()
        col = QVBoxLayout(box)
        col.setAlignment(Qt.AlignmentFlag.AlignCenter)
        btn = QPushButton(account["name"][:1].upper())
        btn.setFixedSize(140, 140)
        btn.setFont(QFont("Arial", 48, QFont.Weight.Bold))
        btn.setStyleSheet(
            f"background:{account['color']}; color:black; border-radius:70px; border:4px solid #ffffff;"
        )
        btn.clicked.connect(lambda _=False, acc=account: self._pick(acc))
        name = QLabel(account["name"])
        name.setAlignment(Qt.AlignmentFlag.AlignCenter)
        name.setFont(QFont("Arial", 16))
        col.addWidget(btn)
        col.addWidget(name)
        return box

    def _pick(self, account):
        if account.get("pin"):
            pin, ok = _ask_pin(self)
            if not ok:
                return
            if _hash_pin(pin) != account["pin"]:
                QMessageBox.warning(self, "PIN", "Неверный PIN")
                return
        apply_profile(account)
        self.chosen = account
        self.accept()

    def _add(self):
        name, ok = _ask_text(self, "Имя аккаунта")
        if not ok or not name.strip():
            return
        pin, ok_pin = _ask_pin(self, optional=True)
        account = {
            "id": uuid.uuid4().hex[:10],
            "name": name.strip(),
            "color": COLORS[len(self.data["accounts"]) % len(COLORS)],
            "pin": _hash_pin(pin) if ok_pin and pin else None,
        }
        self.data["accounts"].append(account)
        _save(self.data)
        self._build()

    def keyPressEvent(self, event):
        if event.key() == Qt.Key.Key_Escape and self.chosen is None and self.data["accounts"]:
            self._pick(self.data["accounts"][0])
            return
        super().keyPressEvent(event)


def _ask_text(parent, title):
    dlg = QDialog(parent)
    dlg.setWindowTitle(title)
    dlg.setStyleSheet("background:#111122; color:white;")
    lay = QVBoxLayout(dlg)
    lay.addWidget(QLabel(title))
    edit = QLineEdit()
    edit.setFont(QFont("Arial", 18))
    lay.addWidget(edit)
    ok = QPushButton("OK")
    ok.clicked.connect(dlg.accept)
    lay.addWidget(ok)
    edit.returnPressed.connect(dlg.accept)
    accepted = dlg.exec() == QDialog.DialogCode.Accepted
    return edit.text(), accepted


def _ask_pin(parent, optional=False):
    dlg = QDialog(parent)
    dlg.setWindowTitle("PIN")
    dlg.setStyleSheet("background:#111122; color:white;")
    lay = QVBoxLayout(dlg)
    text = "PIN из 4 цифр" if not optional else "PIN из 4 цифр, можно пусто"
    lay.addWidget(QLabel(text))
    edit = QLineEdit()
    edit.setEchoMode(QLineEdit.EchoMode.Password)
    edit.setMaxLength(4)
    edit.setFont(QFont("Arial", 24))
    lay.addWidget(edit)
    ok = QPushButton("OK")
    ok.clicked.connect(dlg.accept)
    lay.addWidget(ok)
    skip = None
    if optional:
        skip = QPushButton("Без PIN")
        skip.clicked.connect(dlg.reject)
        lay.addWidget(skip)
    edit.returnPressed.connect(dlg.accept)
    result = dlg.exec()
    if result != QDialog.DialogCode.Accepted:
        return "", False
    return edit.text().strip(), True


def pick_profile():
    dlg = AccountPicker()
    dlg.exec()
    if dlg.chosen:
        return dlg.chosen
    data = _load()
    apply_profile(data["accounts"][0])
    return data["accounts"][0]
