"""
plot_training.py — 训练曲线绘制工具

功能：
    读取训练日志 CSV，绘制 Loss / Accuracy / 自定义指标 曲线图
    支持 train/val 双线对比，自动标注最优点，导出 PDF + PNG

用法：
    python scripts/plot_training.py --input experiments/exp1/results/log.csv
    python scripts/plot_training.py --input log.csv --metrics loss acc --output figures/
    python scripts/plot_training.py --input log.csv --smooth 0.8 --lang zh

CSV 格式（至少包含 epoch 列）：
    epoch,train_loss,val_loss,train_acc,val_acc
    1,1.234,1.456,0.456,0.423
    ...
"""

import argparse
import os
import sys
import pandas as pd
import matplotlib.pyplot as plt
import matplotlib
import numpy as np
from pathlib import Path

# ── 中文字体配置 ────────────────────────────────────────────────────
def setup_font(lang="zh"):
    if lang == "zh":
        candidates = ["Microsoft YaHei", "SimHei", "STHeiti", "WenQuanYi Micro Hei"]
        for font in candidates:
            try:
                matplotlib.rcParams["font.family"] = font
                plt.figure()
                plt.title("测试")
                plt.close()
                break
            except Exception:
                continue
    matplotlib.rcParams["axes.unicode_minus"] = False
    matplotlib.rcParams["font.size"] = 12


# ── 平滑函数（指数移动平均）────────────────────────────────────────
def smooth(values, weight=0.8):
    smoothed = []
    last = values[0]
    for v in values:
        last = last * weight + v * (1 - weight)
        smoothed.append(last)
    return smoothed


# ── 学术风格配置 ─────────────────────────────────────────────────────
STYLE = {
    "figure.figsize": (8, 5),
    "axes.spines.top": False,
    "axes.spines.right": False,
    "axes.linewidth": 1.2,
    "lines.linewidth": 2.0,
    "grid.alpha": 0.4,
    "grid.linestyle": "--",
    "savefig.dpi": 300,
    "savefig.bbox": "tight",
    "legend.framealpha": 0.9,
    "legend.fontsize": 10,
}

COLORS = ["#2878B5", "#E87D0D", "#9AC9DB", "#F8AC8C", "#C82423", "#FF8884"]


def plot_metric(ax, df, metric_name, smooth_weight, colors, lang="zh"):
    """绘制单个指标的 train/val 双线"""
    train_col = f"train_{metric_name}"
    val_col = f"val_{metric_name}"
    epochs = df["epoch"].values

    has_train = train_col in df.columns
    has_val = val_col in df.columns

    # 如果没有 train_/val_ 前缀，直接用列名
    if not has_train and not has_val and metric_name in df.columns:
        vals = df[metric_name].values
        raw = ax.plot(epochs, vals, color=colors[0], alpha=0.3, linewidth=1)
        ax.plot(epochs, smooth(vals.tolist(), smooth_weight),
                color=colors[0], label=metric_name)
    else:
        ci = 0
        for col, label_zh, label_en in [
            (train_col, "训练集", "Train"),
            (val_col, "验证集", "Val"),
        ]:
            if col in df.columns:
                vals = df[col].values
                ax.plot(epochs, vals, color=colors[ci], alpha=0.25, linewidth=1)
                smoothed = smooth(vals.tolist(), smooth_weight)
                label = label_zh if lang == "zh" else label_en
                line, = ax.plot(epochs, smoothed, color=colors[ci], label=label)

                # 标注最优点
                if "loss" in metric_name:
                    best_idx = np.argmin(smoothed)
                else:
                    best_idx = np.argmax(smoothed)
                ax.scatter(epochs[best_idx], smoothed[best_idx],
                           color=colors[ci], s=60, zorder=5)
                ax.annotate(f"{smoothed[best_idx]:.4f}",
                            (epochs[best_idx], smoothed[best_idx]),
                            textcoords="offset points", xytext=(6, 6),
                            fontsize=9, color=colors[ci])
                ci += 1

    ylabel = metric_name.replace("_", " ").title()
    xlabel = "Epoch（轮次）" if lang == "zh" else "Epoch"
    ax.set_xlabel(xlabel)
    ax.set_ylabel(ylabel)
    title = f"{ylabel} 曲线" if lang == "zh" else f"{ylabel} Curve"
    ax.set_title(title)
    ax.legend()
    ax.grid(True)


def main():
    parser = argparse.ArgumentParser(description="训练曲线绘制工具")
    parser.add_argument("--input", "-i", required=True, help="CSV 文件路径")
    parser.add_argument("--output", "-o", default=None,
                        help="输出目录（默认与输入文件同目录）")
    parser.add_argument("--metrics", "-m", nargs="+", default=None,
                        help="要绘制的指标名（如 loss acc），默认自动检测")
    parser.add_argument("--smooth", "-s", type=float, default=0.6,
                        help="平滑系数 0~1，0=不平滑，默认 0.6")
    parser.add_argument("--lang", "-l", choices=["zh", "en"], default="zh",
                        help="图表语言：zh（中文）/ en（英文），默认 zh")
    parser.add_argument("--name", "-n", default=None,
                        help="图表文件名前缀（默认用输入文件名）")
    args = parser.parse_args()

    # ── 读取数据 ──────────────────────────────────────────────────
    input_path = Path(args.input)
    if not input_path.exists():
        print(f"[错误] 找不到文件: {input_path}")
        sys.exit(1)

    df = pd.read_csv(input_path)
    if "epoch" not in df.columns:
        print("[错误] CSV 必须包含 'epoch' 列")
        sys.exit(1)

    # ── 自动检测指标 ──────────────────────────────────────────────
    if args.metrics is None:
        all_cols = set(df.columns) - {"epoch"}
        metrics = set()
        for col in all_cols:
            for prefix in ["train_", "val_"]:
                if col.startswith(prefix):
                    metrics.add(col[len(prefix):])
                else:
                    metrics.add(col)
        args.metrics = sorted(metrics)

    print(f"[信息] 检测到指标: {args.metrics}")

    # ── 输出目录 ──────────────────────────────────────────────────
    out_dir = Path(args.output) if args.output else input_path.parent
    out_dir.mkdir(parents=True, exist_ok=True)
    prefix = args.name or input_path.stem

    # ── 绘图 ──────────────────────────────────────────────────────
    setup_font(args.lang)
    plt.rcParams.update(STYLE)

    n = len(args.metrics)
    if n == 0:
        print("[错误] 未找到可绘制的指标列")
        sys.exit(1)

    fig, axes = plt.subplots(1, n, figsize=(8 * n, 5))
    if n == 1:
        axes = [axes]

    for ax, metric in zip(axes, args.metrics):
        plot_metric(ax, df, metric, args.smooth, COLORS, args.lang)

    plt.tight_layout()

    pdf_path = out_dir / f"{prefix}_curves.pdf"
    png_path = out_dir / f"{prefix}_curves.png"
    plt.savefig(pdf_path)
    plt.savefig(png_path)
    plt.close()

    print(f"[完成] 已保存：")
    print(f"  PDF: {pdf_path}")
    print(f"  PNG: {png_path}")


if __name__ == "__main__":
    main()
