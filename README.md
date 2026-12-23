# 坐标纸铅笔函数图生成器

用 Python 在 A4 坐标纸上生成仿手绘的散点、函数曲线、直线和折线图，并同时输出完整图与无文字图。

## 特性

- A4 页面，1 cm 大格、5 mm 中格、1 mm 小格。
- 打印尺寸按毫米写入 PDF/SVG，按 100% 实际大小打印时大格为 1 cm。
- 铅笔风格散点、曲线、直线和手绘坐标轴。
- 支持散点、`y=f(x)` 函数、两点直线、折线和参数曲线点列。
- 一张 A4 可排多张图，支持 2×2 四图布局。
- 每张图可单独设置 `rotate_deg` 旋转 90°。
- 可设置 `plot_margin_cm`，让网格比绘图区四周多出半个大格。
- 自动输出完整版和无文字版 PDF、SVG、PNG。
- 自动校验页面尺寸、1 cm 大格间距和无文字版。

## 安装

需要 Python 3.10+。

```powershell
cd 成品代码
python -m pip install -r requirements.txt
```

## 快速开始

```powershell
python graph_paper.py --config examples/single_demo.json --out output --stem single_demo
```

生成：

```text
output/single_demo_full.pdf
output/single_demo_full.svg
output/single_demo_full.png
output/single_demo_textless.pdf
output/single_demo_textless.svg
output/single_demo_textless.png
```

## 配置示例

```json
{
  "page": {"size": "A4", "orientation": "portrait", "margin_mm": 10, "gap_mm": 8},
  "layout": {"columns": 2, "rows": 2},
  "style": {"theme": "classic_orange", "seed": 20261223},
  "panels": [
    {
      "title": "图 1",
      "grid": {"width_cm": 8, "height_cm": 10},
      "plot_margin_cm": 0.5,
      "x": {"min": 0, "max": 70, "label_every_cm": 2, "label": "x", "unit": ""},
      "y": {"min": 0, "max": 45, "label_every_cm": 2, "label": "y", "unit": ""},
      "series": [
        {"type": "scatter", "points": [[10, 5], [20, 11]]},
        {"type": "polyline", "x": [10, 20], "y": [5, 11]}
      ]
    }
  ]
}
```

## 数据系列

### 散点

```json
{"type": "scatter", "points": [[0, 1.0], [1, 1.3273]], "size_mm": 1.2}
```

### 函数曲线

```json
{"type": "function", "expr": "0.16*x + 0.2", "domain": [0, 180]}
```

支持 `+ - * / **`、括号和 `sin/cos/tan/exp/log/log10/sqrt/abs`。

### 两点直线

```json
{"type": "line", "from": [0, 1], "to": [14, 5.58]}
```

### 折线 / plot

```json
{"type": "polyline", "points": [[0, 1.0], [1, 1.3273], [2, 1.6547]]}
```

或：

```json
{"type": "plot", "x": [0, 1, 2], "y": [1.0, 1.3273, 1.6547]}
```

李萨如图形可用 `polyline` 输入参数曲线采样点。

## 多图与旋转

- `layout.columns` / `layout.rows` 控制行列。
- 每个面板有自己的 `grid`、`x`、`y`、`series`、`title`。
- `rotate_deg` 可为 `0/90/180/270`。
- `plot_margin_cm` 控制绘图区外的网格边距。

## 输出与打印

`full` 是完整图，`textless` 是无文字图。打印时选择 A4、纵向、100%／实际大小，关闭“适合页面”。打印后量 10 个大格应为 10 cm。

## 示例

- [单图](examples/single_demo.json)
- [四图](examples/multi_panel_demo.json)
- [函数曲线](examples/curve_demo.json)
- [折线](examples/polyline_demo.json)
- [李萨如单图](examples/lissajous_demo.json)
- [四图李萨如](examples/four_panel_lissajous.json)
- [四图左上单数据](examples/four_panel_single_data.json)

## 文档

详细说明见 [docs/README.md](docs/README.md)：

- [使用指南](docs/使用指南.md)
- [配置参考](docs/配置参考.md)
- [开发说明](docs/开发说明.md)

## 目录结构

```text
graph_paper.py          命令行入口
graphpaper/             主程序模块
examples/               JSON 配置示例
output/                 示例成品
tests/                  单元测试
docs/                   详细文档
requirements.txt        依赖
```

## 测试

```powershell
python -m unittest discover -s tests -v
```

## 许可证

本项目使用 [MIT License](LICENSE)。
