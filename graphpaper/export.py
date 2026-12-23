"""Save a rendered page as vector PDF/SVG and a PNG preview."""

from pathlib import Path
import re
import matplotlib.pyplot as plt


def save(fig, out_dir, stem, include_text, png=True):
    out_dir = Path(out_dir)
    out_dir.mkdir(parents=True, exist_ok=True)
    suffix = "full" if include_text else "textless"
    base = out_dir / f"{stem}_{suffix}"
    pdf_meta = {"Title": "", "Author": "", "Subject": "", "Keywords": "",
                "Creator": "graph_paper.py"}
    svg_meta = {"Title": "", "Creator": "graph_paper.py"}
    fig.savefig(base.with_suffix(".pdf"), format="pdf", metadata=pdf_meta)
    fig.savefig(base.with_suffix(".svg"), format="svg", metadata=svg_meta)
    svg_path = base.with_suffix(".svg")
    text = svg_path.read_text(encoding="utf-8")
    w_mm = fig.get_size_inches()[0] * 25.4
    h_mm = fig.get_size_inches()[1] * 25.4
    text = re.sub(r'width="[0-9.]+pt"', f'width="{w_mm:.4f}mm"', text, count=1)
    text = re.sub(r'height="[0-9.]+pt"', f'height="{h_mm:.4f}mm"', text, count=1)
    svg_path.write_text(text, encoding="utf-8")
    if png:
        fig.savefig(base.with_suffix(".png"), format="png", dpi=160)
    plt.close(fig)
    return base
