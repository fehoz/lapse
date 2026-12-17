#!/usr/bin/env python3
"""lapse - a stopwatch with lap and split times."""
import json
import os
import sys
import time
import tkinter as tk
from tkinter import ttk

NAME = "lapse"


def config_dir():
    if sys.platform.startswith("win"):
        base = os.environ.get("APPDATA") or os.path.expanduser("~")
    else:
        base = os.path.join(os.path.expanduser("~"), ".config")
    path = os.path.join(base, NAME)
    os.makedirs(path, exist_ok=True)
    return path


def fmt(seconds):
    seconds = max(0.0, seconds)
    cs = int(round(seconds * 100))
    h, rest = divmod(cs, 360000)
    m, rest = divmod(rest, 6000)
    s, c = divmod(rest, 100)
    if h:
        return "%d:%02d:%02d.%02d" % (h, m, s, c)
    return "%02d:%02d.%02d" % (m, s, c)


class Lapse:
    def __init__(self, root):
        self.root = root
        root.title("lapse")
        root.minsize(380, 420)
        root.protocol("WM_DELETE_WINDOW", self.quit)
        self.running = False
        self.started_at = 0.0
        self.elapsed_before = 0.0
        self.splits = []  # cumulative elapsed at each lap press

        self.big = tk.StringVar(value=fmt(0))
        tk.Label(root, textvariable=self.big, font=("Courier", 44, "bold")).pack(pady=(16, 6))
        bar = tk.Frame(root)
        bar.pack()
        self.go = tk.Button(bar, text="Start (Space)", width=13, command=self.toggle)
        self.go.grid(row=0, column=0, padx=3)
        tk.Button(bar, text="Lap (L)", width=8, command=self.lap).grid(row=0, column=1, padx=3)
        tk.Button(bar, text="Reset (R)", width=8, command=self.reset).grid(row=0, column=2, padx=3)

        cols = ("n", "lap", "split")
        self.tree = ttk.Treeview(root, columns=cols, show="headings", height=10)
        for c, label, w in (("n", "#", 40), ("lap", "Lap time", 140), ("split", "Split (total)", 140)):
            self.tree.heading(c, text=label)
            self.tree.column(c, width=w, anchor="center")
        self.tree.tag_configure("best", foreground="#1e8e3e")
        self.tree.tag_configure("worst", foreground="#c0392b")
        self.tree.pack(fill="both", expand=True, padx=12, pady=10)

        foot = tk.Frame(root)
        foot.pack(fill="x", padx=12, pady=(0, 10))
        tk.Button(foot, text="Copy laps (Ctrl+C)", command=self.copy_laps).pack(side="left")
        self.status = tk.StringVar(value="Ready")
        tk.Label(foot, textvariable=self.status, fg="#666").pack(side="right")

        root.bind("<space>", lambda e: self.toggle())
        root.bind("<Key-l>", lambda e: self.lap())
        root.bind("<Key-r>", lambda e: self.reset())
        root.bind("<Control-c>", lambda e: self.copy_laps())
        root.bind("<Control-q>", lambda e: self.quit())
        self.load()
        self.tick()

    def now(self):
        if self.running:
            return self.elapsed_before + (time.monotonic() - self.started_at)
        return self.elapsed_before

    def toggle(self):
        if self.running:
            self.elapsed_before = self.now()
            self.running = False
            self.go.config(text="Resume (Space)")
        else:
            self.started_at = time.monotonic()
            self.running = True
            self.go.config(text="Stop (Space)")
        self.status.set("Running" if self.running else "Stopped")

    def lap(self):
        if not self.running:
            self.status.set("Start the clock first")
            return
        self.splits.append(self.now())
        self.redraw()

    def reset(self):
        self.running = False
        self.elapsed_before = 0.0
        self.splits = []
        self.go.config(text="Start (Space)")
        self.status.set("Cleared")
        self.redraw()

    def lap_times(self):
        prev = 0.0
        out = []
        for s in self.splits:
            out.append(s - prev)
            prev = s
        return out

    def redraw(self):
        self.tree.delete(*self.tree.get_children())
        laps = self.lap_times()
        best = min(laps) if len(laps) > 1 else None
        worst = max(laps) if len(laps) > 1 else None
        for i, (lp, sp) in enumerate(zip(laps, self.splits), 1):
            tag = ("best",) if lp == best else ("worst",) if lp == worst else ()
            self.tree.insert("", 0, values=(i, fmt(lp), fmt(sp)), tags=tag)
        self.save()

    def copy_laps(self):
        if not self.splits:
            self.status.set("No laps to copy")
            return
        lines = ["#\tLap\tSplit"]
        for i, (lp, sp) in enumerate(zip(self.lap_times(), self.splits), 1):
            lines.append("%d\t%s\t%s" % (i, fmt(lp), fmt(sp)))
        self.root.clipboard_clear()
        self.root.clipboard_append("\n".join(lines))
        self.status.set("Copied %d laps" % len(self.splits))

    def tick(self):
        self.big.set(fmt(self.now()))
        self.root.after(30, self.tick)

    def path(self):
        return os.path.join(config_dir(), "laps.json")

    def save(self):
        try:
            with open(self.path(), "w", encoding="utf-8") as fh:
                json.dump({"splits": self.splits}, fh)
        except OSError:
            pass

    def load(self):
        try:
            with open(self.path(), "r", encoding="utf-8") as fh:
                data = json.load(fh)
            splits = [float(x) for x in data.get("splits", [])]
            self.splits = splits
            if splits:
                self.elapsed_before = splits[-1]
                self.go.config(text="Resume (Space)")
            self.redraw()
        except (OSError, ValueError, TypeError, AttributeError):
            self.splits = []

    def quit(self):
        self.save()
        self.root.destroy()


def main(_autoclose_ms=None):
    root = tk.Tk()
    Lapse(root)
    if _autoclose_ms:
        root.after(_autoclose_ms, root.destroy)
    root.mainloop()


if __name__ == "__main__":
    main()
