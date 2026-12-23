"""Check physical page size, text removal and vector grid spacing."""

import re
from pathlib import Path
import pymupdf as fitz


def _pdf(path):
    doc = fitz.open(path)
    page = doc[0]
    return doc, page


def check_page(pdf_path, width_mm, height_mm):
    doc, page = _pdf(pdf_path)
    w, h = page.rect.width * 25.4 / 72, page.rect.height * 25.4 / 72
    doc.close()
    if abs(w - width_mm) > 0.02 or abs(h - height_mm) > 0.02:
        raise AssertionError(f"PDF 页面尺寸不符: {w:.3f}×{h:.3f} mm")
    return w, h


def check_text(pdf_full, pdf_textless, svg_textless):
    doc, page = _pdf(pdf_full)
    full_text = page.get_text().strip()
    doc.close()
    if not full_text:
        raise AssertionError("完整版 PDF 中没有可提取文字")
    doc, page = _pdf(pdf_textless)
    if page.get_text().strip():
        raise AssertionError("无文字版 PDF 仍有文字")
    doc.close()
    svg = Path(svg_textless).read_text(encoding="utf-8")
    if "<text" in svg:
        raise AssertionError("无文字版 SVG 仍有 text 元素")


def check_svg(svg_path, width_mm, height_mm):
    text = Path(svg_path).read_text(encoding="utf-8")[:500]
    m = re.search(r'width="([0-9.]+)mm"', text)
    n = re.search(r'height="([0-9.]+)mm"', text)
    if not m or not n:
        raise AssertionError("SVG 缺少毫米宽高")
    if abs(float(m.group(1)) - width_mm) > 0.02 or abs(float(n.group(1)) - height_mm) > 0.02:
        raise AssertionError("SVG 页面尺寸不符")


def check_grid(pdf_path, page_layout):
    doc, page = _pdf(pdf_path)
    drawings = page.get_drawings()
    major_w = 0.26 * 72 / 25.4
    vertical, horizontal = [], []
    for d in drawings:
        if not d.get("width") or abs(d["width"] - major_w) > 0.03:
            continue
        r = d["rect"]
        if r.width < 0.2 and r.height > 20:
            vertical.append(r.x0)
        if r.height < 0.2 and r.width > 20:
            horizontal.append(r.y0)
    step = 10 * 72 / 25.4
    for box in page_layout["boxes"]:
        offset = box.get("plot_margin", 0.0)
        cx = box["left"] + box["width"] / 2
        cy = box["bottom"] + box["height"] / 2
        angle = box.get("rotate_deg", 0) % 360
        x0 = box["left"] + offset
        while x0 <= box["left"] + box["width"] + 1e-6:
            if angle == 0:
                ok = any(abs(v - x0 * 72 / 25.4) < 0.25 for v in vertical)
            elif angle == 180:
                ok = any(abs(v - (2 * cx - x0) * 72 / 25.4) < 0.25 for v in vertical)
            elif angle == 90:
                yy = (page_layout["height"] - (cy + x0 - cx)) * 72 / 25.4
                ok = any(abs(v - yy) < 0.25 for v in horizontal)
            else:
                yy = (page_layout["height"] - (cy - x0 + cx)) * 72 / 25.4
                ok = any(abs(v - yy) < 0.25 for v in horizontal)
            if not ok:
                doc.close()
                raise AssertionError(f"面板 {box['index'] + 1} 缺少大格竖线")
            x0 += 10
        y0 = box["bottom"] + offset
        while y0 <= box["bottom"] + box["height"] + 1e-6:
            if angle == 0:
                ok = any(abs(v - (page_layout["height"] - y0) * 72 / 25.4) < 0.25 for v in horizontal)
            elif angle == 180:
                ok = any(abs(v - (page_layout["height"] - (2 * cy - y0)) * 72 / 25.4) < 0.25 for v in horizontal)
            elif angle == 90:
                ok = any(abs(v - (cx - y0 + cy) * 72 / 25.4) < 0.25 for v in vertical)
            else:
                ok = any(abs(v - (cx + y0 - cy) * 72 / 25.4) < 0.25 for v in vertical)
            if not ok:
                doc.close()
                raise AssertionError(f"面板 {box['index'] + 1} 缺少大格横线")
            y0 += 10
    doc.close()
    return step
