#!/usr/bin/env python3
"""Launch an installed My Singing Monsters app detected by the scanner.

This opens the normal Steam game or Android launcher activity. It does not
modify, inject into, or otherwise interact with game memory or app data.
"""

from __future__ import annotations

import shutil
import subprocess
import sys
import webbrowser

import scan_my_singing_monsters as scanner


def launch_steam() -> bool:
    """Ask Steam to launch My Singing Monsters using its standard app URI."""
    try:
        opened = webbrowser.open(f"steam://run/{scanner.STEAM_APP_ID}")
    except (OSError, webbrowser.Error):
        return False
    return bool(opened)


def launch_android(device: str) -> bool:
    """Launch the package's normal Android launcher activity through adb."""
    adb = shutil.which("adb")
    if not adb:
        print("adb is no longer available on PATH.")
        return False

    try:
        result = subprocess.run(
            [
                adb,
                "-s",
                device,
                "shell",
                "monkey",
                "-p",
                scanner.ANDROID_PACKAGE,
                "-c",
                "android.intent.category.LAUNCHER",
                "1",
            ],
            capture_output=True,
            text=True,
            timeout=20,
            check=False,
        )
    except (OSError, subprocess.TimeoutExpired) as error:
        print(f"Could not launch the Android app: {error}")
        return False

    if result.returncode != 0:
        message = result.stderr.strip() or result.stdout.strip() or "adb returned an error"
        print(f"Could not launch the Android app: {message}")
        return False
    return True


def main() -> int:
    steam_found, _ = scanner.scan_steam()
    android_status, android_devices = scanner.scan_android()

    options: list[tuple[str, str]] = []
    if steam_found:
        options.append(("Steam (PC)", "steam"))
    if android_status == "found":
        options.extend((f"Android device {device}", device) for device in android_devices)

    if not options:
        print("My Singing Monsters was not found on PC or an authorized Android device.")
        print("Run scan_my_singing_monsters.py for scan details and setup guidance.")
        return 1

    print("Detected My Singing Monsters installation(s):")
    for index, (label, _) in enumerate(options, start=1):
        print(f"  {index}. {label}")

    if len(options) == 1:
        selected = 0
    else:
        try:
            answer = input("Choose an installation to launch (number): ").strip()
            selected = int(answer) - 1
        except (ValueError, EOFError):
            print("Please enter a valid option number.")
            return 2
        if not 0 <= selected < len(options):
            print("That option number is out of range.")
            return 2

    label, target = options[selected]
    if target == "steam":
        if not launch_steam():
            print("Could not open Steam. Make sure Steam is installed and available.")
            return 1
    elif not launch_android(target):
        return 1

    print(f"Opened My Singing Monsters on {label}.")
    return 0


if __name__ == "__main__":
    raise SystemExit(main())
