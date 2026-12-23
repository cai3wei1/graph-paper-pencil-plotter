"""Choose readable, mostly-integer tick labels on centimetre lines."""

import math


def _nice_step(units_per_cm, grid_cm, wanted):
    for k in range(2, grid_cm + 1):
        step = k * units_per_cm
        if abs(step - round(step)) < 1e-9:
            if k >= wanted:
                return k, float(round(step))
    for k in range(2, grid_cm + 1):
        step = k * units_per_cm
        if abs(step - round(step)) < 1e-9:
            return k, float(round(step))
    return 2, 2.0 * units_per_cm


def choose(axis, grid_cm):
    lo, hi = axis["min"], axis["max"]
    units_per_cm = (hi - lo) / grid_cm
    if axis.get("label_every_cm"):
        k = int(axis["label_every_cm"])
        step = k * units_per_cm
    else:
        wanted = 2 if grid_cm < 20 else 5
        k, step = _nice_step(units_per_cm, grid_cm, wanted)
    first = math.ceil((lo - 1e-9) / step) * step
    values = []
    v = first
    while v <= hi + 1e-9:
        values.append(round(v, 12))
        v += step
    integer = abs(step - round(step)) < 1e-9
    decimals = 0 if integer else max(0, -int(math.floor(math.log10(abs(step)))))
    return values, step, decimals


def fmt(value, decimals):
    if decimals == 0:
        return str(int(round(value)))
    return f"{value:.{decimals}f}"
