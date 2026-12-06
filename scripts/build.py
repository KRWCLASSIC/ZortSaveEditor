#!/usr/bin/env python3
"""Unified ZortSaveEditor build CLI (Webmera/SharpCam-style key:value selectors)."""
from __future__ import annotations

import shutil
import sys
import time
from pathlib import Path

from _common import (
    C,
    CSPROJ,
    DIST_DIR,
    dir_size_mb,
    fail,
    parse_list,
    read_default_version,
    run,
)

VALID_MODE = {"all", "self-contained", "raw"}
VALID_CONF = {"release", "debug", "all"}

MODE_ALIASES = {
    "both": "all",
    "sc": "self-contained",
    "selfcontained": "self-contained",
    "standalone": "self-contained",
    "fd": "raw",
    "framework-dependent": "raw",
    "framework": "raw",
}
CONF_ALIASES = {"rel": "release", "dbg": "debug", "both": "all"}


def print_help() -> None:
    default_ver = read_default_version()
    print(f"""
{C.bold}{C.cyan}ZortSaveEditor Build CLI{C.reset}

{C.bold}Scripts:{C.reset}
  {C.green}python scripts/build.py{C.reset}  Build self-contained (compressed) and/or raw (.NET 10 system runtime) packages
  {C.green}python scripts/clean.py{C.reset}  Remove dist/ and bin/ while keeping .temp/artifacts/obj warm
  {C.green}python scripts/clear.py{C.reset}  Deep-wipe dist/, .temp/, legacy publish/, and stray bin/obj

{C.bold}Build Usage:{C.reset}
  {C.green}python scripts/build.py{C.reset} {C.dim}[mode:<val>] [conf:<val>] [version:<x.y.z>]{C.reset}

{C.bold}Selectors {C.dim}(comma-separated lists supported){C.reset}{C.bold}:{C.reset}
  {C.cyan}mode:{C.reset}     all {C.dim}(both){C.reset} | self-contained {C.dim}(sc){C.reset} | raw {C.dim}(fd){C.reset}    {C.dim}(default: all){C.reset}
  {C.cyan}conf:{C.reset}     release {C.dim}(rel){C.reset} | debug {C.dim}(dbg){C.reset} | all {C.dim}(both){C.reset}     {C.dim}(default: release){C.reset}
  {C.cyan}version:{C.reset}  SemVer string passed to dotnet publish         {C.dim}(default: {default_ver}){C.reset}

{C.bold}Outputs:{C.reset}
  {C.dim}.temp/artifacts/{C.reset}                             Centralized .NET obj/ and bin/
  {C.dim}dist/<conf>/self-contained/win-x64/{C.reset}          Compressed self-contained zse.exe + lib/
  {C.dim}dist/<conf>/raw/win-x64/{C.reset}                     Framework-dependent zse.exe + lib/ (requires .NET 10 runtime)

{C.bold}Examples:{C.reset}
  {C.dim}python scripts/build.py{C.reset}                      Release build of both self-contained and raw
  {C.dim}python scripts/build.py mode:raw{C.reset}             Release raw build only
  {C.dim}python scripts/build.py mode:sc conf:debug{C.reset}   Debug self-contained build
  {C.dim}python scripts/build.py version:1.1.0{C.reset}        Release builds stamped with version 1.1.0
""")


def publish_variant(conf: str, mode: str, version: str | None) -> Path:
    tier = conf.lower()
    rid = "win-x64"
    self_contained = mode == "self-contained"
    out_dir = DIST_DIR / tier / mode / rid

    if out_dir.exists():
        shutil.rmtree(out_dir)
    out_dir.mkdir(parents=True, exist_ok=True)

    cmd = [
        "dotnet",
        "publish",
        str(CSPROJ),
        "-c",
        conf,
        "-r",
        rid,
        "--self-contained",
        "true" if self_contained else "false",
        "-o",
        str(out_dir),
    ]
    if version:
        cmd.append(f"-p:Version={version}")

    desc = "self-contained (compressed)" if self_contained else "raw (framework-dependent .NET 10)"
    run(cmd, f"Publish ZortSaveEditor [{desc}, {conf}] -> dist/{tier}/{mode}/{rid}")
    return out_dir


def main(argv: list[str]) -> None:
    if any(a in ("help", "--help", "-h") for a in argv):
        print_help()
        return

    mode_set: set[str] = {"all"}
    conf_set: set[str] = {"release"}
    version: str | None = None

    for arg in argv:
        if ":" not in arg:
            fail(f'Unknown argument "{arg}". Expected key:value (e.g. mode:raw conf:release).')
        key, val = arg.split(":", 1)
        key = key.lower()
        if key in ("mode", "m", "variant", "target", "t"):
            mode_set = parse_list(val, VALID_MODE, MODE_ALIASES, "mode")
        elif key in ("conf", "config", "c"):
            conf_set = parse_list(val, VALID_CONF, CONF_ALIASES, "conf")
        elif key in ("version", "v"):
            if not val.strip():
                fail('Missing value for "version:".')
            version = val.strip()
        else:
            fail(f'Unknown option "{key}:". Allowed keys: mode, conf, version.')

    modes = ["self-contained", "raw"] if "all" in mode_set else [m for m in ("self-contained", "raw") if m in mode_set]
    confs = ["Release", "Debug"] if "all" in conf_set else [("Debug" if c == "debug" else "Release") for c in ("release", "debug") if c in conf_set]

    ver_desc = version or read_default_version()
    print(
        f"{C.bold}ZortSaveEditor Build Plan:{C.reset} "
        f"{C.dim}mode={','.join(modes)}  conf={','.join(c.lower() for c in confs)}  version={ver_desc}{C.reset}",
        flush=True,
    )

    started = time.monotonic()
    outputs: list[tuple[str, Path]] = []

    for conf in confs:
        for mode in modes:
            out_dir = publish_variant(conf, mode, version)
            outputs.append((f"{conf.lower()}/{mode}", out_dir))

    elapsed = time.monotonic() - started
    print(f"\n{C.green}{C.bold}Build complete{C.reset} {C.dim}({elapsed:.1f}s){C.reset}")
    for label, out_dir in outputs:
        exe = out_dir / "zse.exe"
        exe_mb = (exe.stat().st_size / (1024 * 1024)) if exe.is_file() else 0.0
        tot_mb = dir_size_mb(out_dir)
        print(f"  {C.cyan}{label:<24}{C.reset} zse.exe {exe_mb:5.2f} MiB  |  total {tot_mb:5.2f} MiB  -> {C.dim}{out_dir}{C.reset}")


if __name__ == "__main__":
    main(sys.argv[1:])
