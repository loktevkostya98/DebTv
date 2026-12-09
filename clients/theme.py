"""Один стиль DebTv: тёмный фон и бирюзовый акцент, как у оболочки."""

QSS = """
QMainWindow, QDialog, QWidget#splash {
    background: qlineargradient(x1:0, y1:0, x2:1, y2:1,
        stop:0 #05060f, stop:0.42 #0a0822, stop:1 #140821);
    color: #ffffff;
}
QWidget { color: #ffffff; font-family: "DejaVu Sans"; }
QLabel { background: transparent; color: #ffffff; }
QLabel#accent {
    color: #00ffff;
    font-size: 34px;
    font-weight: 700;
}
QLabel#logo {
    color: #00ffff;
    font-size: 72px;
    font-weight: 700;
}
QLabel#hint { color: #8d93a8; }
QLineEdit {
    background: #10182a;
    border: 2px solid #1d4e89;
    border-radius: 12px;
    padding: 10px 14px;
    color: #ffffff;
    selection-background-color: #00ffff;
    selection-color: #05060f;
}
QLineEdit:focus { border: 2px solid #00ffff; }
QPushButton {
    background: #10182a;
    border: 2px solid #1d4e89;
    border-radius: 12px;
    color: #ffffff;
    padding: 12px 18px;
    font-weight: 700;
}
QPushButton:hover, QPushButton:focus {
    background: #16324f;
    border: 2px solid #00ffff;
    color: #00ffff;
}
QListWidget, QComboBox {
    background: #10182a;
    color: #ffffff;
    border: 2px solid #1d4e89;
    border-radius: 12px;
}
QListWidget { font-size: 18px; outline: 0; }
QListWidget::item { padding: 10px 12px; }
QListWidget::item:selected, QListWidget::item:focus {
    background: #16324f;
    color: #00ffff;
}
QComboBox QAbstractItemView {
    background: #10182a;
    color: #ffffff;
    selection-background-color: #16324f;
    selection-color: #00ffff;
}
QCheckBox, QRadioButton { spacing: 8px; }
QGroupBox {
    border: 2px solid #1d4e89;
    border-radius: 12px;
    margin-top: 14px;
    padding: 12px;
}
QGroupBox::title { color: #00ffff; }
QSlider::groove:horizontal {
    height: 6px;
    background: #1d4e89;
    border-radius: 3px;
}
QSlider::handle:horizontal {
    width: 18px;
    margin: -6px 0;
    background: #00ffff;
    border-radius: 9px;
}
QPlainTextEdit, QTextEdit {
    background: #10182a;
    color: #ffffff;
    border: 2px solid #1d4e89;
    border-radius: 12px;
    padding: 8px;
}
QScrollArea { background: transparent; border: none; }
QTabWidget::pane {
    border: 2px solid #1d4e89;
    border-radius: 12px;
    background: transparent;
}
QTabBar::tab {
    background: #10182a;
    color: #ffffff;
    padding: 8px 14px;
    margin: 3px;
    border: 2px solid #1d4e89;
    border-radius: 10px;
}
QTabBar::tab:selected {
    background: #00ffff;
    color: #05060f;
    border: 2px solid #00ffff;
}
"""


def boot(app):
    app.setStyle("Fusion")
    app.setStyleSheet(QSS)
