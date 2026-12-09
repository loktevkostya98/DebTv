#!/usr/bin/env python3
"""Точка входа. Ошибка пишется в лог и остаётся на экране."""

import traceback
from pathlib import Path

LOG = Path.home() / ".config" / "debtv" / "shell.log"


def main():
    LOG.parent.mkdir(parents=True, exist_ok=True)
    try:
        import runpy
        runpy.run_path("/opt/DebTv/shell/xmb.py", run_name="__main__")
    except Exception:
        LOG.write_text(traceback.format_exc(), encoding="utf-8")
        raise


if __name__ == "__main__":
    main()
