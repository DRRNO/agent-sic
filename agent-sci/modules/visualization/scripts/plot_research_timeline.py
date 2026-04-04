"""
plot_research_timeline.py — 研究脉络图生成工具

功能：
    从 JSON 数据文件生成研究脉络图（水平时间轴 + 论文卡片 + 影响关系箭头）
    输出 PNG（300 DPI）和 SVG，适合 PPT 展示和论文插图

用法：
    python plot_research_timeline.py --input spec.json --output timeline_rag
    python plot_research_timeline.py --demo   # 内置演示数据

JSON 格式：
    {
      "title": "RAG 研究脉络",
      "papers": [
        {"id": "lewis2020_rag", "title": "RAG", "year": 2020,
         "category": "foundational", "contribution": "提出 RAG 框架"}
      ],
      "relationships": [
        {"from": "vaswani2017", "to": "lewis2020_rag", "label": "启发"}
      ]
    }

category 合法值：foundational / method / survey / application / mine
"""

import argparse
import json
import sys
from collections import defaultdict
from pathlib import Path

import matplotlib
matplotlib.use("Agg")
import matplotlib.pyplot as plt
import matplotlib.patches as mpatches
from matplotlib.patches import FancyBboxPatch
import numpy as np

# ── 配色方案（扁平化设计风格）───────────────────────────────────────────
PALETTE = {
    "foundational": {"face": "#2563EB", "text": "white",  "label": "奠基"},
    "method":       {"face": "#059669", "text": "white",  "label": "方法"},
    "survey":       {"face": "#D97706", "text": "white",  "label": "综述"},
    "application":  {"face": "#7C3AED", "text": "white",  "label": "应用"},
    "mine":         {"face": "#DC2626", "text": "white",  "label": "我的工作"},
}
FALLBACK = {"face": "#64748B", "text": "white", "label": "其他"}
BG_COLOR  = "#F8FAFC"   # 极浅灰背景
AXIS_COLOR = "#CBD5E1"  # 时间轴颜色
TICK_COLOR = "#94A3B8"  # 年份刻度文字

# 卡片尺寸
CARD_W = 1.6
CARD_H = 0.52
ABOVE_Y =  1.0   # 轴上方卡片中心 Y
BELOW_Y = -1.0   # 轴下方卡片中心 Y
AXIS_Y  =  0.0   # 时间轴 Y


def setup_font():
    candidates = ["Microsoft YaHei", "SimHei", "STHeiti",
                  "WenQuanYi Micro Hei", "sans-serif"]
    for font in candidates:
        try:
            matplotlib.rcParams["font.family"] = font
            fig = plt.figure()
            fig.suptitle("测")
            plt.close(fig)
            return
        except Exception:
            continue
    matplotlib.rcParams["font.family"] = "sans-serif"


# ── 演示数据 ────────────────────────────────────────────────────────────
def demo_spec() -> dict:
    return {
        "title": "Transformer → RAG 研究脉络（演示）",
        "papers": [
            {"id": "vaswani2017", "title": "Transformer",
             "year": 2017, "category": "foundational", "contribution": "自注意力架构"},
            {"id": "devlin2018", "title": "BERT",
             "year": 2018, "category": "method", "contribution": "预训练语言模型"},
            {"id": "brown2020", "title": "GPT-3",
             "year": 2020, "category": "method", "contribution": "大规模少样本"},
            {"id": "lewis2020", "title": "RAG",
             "year": 2020, "category": "foundational", "contribution": "检索增强生成"},
            {"id": "izacard2021", "title": "FiD",
             "year": 2021, "category": "method", "contribution": "融合多段落解码"},
            {"id": "survey2023", "title": "RAG Survey",
             "year": 2023, "category": "survey", "contribution": "系统性综述"},
            {"id": "app2023", "title": "ChatPDF",
             "year": 2023, "category": "application", "contribution": "文档问答应用"},
        ],
        "relationships": [
            {"from": "vaswani2017", "to": "devlin2018"},
            {"from": "vaswani2017", "to": "lewis2020"},
            {"from": "devlin2018", "to": "brown2020"},
            {"from": "lewis2020",  "to": "izacard2021"},
            {"from": "lewis2020",  "to": "survey2023"},
            {"from": "lewis2020",  "to": "app2023"},
        ],
    }


