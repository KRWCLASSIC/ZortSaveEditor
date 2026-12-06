"""Shared helpers for ZortSaveEditor build/clean/clear CLI scripts."""
from __future__ import annotations

import os
import re
import shutil
import subprocess
import sys
from pathlib import Path

ROOT = Path(__file__).resolve().parent.parent
TEMP_DIR = ROOT / ".temp"
DIST_DIR = ROOT / "dist"
CSPROJ = ROOT / "ZortSaveEditor.csproj"
PROPS_FILE = ROOT / "Directory.Build.props"

IS_WINDOWS = sys.platform == "win32"


def _enable_ansi() -> None:
    if IS_WINDOWS:
        os.system("")


_enable_ansi()


class C:
    reset = "\033[0m"
    bold = "\033[1m"
    dim = "\033[2m"
    cyan = "\033[36m"
    green = "\033[32m"
    yellow = "\033[33m"
    red = "\033[31m"


def fail(msg: str, help_cmd: str = "python scripts/build.py help") -> None:
    print(f"{C.red}error:{C.reset} {msg}\nRun {C.cyan}{help_cmd}{C.reset} for usage.", file=sys.stderr)
    sys.exit(1)


def parse_list(
    raw_value: str,
    valid_set: set[str],
    aliases: dict[str, str],
    key_name: str,
    help_cmd: str = "python scripts/build.py help",
) -> set[str]:
    parts = [aliases.get(p, p) for p in (s.strip().lower() for s in raw_value.split(",")) if p]
    if not parts:
        fail(f'Missing value for "{key_name}:".', help_cmd)
    for p in parts:
        if p not in valid_set:
            fail(f'Invalid value "{p}" for "{key_name}:". Allowed: {", ".join(sorted(valid_set))}', help_cmd)
    return set(parts)


def read_default_version() -> str:
    if PROPS_FILE.is_file():
        m = re.search(r"<Version[^>]*>([^<]+)</Version>", PROPS_FILE.read_text(encoding="utf-8"))
        if m:
            return m.group(1).strip()
    return "1.1.0"


def run(cmd: list[str], label: str, *, cwd: Path = ROOT, env: dict[str, str] | None = None) -> None:
    print(f"\n{C.bold}{C.cyan}==> {label}{C.reset}", flush=True)
    try:
        res = subprocess.run(cmd, cwd=str(cwd), env=env)
    except FileNotFoundError as exc:
        fail(f"Failed to launch {cmd[0]}: {exc}")
        return
    if res.returncode != 0:
        sys.exit(res.returncode)


def dir_size_mb(path: Path) -> float:
    if not path.is_dir():
        return 0.0
    total = sum(p.stat().st_size for p in path.rglob("*") if p.is_file())
    return total / (1024 * 1024)


def remove_path(path: Path) -> bool:
    if not path.exists():
        return False
    if path.is_dir():
        shutil.rmtree(path)
    else:
        path.unlink()
    try:
        rel = path.relative_to(ROOT)
    except ValueError:
        rel = path
    print(f"  removed {rel}")
    return True


def find_dirs_by_name(base_dir: Path, target_names: set[str], skip_names: set[str] | None = None) -> list[Path]:
    if not base_dir.exists():
        return []
    skip = skip_names if skip_names is not None else {".git", ".temp", "dist"}
    results: list[Path] = []
    stack = [base_dir]
    while stack:
        cur = stack.pop()
        try:
            entries = list(cur.iterdir())
        except OSError:
            continue
        for entry in entries:
            if not entry.is_dir():
                continue
            if entry.name in target_names:
                results.append(entry)
            elif entry.name not in skip:
                stack.append(entry)
    return results
