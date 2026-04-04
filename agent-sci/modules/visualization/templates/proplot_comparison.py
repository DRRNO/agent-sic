"""
proplot_comparison.py — ProPlot 多实验对比曲线模板

适用场景：对比 2+ 个实验的同一指标（Loss / Acc / 自定义），
         需要出版级别的多子图排版（自动处理共享坐标轴、tick、colorbar）。
使用方式：Claude 读取本模板，按实际实验路径和指标填充后写入 workspace/ 并运行。

依赖：pip install proplot SciencePlots matplotlib pandas numpy
注意：ProPlot 与 Matplotlib 共存，import 顺序不影响功能。
"""

import proplot as pplt
import matplotlib.pyplot as plt
import scienceplots      # noqa: F401 — 可选：启用顶会排版风格
import pandas as pd
import numpy as np
from pathlib import Path

# ── 样式（可选）─────────────────────────────────────────────────────
# 与 SciencePlots 联用：在 pplt.subplots 之前调用
plt.style.use(["science", "ieee", "no-latex"])   # 无 LaTeX 时加 "no-latex"

# ── 实验配置（Claude 根据用户提供的实验填充）─────────────────────────
EXPERIMENTS = [
    {"csv": "workspace/experiments/{EXP1}/results/log.csv", "label": "Baseline"},
    {"csv": "workspace/experiments/{EXP2}/results/log.csv", "label": "Ours"},
    # 可继续添加：{"csv": "...", "label": "Ablation"}
]

# 要对比的指标列表（每个指标对应一个子图）
METRICS = [
    {"col": "val_loss",  "ylabel": "Val Loss",     "best": "min"},
    {"col": "val_acc",   "ylabel": "Val Accuracy",  "best": "max"},
]

# ── 读取数据 ─────────────────────────────────────────────────────────
dfs = []
for exp in EXPERIMENTS:
    df = pd.read_csv(exp["csv"])
    df["_label"] = exp["label"]
    dfs.append(df)

# ── ProPlot 绘图 ─────────────────────────────────────────────────────
n = len(METRICS)
# pplt.subplots 自动处理 tick 方向、spine 裁剪、共享坐标轴等
fig, axes = pplt.subplots(ncols=n, figwidth=3.5 * n, sharey=False)
if n == 1:
    axes = [axes]

for ax, m in zip(axes, METRICS):
    for df in dfs:
        if m["col"] not in df.columns:
            continue
        label = df["_label"].iloc[0]
        vals = df[m["col"]].values
        epochs = df["epoch"].values

        ax.plot(epochs, vals, label=label)

        # 标注最优点
        best_fn = np.argmin if m["best"] == "min" else np.argmax
        bi = best_fn(vals)
        ax.scatter(epochs[bi], vals[bi], zorder=5)
        ax.annotate(f"{vals[bi]:.4f}", (epochs[bi], vals[bi]),
                    textcoords="offset points", xytext=(4, 4), fontsize=7)

    ax.format(xlabel="Epoch", ylabel=m["ylabel"],
              gridminor=True, grid=True)
    ax.legend(loc="best", ncols=1)

fig.format(suptitle="{CHART_TITLE}")   # Claude 替换为实际标题

# ── 输出 ─────────────────────────────────────────────────────────────
OUT = Path("workspace/outputs/figures/{OUTPUT_NAME}")
OUT.parent.mkdir(parents=True, exist_ok=True)
fig.savefig(OUT.with_suffix(".pdf"))
fig.savefig(OUT.with_suffix(".png"), dpi=300)
print(f"[proplot] PDF → {OUT.with_suffix('.pdf')}")
print(f"[proplot] PNG → {OUT.with_suffix('.png')}")
