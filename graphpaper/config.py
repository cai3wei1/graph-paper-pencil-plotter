"""Load and validate JSON configuration."""

import json
from pathlib import Path


DEFAULTS = {
    "page": {"size": "A4", "orientation": "portrait",
             "margin_mm": 10, "gap_mm": 8},
    "style": {"theme": "classic_orange", "seed": 20261223},
}


def load(path):
    path = Path(path)
    try:
        data = json.loads(path.read_text(encoding="utf-8"))
    except FileNotFoundError:
        raise ValueError(f"找不到配置文件: {path}")
    except json.JSONDecodeError as exc:
        raise ValueError(f"JSON 格式错误: {exc}")
    return normalize(data)


def _merge(default, value):
    out = dict(default)
    out.update(value or {})
    return out


def normalize(data):
    if not isinstance(data, dict):
        raise ValueError("配置顶层必须是对象")
    cfg = dict(data)
    cfg["page"] = _merge(DEFAULTS["page"], cfg.get("page"))
    cfg["style"] = _merge(DEFAULTS["style"], cfg.get("style"))
    panels = cfg.get("panels")
    if not isinstance(panels, list) or not panels:
        raise ValueError("panels 必须是非空数组")
    cfg["panels"] = [_panel(p, i) for i, p in enumerate(panels)]
    return cfg


def _panel(p, index):
    if not isinstance(p, dict):
        raise ValueError(f"panels[{index}] 必须是对象")
    p = dict(p)
    grid = p.get("grid") or {}
    for key in ("width_cm", "height_cm"):
        value = grid.get(key)
        if not isinstance(value, (int, float)) or value <= 0:
            raise ValueError(f"panels[{index}].grid.{key} 必须为正数")
        if abs(value - round(value)) > 1e-9:
            raise ValueError(f"panels[{index}].grid.{key} 必须是整数厘米")
    p["grid"] = {"width_cm": int(grid["width_cm"]),
                 "height_cm": int(grid["height_cm"])}
    for axis in ("x", "y"):
        p[axis] = _axis(p.get(axis), f"panels[{index}].{axis}")
    series = p.get("series") or []
    if not isinstance(series, list):
        raise ValueError(f"panels[{index}].series 必须是数组")
    p["series"] = series
    p["annotations"] = p.get("annotations") or []
    return p


def _axis(a, where):
    if not isinstance(a, dict):
        raise ValueError(f"{where} 必须是对象")
    a = dict(a)
    lo, hi = a.get("min"), a.get("max")
    if not isinstance(lo, (int, float)) or not isinstance(hi, (int, float)):
        raise ValueError(f"{where}.min/max 必须是数字")
    if hi <= lo:
        raise ValueError(f"{where}.max 必须大于 min")
    step = a.get("label_every_cm")
    if step is not None and (not isinstance(step, int) or step <= 0):
        raise ValueError(f"{where}.label_every_cm 必须是正整数")
    a["min"], a["max"] = float(lo), float(hi)
    return a