# ── 布局：交错排列在时间轴上下 ─────────────────────────────────────────
def assign_positions(papers: list) -> dict:
    """
    按年份排序，交错放置在时间轴上方和下方。
    同一年有多篇时，横向微错位以避免重叠。
    返回 {id: (x, y)} 字典。
    """
    sorted_papers = sorted(papers, key=lambda p: (p["year"], p["id"]))
    by_year = defaultdict(list)
    for p in sorted_papers:
        by_year[p["year"]].append(p["id"])

    positions = {}
    paper_map = {p["id"]: p for p in papers}
    for pid in [p["id"] for p in sorted_papers]:
        year = paper_map[pid]["year"]
        siblings = by_year[year]
        n = len(siblings)
        idx = siblings.index(pid)

        x = float(year)
        if n == 1:
            # 单篇：按全局奇偶交替
            all_years = sorted(by_year.keys())
            yr_idx = all_years.index(year)
            y = ABOVE_Y if yr_idx % 2 == 0 else BELOW_Y
        else:
            # 多篇：偶数索引上方，奇数下方；x 微错位
            y = ABOVE_Y if idx % 2 == 0 else BELOW_Y
            x += (idx - (n - 1) / 2) * (CARD_W * 0.55)

        positions[pid] = (x, y)

    return positions


# ── 绘图 ────────────────────────────────────────────────────────────────
def draw_shadow_card(ax, cx, cy, w, h, face_color, radius=0.08):
    """绘制带阴影的圆角卡片。"""
    # 阴影（向右下偏移，颜色深）
    shadow = FancyBboxPatch(
        (cx - w / 2 + 0.03, cy - h / 2 - 0.04), w, h,
        boxstyle=f"round,pad={radius}",
        facecolor="#00000022", edgecolor="none",
        zorder=2,
    )
    ax.add_patch(shadow)
    # 主体
    card = FancyBboxPatch(
        (cx - w / 2, cy - h / 2), w, h,
        boxstyle=f"round,pad={radius}",
        facecolor=face_color, edgecolor="white",
        linewidth=1.5, zorder=3,
    )
    ax.add_patch(card)


