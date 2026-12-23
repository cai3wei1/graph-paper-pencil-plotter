"""Command line entry: generate full and textless graph-paper figures."""

import argparse
from pathlib import Path
from graphpaper import config, export, layout, render, verify


def main(argv=None):
    parser = argparse.ArgumentParser(description="坐标纸铅笔函数图生成器")
    parser.add_argument("--config", required=True, help="JSON 配置文件")
    parser.add_argument("--out", default="output", help="输出目录")
    parser.add_argument("--stem", default=None, help="输出文件名前缀")
    parser.add_argument("--no-png", action="store_true", help="不生成 PNG 预览")
    args = parser.parse_args(argv)
    cfg = config.load(args.config)
    stem = args.stem or Path(args.config).stem
    page = layout.compute(cfg)
    for include in (True, False):
        fig = render.render_page(cfg, include_text=include)
        export.save(fig, args.out, stem, include, png=not args.no_png)
    out = Path(args.out)
    verify.check_page(out / f"{stem}_full.pdf", page["width"], page["height"])
    verify.check_page(out / f"{stem}_textless.pdf", page["width"], page["height"])
    verify.check_grid(out / f"{stem}_full.pdf", page)
    verify.check_grid(out / f"{stem}_textless.pdf", page)
    verify.check_text(out / f"{stem}_full.pdf", out / f"{stem}_textless.pdf",
                      out / f"{stem}_textless.svg")
    verify.check_svg(out / f"{stem}_full.svg", page["width"], page["height"])
    print(f"已生成: {out / stem}_full.pdf / .svg")
    print(f"已生成: {out / stem}_textless.pdf / .svg")
    return 0


if __name__ == "__main__":
    raise SystemExit(main())
