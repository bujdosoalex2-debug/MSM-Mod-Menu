#!/usr/bin/env python3
"""Safely open a GameBanana mod page for manual review.

Automatic installation or patching of My Singing Monsters is intentionally not
performed. Review the mod's compatibility and installation instructions on
GameBanana and use only supported installation methods.
"""

from __future__ import annotations

import re
import sys
import webbrowser
from urllib.parse import urlparse

GAMEBANANA_HOSTS = {"gamebanana.com", "www.gamebanana.com"}


def is_gamebanana_url(value: str) -> bool:
    parsed = urlparse(value)
    return (
        parsed.scheme == "https"
        and parsed.hostname in GAMEBANANA_HOSTS
        and bool(re.match(r"^/(?:mods|tools|games|search)(?:/|$)", parsed.path))
    )


def main() -> int:
    print("GameBanana Mod Helper")
    print("This helper opens a mod page for manual review; it does not install or patch the game.")
    try:
        url = input("Paste a GameBanana mod page URL: ").strip()
    except EOFError:
        print("No URL provided.")
        return 2

    if not is_gamebanana_url(url):
        print("Enter an https://gamebanana.com/ mod, tool, game, or search URL.")
        return 2
    if not webbrowser.open(url):
        print("Could not open your default browser.")
        return 1
    print("Opened the page. Follow its official instructions and check compatibility before proceeding.")
    return 0


if __name__ == "__main__":
    raise SystemExit(main())
