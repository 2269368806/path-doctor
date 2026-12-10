#!/usr/bin/env python3
"""看 PATH 里哪些是重复的、哪些目录已经不在了。只报告，不改环境变量。"""

from __future__ import annotations

import argparse
import os
import sys
from pathlib import Path


def split_path(raw: str) -> list[str]:
    return [part.strip().strip('"') for part in raw.split(os.pathsep) if part.strip()]


def diagnose(entries: list[str]) -> tuple[list[str], list[str], list[str]]:
    seen: dict[str, str] = {}
    missing = []
    duplicate = []
    files = []
    for entry in entries:
        key = os.path.normcase(os.path.normpath(entry))
        if key in seen:
            duplicate.append(entry)
            continue
        seen[key] = entry
        path = Path(entry)
        if path.is_file():
            files.append(entry)
        elif not path.is_dir():
            missing.append(entry)
    return duplicate, missing, files


def main(argv: list[str] | None = None) -> int:
    parser = argparse.ArgumentParser(description="检查 PATH。不修改。")
    parser.add_argument("--which", choices=["user", "machine", "process"], default="process")
    args = parser.parse_args(argv)
    if args.which == "process":
        raw = os.environ.get("PATH", "")
        label = "当前进程"
    else:
        import winreg

        hive = winreg.HKEY_CURRENT_USER if args.which == "user" else winreg.HKEY_LOCAL_MACHINE
        sub = r"Environment" if args.which == "user" else r"SYSTEM\CurrentControlSet\Control\Session Manager\Environment"
        label = "用户" if args.which == "user" else "系统"
        try:
            with winreg.OpenKey(hive, sub) as key:
                raw, _ = winreg.QueryValueEx(key, "Path")
        except OSError as exc:
            print(f"读不到{label} PATH：{exc}", file=sys.stderr)
            return 2
    entries = split_path(str(raw))
    duplicate, missing, files = diagnose(entries)
    sys.stdout.reconfigure(encoding="utf-8")
    print(f"{label} PATH 共 {len(entries)} 条。")
    print()
    if not duplicate and not missing and not files:
        print("没有重复，也没有指向空目录的条目。")
        return 0
    if duplicate:
        print("重复，排在后面的不会再生效：")
        for item in duplicate:
            print(f"- {item}")
        print()
    if missing:
        print("目录已经不在了：")
        for item in missing:
            print(f"- {item}")
        print()
    if files:
        print("这条指向一个文件，不是目录：")
        for item in files:
            print(f"- {item}")
        print()
    print("只报告。没有改 PATH。")
    return 1


if __name__ == "__main__":
    raise SystemExit(main())
