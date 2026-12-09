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


TABLET = (
    "Mozilla/5.0 (iPad; CPU OS 17_5 like Mac OS X) "
    "AppleWebKit/605.1.15 (KHTML, like Gecko) Version/17.5 Mobile/15E148 Safari/604.1"
)


def browser_command(url, drm=False, tablet=False):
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
    cmd = [
        browser,
        f"--user-data-dir={data}",
        "--kiosk",
        "--no-first-run",
        "--disable-translate",
        "--password-store=basic",
        "--autoplay-policy=no-user-gesture-required",
    ]
    if tablet:
        cmd.append("--user-agent=" + TABLET)
        cmd.append("--touch-events=enabled")
    cmd.append(f"--app={url}")
    return cmd


def open_web(url, drm=False, tablet=False):
    subprocess.Popen(browser_command(url, drm=drm, tablet=tablet))

