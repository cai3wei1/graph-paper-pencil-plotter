"""Print-like three-level millimetre grid."""

from matplotlib.collections import LineCollection
from .style import GRID, GRID_WIDTHS, mm_to_pt


def draw_grid(ax, box):
    left, bottom = box["left"], box["bottom"]
    right, top = left + box["width"], bottom + box["height"]
    offset = box.get("plot_margin", 0.0)
    levels = [[], [], []]
    for i in range(int(round(box["width"])) + 1):
        r = (i - offset) % 10
        level = 2 if abs(r) < 1e-6 else (1 if abs(r - 5) < 1e-6 else 0)
        levels[level].append([(left + i, bottom), (left + i, top)])
    for i in range(int(round(box["height"])) + 1):
        r = (i - offset) % 10
        level = 2 if abs(r) < 1e-6 else (1 if abs(r - 5) < 1e-6 else 0)
        levels[level].append([(left, bottom + i), (right, bottom + i)])
    for level, segments in enumerate(levels):
        if not segments:
            continue
        collection = LineCollection(
            segments, colors=GRID[level],
            linewidths=mm_to_pt(GRID_WIDTHS[level]),
            zorder=1 + level, capstyle="butt",
        )
        ax.add_collection(collection)
