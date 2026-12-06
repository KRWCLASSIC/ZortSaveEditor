#!/usr/bin/env python3
"""Deep-wipe all build outputs, .temp/ caches, legacy publish/, and stray bin/obj."""
from __future__ import annotations

from _common import ROOT, TEMP_DIR, find_dirs_by_name, remove_path
from clean import clean_outputs


def clear_all() -> int:
    removed = clean_outputs()

    for target in (TEMP_DIR, ROOT / "obj"):
        if remove_path(target):
            removed += 1

    for base in (ROOT / "src", ROOT / "scripts"):
        for stray in find_dirs_by_name(base, {"bin", "obj", "__pycache__"}, skip_names={".git"}):
            if remove_path(stray):
                removed += 1

    return removed


if __name__ == "__main__":
    print("Deep clearing all build outputs and caches...")
    count = clear_all()
    print(f"Clear complete ({count} removed)." if count > 0 else "Already clear.")
