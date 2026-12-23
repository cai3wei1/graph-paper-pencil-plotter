"""Axes, ticks, tick labels and axis titles."""

from . import ticks
from .model import to_mm
from .style import PENCIL, PAPER, font, mm_to_pt
from .pencil import pencil_line, arrowhead


def _axis_value(lo, hi):
    if lo <= 0 <= hi:
        return 0.0
    return lo if lo > 0 else hi


def draw_axes(ax, box, panel, rng, include_text=True, font_path=None):
    xa, ya = panel["x"], panel["y"]
    full_left, full_bottom = box["left"], box["bottom"]
    full_right, full_top = full_left + box["width"], full_bottom + box["height"]
    area = box.get("plot", box)
    left, bottom = area["left"], area["bottom"]
    right, top = left + area["width"], bottom + area["height"]
    y0 = _axis_value(ya["min"], ya["max"])
    x0 = _axis_value(xa["min"], xa["max"])
    _, y_axis_mm = to_mm(box, panel, xa["min"], y0)
    x_axis_mm, _ = to_mm(box, panel, x0, ya["min"])
    pencil_line(ax, [(left, y_axis_mm), (right, y_axis_mm)], rng,
                width=0.36, passes=1, bow=0.28, jitter=0.10, alpha=0.82,
                zorder=4, color=PENCIL, end_style=False)
    pencil_line(ax, [(x_axis_mm, bottom), (x_axis_mm, top)], rng,
                width=0.36, passes=1, bow=0.28, jitter=0.10, alpha=0.82,
                zorder=4, color=PENCIL, end_style=False)
    arrowhead(ax, (right, y_axis_mm), (1, 0), rng)
    arrowhead(ax, (x_axis_mm, top), (0, 1), rng)
    xvals, _, xdec = ticks.choose(xa, area["width"] / 10)
    yvals, _, ydec = ticks.choose(ya, area["height"] / 10)
    for value in xvals:
        px, _ = to_mm(box, panel, value, ya["min"])
        ax.plot([px, px], [y_axis_mm - 0.8, y_axis_mm + 0.8],
                color=PENCIL, lw=mm_to_pt(0.25), alpha=0.8, zorder=4)
        if include_text:
            below = y_axis_mm < bottom + area["height"] * 0.5
            ax.text(px, y_axis_mm + (-2.0 if below else 2.0),
                    ticks.fmt(value, xdec), ha="center",
                    va="top" if below else "bottom",
                    fontproperties=font(7.2, font_path), color=PENCIL,
                    bbox=dict(facecolor=PAPER, edgecolor="none", pad=0.2, alpha=0.9),
                    zorder=9)
    for value in yvals:
        _, py = to_mm(box, panel, xa["min"], value)
        ax.plot([x_axis_mm - 0.8, x_axis_mm + 0.8], [py, py],
                color=PENCIL, lw=mm_to_pt(0.25), alpha=0.8, zorder=4)
        if include_text:
            leftside = x_axis_mm < left + area["width"] * 0.5
            ax.text(x_axis_mm + (-2.0 if leftside else 2.0), py,
                    ticks.fmt(value, ydec), ha="right" if leftside else "left",
                    va="center", fontproperties=font(7.2, font_path), color=PENCIL,
                    bbox=dict(facecolor=PAPER, edgecolor="none", pad=0.2, alpha=0.9),
                    zorder=9)
    if include_text:
        xlabel = xa.get("label", "x")
        if xa.get("unit"):
            xlabel += f" / ({xa['unit']})"
        ax.text(full_left + box["width"] / 2, full_bottom - 6.2, xlabel,
                ha="center", va="top", fontproperties=font(9.0, font_path),
                color=PENCIL, zorder=9)
        ylabel = ya.get("label", "y")
        if ya.get("unit"):
            ylabel += f" / ({ya['unit']})"
        ax.text(full_left - 7.6, full_bottom + box["height"] / 2, ylabel,
                ha="center", va="center", rotation=90,
                fontproperties=font(9.0, font_path), color=PENCIL, zorder=9)
        if panel.get("title"):
            ax.text(full_left + box["width"] / 2, full_top + 3.4, panel["title"],
                    ha="center", va="bottom",
                    fontproperties=font(10.5 if box["width"] > 120 else 9.2, font_path),
                    color=PENCIL, zorder=9)
