#!/usr/bin/env python3
"""Detect local My Singing Monsters installs from Steam or an ADB-connected Android device.

Android detection requires Android Debug Bridge (adb) and a connected device with
USB debugging enabled and authorized. This script only reads local install metadata.
"""

from __future__ import annotations

import os
import re
import shutil
import subprocess
import sys
from pathlib import Path

STEAM_APP_ID = "821807"
ANDROID_PACKAGE = "com.bigbluebubble.singingmonsters.full"


def steam_roots() -> list[Path]:
    """Return likely Steam installation roots for the current desktop OS."""
    candidates: list[Path] = []
    if os.environ.get("STEAM_DIR"):
        candidates.append(Path(os.environ["STEAM_DIR"]).expanduser())

    home = Path.home()
    if sys.platform == "win32":
        for variable in ("ProgramFiles(x86)", "ProgramFiles", "LOCALAPPDATA"):
            base = os.environ.get(variable)
            if base:
                candidates.append(Path(base) / "Steam")
    elif sys.platform == "darwin":
        candidates.append(home / "Library/Application Support/Steam")
    else:
        candidates.extend(
            [home / ".steam/steam", home / ".steam/root", home / ".local/share/Steam"]
        )

    roots: list[Path] = []
    seen: set[str] = set()
    for candidate in candidates:
        try:
            normalized = str(candidate.expanduser().resolve())
        except OSError:
            normalized = str(candidate.expanduser())
        if normalized not in seen and Path(normalized).is_dir():
            seen.add(normalized)
            roots.append(Path(normalized))
    return roots


def steam_libraries(roots: list[Path]) -> list[Path]:
    """Find Steam library folders, including libraries listed in libraryfolders.vdf."""
    libraries: list[Path] = []
    seen: set[str] = set()

    def add(path: Path) -> None:
        try:
            normalized = str(path.expanduser().resolve())
        except OSError:
            normalized = str(path.expanduser())
        if normalized not in seen:
            seen.add(normalized)
            libraries.append(Path(normalized))

    for root in roots:
        add(root / "steamapps")
        config = root / "steamapps" / "libraryfolders.vdf"
        try:
            content = config.read_text(encoding="utf-8", errors="replace")
        except OSError:
            continue
        # Supports the current VDF format ("path" entries) and older numbered entries.
        for match in re.finditer(r'"path"\s*"((?:\\.|[^"\\])*)"', content):
            raw_path = match.group(1).replace(r"\\", "\\").replace(r'\"', '"')
            add(Path(raw_path) / "steamapps")
        for match in re.finditer(r'"\d+"\s*"((?:[A-Za-z]:\\|/)[^"\\]*(?:\\.[^"\\]*)*)"', content):
            raw_path = match.group(1).replace(r"\\", "\\").replace(r'\"', '"')
            add(Path(raw_path) / "steamapps")
    return libraries


def scan_steam() -> tuple[bool, list[str]]:
    roots = steam_roots()
    details: list[str] = []
    for library in steam_libraries(roots):
        manifest = library / f"appmanifest_{STEAM_APP_ID}.acf"
        try:
            content = manifest.read_text(encoding="utf-8", errors="replace")
        except OSError:
            continue
        if re.search(r'"appid"\s*"' + re.escape(STEAM_APP_ID) + r'"', content):
            details.append(str(manifest))
    return bool(details), details


def scan_android() -> tuple[str, list[str]]:
    """Return (status, devices) for Android devices reachable through adb."""
    adb = shutil.which("adb")
    if not adb:
        return "adb-not-found", []

    try:
        devices_result = subprocess.run(
            [adb, "devices"], capture_output=True, text=True, timeout=10, check=False
        )
    except (OSError, subprocess.TimeoutExpired):
        return "adb-error", []
    if devices_result.returncode != 0:
        return "adb-error", []

    devices = [
        line.split()[0]
        for line in devices_result.stdout.splitlines()[1:]
        if len(line.split()) >= 2 and line.split()[1] == "device"
    ]
    if not devices:
        return "no-authorized-device", []

    found_on: list[str] = []
    for device in devices:
        try:
            result = subprocess.run(
                [adb, "-s", device, "shell", "pm", "list", "packages", ANDROID_PACKAGE],
                capture_output=True,
                text=True,
                timeout=20,
                check=False,
            )
        except (OSError, subprocess.TimeoutExpired):
            continue
        if result.returncode == 0 and any(
            line.strip() == f"package:{ANDROID_PACKAGE}"
            for line in result.stdout.splitlines()
        ):
            found_on.append(device)
    return ("found" if found_on else "not-found"), found_on


def main() -> int:
    steam_found, steam_locations = scan_steam()
    android_status, android_devices = scan_android()

    print("My Singing Monsters install scan")
    if steam_found:
        print("Steam (PC): FOUND")
        for location in steam_locations:
            print(f"  {location}")
    else:
        print("Steam (PC): not found")

    if android_status == "found":
        print(f"Google Play / Android: FOUND on {', '.join(android_devices)}")
    elif android_status == "not-found":
        print("Google Play / Android: not found on connected Android device(s)")
    elif android_status == "adb-not-found":
        print("Google Play / Android: not checked (adb is not installed or not on PATH)")
    elif android_status == "no-authorized-device":
        print("Google Play / Android: not checked (no authorized adb device connected)")
    else:
        print("Google Play / Android: could not be checked (adb error)")

    return 0 if steam_found or android_status == "found" else 1


if __name__ == "__main__":
    raise SystemExit(main())
