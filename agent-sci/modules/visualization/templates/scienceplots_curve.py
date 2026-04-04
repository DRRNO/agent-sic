"""
scienceplots_curve.py — SciencePlots 训练曲线模板

适用场景：需要符合顶会（IEEE / Nature / Science）排版标准的投稿用图。
使用方式：Claude 读取本模板，按实际数据和指标名填充后写入 workspace/ 并运行。

依赖：pip install SciencePlots matplotlib pandas numpy
注意：SciencePlots 会覆盖字体设置，建议坐标轴标签使用英文（--lang en）。

编译命令（示例）：
    python workspace/outputs/figures/my_curve.py
"""

import matplotlib.pyplot as plt
import scienceplots          # noqa: F401 — side-effect: registers styles
import pandas as pd
import numpy as np
from pathlib import Path

# ── 样式配置 ─────────────────────────────────────────────────────────
# 可选组合：["science", "ieee"] / ["science", "nature"] / ["science", "no-latex"]
# 若本机无 LaTeX，用 "no-latex" 避免报错：["science", "ieee", "no-latex"]
plt.style.use(["science", "ieee"])

# ── 数据加载（按需修改路径和列名）───────────────────────────────────
CSV_PATH = "workspace/experiments/{EXP_NAME}/results/log.csv"
df = pd.read_csv(CSV_PATH)
epochs = df["epoch"].values

# ── 指标配置（可添加多个子图）────────────────────────────────────────
METRICS = [
    {"train": "train_loss", "val": "val_loss",   "ylabel": "Loss",     "best": "min"},
    {"train": "train_acc",  "val": "val_acc",    "ylabel": "Accuracy", "best": "max"},
]

# ── 绘图 ─────────────────────────────────────────────────────────────
n = len(METRICS)
fig, axes = plt.subplots(1, n, figsize=(3.5 * n, 2.5))   # IEEE 单栏 ≈ 3.5 英寸
if n == 1:
    axes = [axes]

for ax, m in zip(axes, METRICS):
    train_vals = df[m["train"]].values if m["train"] in df.columns else None
    val_vals   = df[m["val"]].values   if m["val"]   in df.columns else None

    if train_vals is not None:
        ax.plot(epochs, train_vals, label="Train")
        best_fn = np.argmin if m["best"] == "min" else np.argmax
        bi = best_fn(train_vals)
        ax.scatter(epochs[bi], train_vals[bi], zorder=5)

    if val_vals is not None:
        ax.plot(epochs, val_vals, label="Val")
        best_fn = np.argmin if m["best"] == "min" else np.argmax
        bi = best_fn(val_vals)
        ax.scatter(epochs[bi], val_vals[bi], zorder=5)

    ax.set_xlabel("Epoch")
    ax.set_ylabel(m["ylabel"])
    ax.legend()

fig.tight_layout()

# ── 输出（PDF 投稿 + PNG 预览）──────────────────────────────────────
OUT = Path("workspace/outputs/figures/{OUTPUT_NAME}")
OUT.parent.mkdir(parents=True, exist_ok=True)
fig.savefig(OUT.with_suffix(".pdf"))
fig.savefig(OUT.with_suffix(".png"), dpi=300)
plt.close(fig)
print(f"[scienceplots] PDF → {OUT.with_suffix('.pdf')}")
print(f"[scienceplots] PNG → {OUT.with_suffix('.png')}")
