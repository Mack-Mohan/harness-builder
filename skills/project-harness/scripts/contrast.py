#!/usr/bin/env python3
"""WCAG 2.x contrast check for colour pairs.

Usage: python3 contrast.py FG:BG [FG:BG ...]     e.g. contrast.py 1F1D1A:FBFAF7 FFFFFF:2F6B4F
Prints the ratio and whether it meets AA for body text (4.5), large text / UI (3.0) and AAA (7.0).
Exit 1 if any pair is below 3.0.
"""
import sys


def lum(hexcol):
    h = hexcol.lstrip("#")
    if len(h) == 3:
        h = "".join(c * 2 for c in h)
    rgb = [int(h[i:i + 2], 16) / 255 for i in (0, 2, 4)]
    lin = [c / 12.92 if c <= 0.04045 else ((c + 0.055) / 1.055) ** 2.4 for c in rgb]
    return 0.2126 * lin[0] + 0.7152 * lin[1] + 0.0722 * lin[2]


worst = 99.0
for pair in sys.argv[1:] or ["000000:FFFFFF"]:
    fg, bg = pair.split(":")
    a, b = sorted((lum(fg), lum(bg)), reverse=True)
    ratio = (a + 0.05) / (b + 0.05)
    worst = min(worst, ratio)
    marks = " ".join(f"{name}:{'yes' if ratio >= t else 'no'}" for name, t in (("AA-body", 4.5), ("AA-large/UI", 3.0), ("AAA", 7.0)))
    print(f"#{fg.lstrip('#').upper()} on #{bg.lstrip('#').upper()}  {ratio:5.2f}:1  {marks}")
sys.exit(1 if worst < 3.0 else 0)
