"""Coordinate mapping and series sampling."""

import numpy as np
from .expressions import evaluate


def to_mm(box, panel, x, y):
    area = box.get("plot", box)
    xa, ya = panel["x"], panel["y"]
    px = area["left"] + (np.asarray(x) - xa["min"]) / (xa["max"] - xa["min"]) * area["width"]
    py = area["bottom"] + (np.asarray(y) - ya["min"]) / (ya["max"] - ya["min"]) * area["height"]
    return px, py


def inside(panel, x, y):
    return (panel["x"]["min"] <= x <= panel["x"]["max"]
            and panel["y"]["min"] <= y <= panel["y"]["max"])


def function_segments(panel, series):
    xa, ya = panel["x"], panel["y"]
    lo, hi = series.get("domain", [xa["min"], xa["max"]])
    lo, hi = max(lo, xa["min"]), min(hi, xa["max"])
    if hi <= lo:
        return []
    n = int(series.get("samples", 800))
    xs = np.linspace(lo, hi, max(20, n))
    ys = evaluate(series["expr"], xs)
    ys = np.broadcast_to(ys, xs.shape).astype(float)
    span = ya["max"] - ya["min"]
    bad = ~np.isfinite(ys)
    jump = np.zeros(len(xs), dtype=bool)
    jump[1:] = np.abs(np.diff(ys)) > 0.25 * span
    bad |= jump
    segments, start = [], None
    for i, flag in enumerate(bad):
        if flag:
            if start is not None and i - start >= 2:
                segments.append((xs[start:i], ys[start:i]))
            start = None
        elif start is None:
            start = i
    if start is not None and len(xs) - start >= 2:
        segments.append((xs[start:], ys[start:]))
    return segments
