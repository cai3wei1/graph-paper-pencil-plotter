"""Optional per-panel rotation, applied to every artist."""

import numpy as np
from matplotlib.transforms import Affine2D


class RotatedAxes:
    def __init__(self, ax, cx, cy, angle):
        self.ax = ax
        self.cx, self.cy, self.angle = cx, cy, angle
        self.transData = ax.transData
        self._rot = Affine2D().rotate_deg_around(cx, cy, angle)

    def _xy(self, x, y):
        a = np.deg2rad(self.angle)
        dx, dy = np.asarray(x) - self.cx, np.asarray(y) - self.cy
        return (self.cx + dx * np.cos(a) - dy * np.sin(a),
                self.cy + dx * np.sin(a) + dy * np.cos(a))

    def plot(self, x, y, *args, **kwargs):
        xr, yr = self._xy(x, y)
        return self.ax.plot(xr, yr, *args, **kwargs)

    def text(self, x, y, s, *args, **kwargs):
        xr, yr = self._xy(x, y)
        kwargs["rotation"] = kwargs.get("rotation", 0) + self.angle
        return self.ax.text(xr, yr, s, *args, **kwargs)

    def add_patch(self, patch):
        patch.set_transform(self._rot + self.ax.transData)
        self.ax.add_patch(patch)

    def add_collection(self, collection):
        collection.set_transform(self._rot + self.ax.transData)
        self.ax.add_collection(collection)
