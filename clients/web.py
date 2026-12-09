"""Запуск сайтов в Chromium/Chrome с профилем аккаунта DebTv."""

import os
import shutil
import subprocess
from pathlib import Path


def profile_browser_dir():
    profile = os.environ.get("DEBTV_PROFILE", "default")
    path = Path.home() / ".config" / "debtv" / "browsers" / profile
    path.mkdir(parents=True, exist_ok=True)
    return path


def open_web(url, drm=False):
    data = profile_browser_dir()
    if drm and shutil.which("google-chrome"):
        browser = "google-chrome"
    elif shutil.which("chromium"):
        browser = "chromium"
    elif shutil.which("chromium-browser"):
        browser = "chromium-browser"
    elif shutil.which("google-chrome"):
        browser = "google-chrome"
    else:
        raise FileNotFoundError("Нет chromium или google-chrome")
    subprocess.Popen([
        browser,
        f"--user-data-dir={data}",
        "--kiosk",
        "--no-first-run",
        "--disable-translate",
        "--password-store=basic",
        f"--app={url}",
    ])
