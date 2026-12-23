"""Vector graphite strokes with Rough.js-style bowing and graphite dabs."""

import numpy as np
from matplotlib.patches import Circle, Polygon
from .style import PENCIL, PENCIL_LIGHT, mm_to_pt


def _resample(points, step=1.6):
    pts = np.asarray(points, dtype=float)
    if len(pts) < 2:
        return pts
    seg = np.linalg.norm(np.diff(pts, axis=0), axis=1)
    s = np.concatenate([[0.0], np.cumsum(seg)])
    if s[-1] <= 1e-9:
        return pts[:1]
    n = max(2, int(s[-1] / step) + 1)
    t = np.linspace(0, s[-1], n)
    return np.column_stack([np.interp(t, s, pts[:, 0]),
                            np.interp(t, s, pts[:, 1])])


def _smooth(values, width=5):
    if len(values) < width:
        return values
    kernel = np.ones(width) / width
    return np.convolve(values, kernel, mode="same")


def _normal(points):
    d = np.gradient(points, axis=0)
    n = np.column_stack([-d[:, 1], d[:, 0]])
    length = np.linalg.norm(n, axis=1, keepdims=True)
    return n / np.maximum(length, 1e-9)


def _pass(points, rng, bow, jitter):
    pts = _resample(points)
    if len(pts) < 2:
        return pts
    t = np.linspace(0, 1, len(pts))
    normal = _normal(pts)
    low = bow * np.sin(np.pi * t) * rng.uniform(-1, 1)
    high = _smooth(rng.normal(0, jitter, len(pts)))
    return pts + normal * (low + high)[:, None]


def _end_mode(rng):
    r = rng.random()
    if r < 0.2:
        return "blunt"
    if r < 0.8:
        return "taper"
    return "normal"


def _taper_factors(n, start_mode, end_mode):
    t = np.linspace(0, 1, n)
    f = np.ones(n)
    if start_mode == "taper":
        f = np.minimum(f, 0.15 + 0.85 * np.clip(t / 0.18, 0, 1))
    if end_mode == "taper":
        f = np.minimum(f, 0.15 + 0.85 * np.clip((1 - t) / 0.18, 0, 1))
    return f


def _stroke_polygon(pts, factors, width):
    normal = _normal(pts)
    half = (width * factors * 0.5)[:, None]
    left = pts + normal * half
    right = pts - normal * half
    return np.vstack([left, right[::-1]])


def pencil_line(ax, points, rng, width=0.26, passes=1, bow=0.42,
                jitter=0.16, alpha=0.50, zorder=5, clip=None,
                color=PENCIL_LIGHT, end_style=True, end_modes=None,
                width_jitter=True):
    if end_modes is not None:
        modes = end_modes
    elif end_style:
        modes = (_end_mode(rng), _end_mode(rng))
    else:
        modes = ("normal", "normal")
    for _ in range(passes):
        pts = _pass(points, rng, bow, jitter)
        if len(pts) < 2:
            continue
        factors = _taper_factors(len(pts), *modes)
        pass_alpha = alpha * rng.uniform(0.75, 1.0)
        base_width = width * (rng.uniform(0.82, 1.12) if width_jitter else 1.0)
        patch = Polygon(_stroke_polygon(pts, factors, base_width), closed=True,
                        facecolor=color, edgecolor="none", alpha=pass_alpha,
                        zorder=zorder)
        ax.add_patch(patch)
        if clip is not None:
            patch.set_clip_path(clip)
        if end_style:
            for mode, point in zip(modes, (pts[0], pts[-1])):
                if mode == "blunt":
                    patch = Circle(point, width * 0.55, facecolor=color,
                                   edgecolor="none", alpha=min(0.9, alpha + 0.2),
                                   zorder=zorder)
                    ax.add_patch(patch)
                    if clip is not None:
                        patch.set_clip_path(clip)


def pencil_point(ax, x, y, rng, size=1.2, zorder=6, clip=None):
    """Many small graphite dabs: dense centre, sparse outer grains."""
    for i in range(30):
        spread = size * (0.12 if i < 21 else 0.15)
        dx, dy = rng.normal(0, spread, 2)
        radius = size * rng.uniform(0.05, 0.14)
        patch = Circle((x + dx, y + dy), radius, facecolor=PENCIL,
                       edgecolor="none", alpha=rng.uniform(0.35, 0.75),
                       zorder=zorder)
        ax.add_patch(patch)
        if clip is not None:
            patch.set_clip_path(clip)
    for _ in range(3):
        angle = rng.uniform(0, np.pi)
        length = size * rng.uniform(0.35, 0.85)
        t = np.linspace(-0.5, 0.5, 5)
        curve = np.column_stack([
            x + np.cos(angle) * t * length + rng.normal(0, 0.04, 5),
            y + np.sin(angle) * t * length + rng.normal(0, 0.04, 5),
        ])
        line, = ax.plot(curve[:, 0], curve[:, 1], color=PENCIL,
                        lw=mm_to_pt(rng.uniform(0.12, 0.20)), alpha=0.55,
                        solid_capstyle="round", zorder=zorder)
        if clip is not None:
            line.set_clip_path(clip)


def arrowhead(ax, tip, direction, rng, size=2.2, zorder=7, clip=None):
    """Two pencil strokes forming a hand-drawn arrowhead."""
    dx, dy = direction
    norm = max((dx * dx + dy * dy) ** 0.5, 1e-9)
    dx, dy = dx / norm, dy / norm
    turn = rng.normal(0, 0.08)
    dx, dy = (dx * np.cos(turn) - dy * np.sin(turn),
              dx * np.sin(turn) + dy * np.cos(turn))
    tip = (tip[0] + rng.normal(0, 0.35), tip[1] + rng.normal(0, 0.35))
    px, py = -dy, dx
    base_angle = np.arctan2(0.40, 1.0)
    angle = base_angle * rng.uniform(0.9, 1.3)
    length = size * rng.uniform(1.0, 2.0)
    half = length * np.tan(angle)
    base = (tip[0] - dx * length, tip[1] - dy * length)
    left = (base[0] + px * half, base[1] + py * half)
    right = (base[0] - px * half, base[1] - py * half)
    for end in (left, right):
        width = 0.30 * rng.uniform(0.7, 1.3)
        modes = ("normal", "taper" if rng.random() < 0.4 else "normal")
        pencil_line(ax, [tip, end], rng, width=width, passes=1, bow=0.08,
                    jitter=0.08, alpha=0.80, zorder=zorder, clip=clip,
                    color=PENCIL, end_style=True, end_modes=modes,
                    width_jitter=False)
