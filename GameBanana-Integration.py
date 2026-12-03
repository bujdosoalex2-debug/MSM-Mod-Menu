#!/usr/bin/env python3
"""Open a lightweight GameBanana browser with Alt+M.

This utility only opens GameBanana pages in your normal browser. It does not
modify, inject into, or install files into My Singing Monsters.
"""

from __future__ import annotations

import tkinter as tk
import webbrowser
from tkinter import messagebox
from urllib.parse import quote

GAMEBANANA_SEARCH = "https://gamebanana.com/search?query={query}"


def main() -> None:
    root = tk.Tk()
    root.title("GameBanana — My Singing Monsters")
    root.geometry("480x180")

    tk.Label(root, text="Search GameBanana for My Singing Monsters mods:").pack(
        padx=16, pady=(18, 6), anchor="w"
    )
    query = tk.StringVar(value="My Singing Monsters")
    entry = tk.Entry(root, textvariable=query)
    entry.pack(fill="x", padx=16)

    def open_search(_event: object = None) -> str:
        search_term = query.get().strip() or "My Singing Monsters"
        opened = webbrowser.open(GAMEBANANA_SEARCH.format(query=quote(search_term)))
        if not opened:
            messagebox.showerror("Browser error", "Could not open your default browser.")
        return "break"

    tk.Button(root, text="Open GameBanana search", command=open_search).pack(
        padx=16, pady=12, anchor="w"
    )
    tk.Label(
        root,
        text="Shortcut: Alt+M. Mod availability and compatibility are managed on GameBanana.",
        wraplength=440,
        justify="left",
    ).pack(padx=16, anchor="w")

    root.bind_all("<Alt-m>", open_search)
    root.bind_all("<Alt-M>", open_search)
    entry.bind("<Return>", open_search)
    root.mainloop()


if __name__ == "__main__":
    main()
