"""Запуск магазинной задачи в фоне и чтение её статуса."""

import subprocess
from pathlib import Path

JOB = "/opt/DebTv/scripts/store_job.sh"
STATUS = Path("/home/debtv/.config/debtv/store.status")
LOG = Path("/home/debtv/.config/debtv/store.log")


def start_job(kind, pkg=""):
    subprocess.Popen(
        ["bash", JOB, kind, pkg],
        start_new_session=True,
        stdout=subprocess.DEVNULL,
        stderr=subprocess.DEVNULL,
    )


def status_text():
    try:
        return STATUS.read_text(encoding="utf-8").strip()
    except OSError:
        return ""


def log_tail(lines=25):
    try:
        data = LOG.read_text(encoding="utf-8", errors="replace").splitlines()
    except OSError:
        return ""
    return "\n".join(data[-lines:])
