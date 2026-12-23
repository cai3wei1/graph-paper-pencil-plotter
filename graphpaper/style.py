"""Colours, line widths and font lookup."""

from pathlib import Path
import matplotlib.font_manager as fm


PAPER = "#fffdf8"
PENCIL = "#3a3a3a"
PENCIL_LIGHT = "#5a5a5a"
GRID = ["#e8b7a5", "#d9957f", "#c7775e"]
GRID_WIDTHS = [0.10, 0.16, 0.26]


def mm_to_pt(mm):
    return mm * 72.0 / 25.4


def font(size, configured=None):
    candidates = []
    if configured:
        candidates.append(configured)
    candidates += [
        r"C:\Windows\Fonts\simkai.ttf",
        r"C:\Windows\Fonts\STKAITI.TTF",
        r"C:\Windows\Fonts\simsun.ttc",
        r"C:\Windows\Fonts\msyh.ttc",
    ]
    for item in candidates:
        if item and Path(item).exists():
            return fm.FontProperties(fname=item, size=size)
    return fm.FontProperties(size=size)
