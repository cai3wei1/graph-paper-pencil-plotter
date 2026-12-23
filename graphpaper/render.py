"""Compose one A4 page, with or without its text layer."""

import zlib
import numpy as np
import matplotlib
matplotlib.use("Agg")
import matplotlib.pyplot as plt
from matplotlib.patches import Rectangle
from . import layout, model
from .axes import draw_axes
from .grid import draw_grid
from .pencil import pencil_line, pencil_point
from .rotate import RotatedAxes
from .style import PAPER, PENCIL, PENCIL_LIGHT, font


def _rng(seed, index, salt):
    value = zlib.crc32(f"{seed}:{index}:{salt}".encode("utf-8"))
    return np.random.default_rng(value)


def _clip(ax, box):
    patch = Rectangle((box["left"], box["bottom"]), box["width"], box["height"],
                      transform=ax.transData, facecolor="none", edgecolor="none")
    ax.add_patch(patch)
    return patch


def _points(series):
    pts = []
    for item in series.get("points", []):
        if isinstance(item, dict):
            pts.append((item.get("x"), item.get("y")))
        elif len(item) >= 2:
            pts.append((item[0], item[1]))
    return pts


def _draw_series(ax, box, panel, cfg, clip):
    seed = cfg["style"].get("seed", 20261223)
    for si, series in enumerate(panel["series"]):
        kind = series.get("type")
        rng = _rng(seed, box["index"], f"{si}:{kind}")
        if kind == "scatter":
            for x, y in _points(series):
                if x is None or y is None or not model.inside(panel, x, y):
                    continue
                px, py = model.to_mm(box, panel, x, y)
                pencil_point(ax, float(px), float(py), rng,
                             size=float(series.get("size_mm", 1.2)), clip=clip)
        elif kind == "function":
            for xs, ys in model.function_segments(panel, series):
                px, py = model.to_mm(box, panel, xs, ys)
                pencil_line(ax, np.column_stack([px, py]), rng,
                            width=float(series.get("width_mm", 0.26)),
                            passes=1, bow=0.36, jitter=0.16,
                            alpha=0.42, clip=clip, color=PENCIL_LIGHT)
        elif kind == "line":
            a, b = series.get("from"), series.get("to")
            if not a or not b:
                continue
            px, py = model.to_mm(box, panel, [a[0], b[0]], [a[1], b[1]])
            pencil_line(ax, np.column_stack([px, py]), rng,
                        width=float(series.get("width_mm", 0.26)),
                        passes=1, bow=0.16, jitter=0.09,
                        alpha=0.52, clip=clip, color=PENCIL_LIGHT)
        elif kind in ("polyline", "plot"):
            if "points" in series:
                pts = _points(series)
            else:
                pts = list(zip(series.get("x", []), series.get("y", [])))
            pts = [(x, y) for x, y in pts if x is not None and y is not None]
            if len(pts) < 2:
                continue
            px, py = model.to_mm(box, panel,
                                 [p[0] for p in pts], [p[1] for p in pts])
            pencil_line(ax, np.column_stack([px, py]), rng,
                        width=float(series.get("width_mm", 0.26)),
                        passes=1, bow=0.18, jitter=0.09,
                        alpha=0.52, clip=clip, color=PENCIL_LIGHT)
        else:
            raise ValueError(f"不支持的数据系列类型: {kind}")


def _draw_annotations(ax, box, panel, font_path):
    for item in panel.get("annotations", []):
        at = item.get("at")
        if not at or not item.get("text"):
            continue
        px, py = model.to_mm(box, panel, at[0], at[1])
        dx, dy = item.get("offset_mm", [3, 3])
        ax.text(float(px) + dx, float(py) + dy, item["text"],
                ha="left", va="bottom", fontproperties=font(7.4, font_path),
                color=PENCIL, zorder=10)


def _draw_legend(ax, box, panel, font_path):
    rows = [s.get("name") for s in panel["series"] if s.get("name")]
    if not rows:
        return
    x = box["left"] + box["width"] - 3.0
    y = box["bottom"] + box["height"] - 3.0
    ax.text(x, y, "\n".join(rows), ha="right", va="top",
            fontproperties=font(7.2, font_path), color=PENCIL,
            bbox=dict(facecolor=PAPER, edgecolor="#b9a99c", pad=1.2, alpha=0.9),
            zorder=10)


def render_page(cfg, include_text=True):
    plt.rcParams.update({
        "svg.fonttype": "path",
        "pdf.fonttype": 42,
        "ps.fonttype": 42,
        "figure.facecolor": PAPER,
        "savefig.facecolor": PAPER,
    })
    page = layout.compute(cfg)
    fig = plt.figure(figsize=(page["width"] / 25.4, page["height"] / 25.4), dpi=100)
    ax = fig.add_axes([0, 0, 1, 1])
    ax.set_xlim(0, page["width"])
    ax.set_ylim(0, page["height"])
    ax.set_aspect("equal")
    ax.axis("off")
    ax.add_patch(Rectangle((0, 0), page["width"], page["height"],
                           facecolor=PAPER, edgecolor="none", zorder=0))
    font_path = cfg["style"].get("font_path")
    for box, panel in zip(page["boxes"], cfg["panels"]):
        draw_ax = ax
        angle = float(panel.get("rotate_deg", 0)) % 360
        if angle:
            cx = box["left"] + box["width"] / 2
            cy = box["bottom"] + box["height"] / 2
            draw_ax = RotatedAxes(ax, cx, cy, angle)
        draw_grid(draw_ax, box)
        clip = _clip(draw_ax, box.get("plot", box))
        draw_axes(draw_ax, box, panel, _rng(cfg["style"].get("seed", 1),
                                            box["index"], "axes"),
                  include_text=include_text, font_path=font_path)
        _draw_series(draw_ax, box, panel, cfg, clip)
        if include_text:
            _draw_annotations(draw_ax, box, panel, font_path)
            if cfg.get("legend"):
                _draw_legend(draw_ax, box, panel, font_path)
    return fig
