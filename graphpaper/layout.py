"""Place multiple graph panels on one sheet."""

import math


def page_size(page):
    if page.get("size", "A4").upper() != "A4":
        raise ValueError("目前只支持 A4 纸张")
    w, h = 210.0, 297.0
    if page.get("orientation", "portrait") == "landscape":
        w, h = h, w
    return w, h


def compute(cfg):
    page = cfg["page"]
    w, h = page_size(page)
    margin, gap = float(page["margin_mm"]), float(page["gap_mm"])
    panels = cfg["panels"]
    layout = cfg.get("layout") or {}
    cols = int(layout.get("columns") or math.ceil(math.sqrt(len(panels))))
    rows = int(layout.get("rows") or math.ceil(len(panels) / cols))
    if cols * rows < len(panels):
        raise ValueError("layout 的行列数放不下面板数量")
    cell_w = (w - 2 * margin - (cols - 1) * gap) / cols
    cell_h = (h - 2 * margin - (rows - 1) * gap) / rows
    boxes = []
    for i, panel in enumerate(panels):
        r, c = divmod(i, cols)
        cell_left = margin + c * (cell_w + gap)
        cell_top = h - margin - r * (cell_h + gap)
        cell_bottom = cell_top - cell_h
        gw = panel["grid"]["width_cm"] * 10.0
        gh = panel["grid"]["height_cm"] * 10.0
        rotate = float(panel.get("rotate_deg", 0)) % 360
        if rotate not in (0, 90, 180, 270):
            raise ValueError(f"面板 {i + 1} 的 rotate_deg 只能是 0/90/180/270")
        eff_w, eff_h = (gh, gw) if rotate in (90, 270) else (gw, gh)
        if eff_w + 10 > cell_w + 1e-6 or eff_h + 16 > cell_h + 1e-6:
            raise ValueError(
                f"面板 {i + 1} 放不下：网格 {eff_w:g}×{eff_h:g} mm，"
                f"单元格 {cell_w:.1f}×{cell_h:.1f} mm"
            )
        eff_left = cell_left + 9.0
        eff_bottom = cell_bottom + 8.0
        cx = eff_left + eff_w / 2
        cy = eff_bottom + eff_h / 2
        left = cx - gw / 2
        bottom = cy - gh / 2
        plot_margin = float(panel.get("plot_margin_cm", 0)) * 10.0
        if plot_margin < 0 or plot_margin * 2 >= min(gw, gh):
            raise ValueError(f"面板 {i + 1} 的 plot_margin_cm 无效")
        boxes.append({
            "index": i, "left": left, "bottom": bottom,
            "width": gw, "height": gh, "cell": (cell_left, cell_bottom, cell_w, cell_h),
            "plot_margin": plot_margin,
            "rotate_deg": rotate,
            "plot": {
                "left": left + plot_margin,
                "bottom": bottom + plot_margin,
                "width": gw - 2 * plot_margin,
                "height": gh - 2 * plot_margin,
            },
        })
    return {"width": w, "height": h, "cols": cols, "rows": rows, "boxes": boxes}