def draw_timeline(spec: dict, output_stem: str) -> None:
    setup_font()

    papers = spec["papers"]
    relationships = spec.get("relationships", [])
    chart_title = spec.get("title", "研究脉络图")

    positions = assign_positions(papers)
    paper_map = {p["id"]: p for p in papers}

    years = sorted({p["year"] for p in papers})
    x_min = min(years) - 1.2
    x_max = max(years) + 1.2
    y_min = BELOW_Y - 1.0
    y_max = ABOVE_Y + 1.0

    fig_w = max(14, (x_max - x_min) * 1.6)
    fig_h = 7.5
    fig, ax = plt.subplots(figsize=(fig_w, fig_h))
    fig.patch.set_facecolor(BG_COLOR)
    ax.set_facecolor(BG_COLOR)
    ax.set_xlim(x_min, x_max)
    ax.set_ylim(y_min, y_max)
    ax.axis("off")

    # ── 水平时间轴 ───────────────────────────────────────────────────────
    ax.hlines(AXIS_Y, x_min + 0.3, x_max - 0.3,
              colors=AXIS_COLOR, linewidth=2.5, zorder=1)

    # 年份刻度
    for yr in years:
        ax.plot(yr, AXIS_Y, "o", color=AXIS_COLOR,
                markersize=7, zorder=2)
        ax.text(yr, AXIS_Y - 0.22, str(yr),
                ha="center", va="top",
                fontsize=9, color=TICK_COLOR, fontweight="bold")

    # ── 影响关系箭头（画在卡片之前）────────────────────────────────────
    for rel in relationships:
        src, dst = rel.get("from"), rel.get("to")
        if src not in positions or dst not in positions:
            continue
        x0, y0 = positions[src]
        x1, y1 = positions[dst]
        cat_src = paper_map.get(src, {}).get("category", "method")
        color = PALETTE.get(cat_src, FALLBACK)["face"]

        # 用贝塞尔曲线：从卡片边缘出发，经过时间轴高度，到达目标
        # 简化：直接用 annotate 的 arc 连接
        rad = 0.25 if y0 == y1 else 0.0
        ax.annotate(
            "", xy=(x1, y1), xytext=(x0, y0),
            arrowprops=dict(
                arrowstyle="-|>",
                color=color + "AA",   # 半透明
                lw=1.4, mutation_scale=10,
                connectionstyle=f"arc3,rad={rad}",
            ),
            zorder=1,
        )

    # ── 论文卡片 ─────────────────────────────────────────────────────────
    for p in papers:
        pid = p["id"]
        cx, cy = positions[pid]
        cat = p.get("category", "foundational")
        style = PALETTE.get(cat, FALLBACK)

        if cat == "mine":
            # 特殊标记：红色描边 + 五角星图标
            card = FancyBboxPatch(
                (cx - CARD_W / 2, cy - CARD_H / 2), CARD_W, CARD_H,
                boxstyle="round,pad=0.08",
                facecolor=style["face"] + "22",
                edgecolor=style["face"], linewidth=2.5, zorder=3,
            )
            ax.add_patch(card)
            ax.plot(cx - CARD_W / 2 + 0.18, cy + 0.05, "*",
                    color=style["face"], markersize=12, zorder=4)
        else:
            draw_shadow_card(ax, cx, cy, CARD_W, CARD_H, style["face"])

        # 连接到时间轴的垂直线
        ax.plot([cx, cx], [AXIS_Y, cy - CARD_H / 2 * np.sign(cy)],
                color=AXIS_COLOR, linewidth=1.2, linestyle="--",
                zorder=1, alpha=0.6)

        # 卡片文字
        title_txt = p["title"]
        if len(title_txt) > 14:
            title_txt = title_txt[:12] + ".."

        if cat == "mine":
            text_x = cx + 0.1
            ax.text(text_x, cy + 0.07, title_txt,
                    ha="center", va="center", fontsize=8.5,
                    fontweight="bold", color=style["face"], zorder=4)
            ax.text(text_x, cy - 0.10,
                    p.get("contribution", "")[:18],
                    ha="center", va="center", fontsize=7,
                    color=style["face"], alpha=0.75, zorder=4)
        else:
            ax.text(cx, cy + 0.09, title_txt,
                    ha="center", va="center", fontsize=8.5,
                    fontweight="bold", color=style["text"], zorder=4)
            contrib = p.get("contribution", "")[:20]
            if contrib:
                ax.text(cx, cy - 0.10, contrib,
                        ha="center", va="center", fontsize=7,
                        color=style["text"], alpha=0.80, zorder=4)

    # ── 图例 ──────────────────────────────────────────────────────────────
    shown = {p.get("category", "foundational") for p in papers}
    handles = [
        mpatches.Patch(facecolor=PALETTE.get(c, FALLBACK)["face"],
                       label=PALETTE.get(c, FALLBACK)["label"],
                       edgecolor="white", linewidth=1)
        for c in PALETTE if c in shown
    ]
    ax.legend(handles=handles, loc="lower right",
              fontsize=9, framealpha=0.85, frameon=True,
              edgecolor=AXIS_COLOR, ncol=len(handles))

    # ── 标题 ─────────────────────────────────────────────────────────────
    fig.suptitle(chart_title, fontsize=13, fontweight="bold",
                 color="#1E293B", y=0.97)

    plt.tight_layout(rect=[0, 0.02, 1, 0.95])

    # ── 保存 ─────────────────────────────────────────────────────────────
    out = Path(output_stem)
    out.parent.mkdir(parents=True, exist_ok=True)
    png_path = out.with_suffix(".png")
    svg_path = out.with_suffix(".svg")
    fig.savefig(png_path, dpi=300, bbox_inches="tight",
                facecolor=BG_COLOR)
    fig.savefig(svg_path, bbox_inches="tight",
                facecolor=BG_COLOR)
    plt.close(fig)
    print(f"[timeline] PNG → {png_path}")
    print(f"[timeline] SVG → {svg_path}")


# ── CLI ──────────────────────────────────────────────────────────────────
def main():
    parser = argparse.ArgumentParser(description="研究脉络图生成工具")
    parser.add_argument("--input",  "-i", help="JSON 数据文件路径")
    parser.add_argument("--output", "-o",
                        default="workspace/outputs/figures/timeline",
                        help="输出文件路径（不含扩展名）")
    parser.add_argument("--title", help="图表标题（覆盖 JSON 中的 title）")
    parser.add_argument("--demo", action="store_true", help="使用内置演示数据")
    args = parser.parse_args()

    if args.demo:
        spec   = demo_spec()
        output = "workspace/outputs/figures/timeline_demo"
    elif args.input:
        with open(args.input, "r", encoding="utf-8") as f:
            spec = json.load(f)
        output = args.output
    else:
        parser.print_help()
        sys.exit(1)

    if args.title:
        spec["title"] = args.title

    draw_timeline(spec, output)


if __name__ == "__main__":
    main()
