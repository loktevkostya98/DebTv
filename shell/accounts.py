#!/usr/bin/env python3
"""
DebTv Accounts - простая система аккаунтов как в Android.
"""

import os
import json
from PyQt6.QtWidgets import QDialog, QVBoxLayout, QLabel, QListWidget, QPushButton, QLineEdit
from PyQt6.QtCore import Qt

ACCOUNTS_FILE = "/opt/DebTv/configs/accounts.json"

class AccountDialog(QDialog):
    def __init__(self, parent=None):
        super().__init__(parent)
        self.setWindowTitle("Аккаунты DebTv")
        self.showFullScreen()
        self.setStyleSheet("background: #0a0a1a; color: white;")

        lay = QVBoxLayout(self)
        lay.addWidget(QLabel("Выбери аккаунт"))

        self.list = QListWidget()
        self.load_accounts()
        lay.addWidget(self.list)

        self.new_name = QLineEdit()
        self.new_name.setPlaceholderText("Новый аккаунт")
        lay.addWidget(self.new_name)

        add_btn = QPushButton("Добавить")
        add_btn.clicked.connect(self.add_account)
        lay.addWidget(add_btn)

        select_btn = QPushButton("Войти")
        select_btn.clicked.connect(self.select_account)
        lay.addWidget(select_btn)

    def load_accounts(self):
        if os.path.exists(ACCOUNTS_FILE):
            with open(ACCOUNTS_FILE) as f:
                data = json.load(f)
                self.list.addItems(data.get("accounts", ["Гость"]))
        else:
            self.list.addItem("Гость")

    def add_account(self):
        name = self.new_name.text().strip()
        if name:
            self.list.addItem(name)
            self.save()
            self.new_name.clear()

    def select_account(self):
        item = self.list.currentItem()
        if item:
            print(f"Вошёл как {item.text()}")
            self.accept()

    def save(self):
        accounts = [self.list.item(i).text() for i in range(self.list.count())]
        os.makedirs(os.path.dirname(ACCOUNTS_FILE), exist_ok=True)
        with open(ACCOUNTS_FILE, "w") as f:
            json.dump({"accounts": accounts}, f)

    def keyPressEvent(self, event):
        if event.key() == Qt.Key.Key_Escape:
            self.reject()
