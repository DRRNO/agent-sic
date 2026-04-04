"""
confusion_matrix.py — 混淆矩阵模板

适用场景：分类任务的混淆矩阵可视化，支持归一化，适合论文插图。
使用方式：Claude 读取本模板，按实际标签和预测结果填充后写入 workspace/ 并运行。

依赖：pip install matplotlib seaborn numpy scikit-learn SciencePlots（可选）
"""

import matplotlib.pyplot as plt
import matplotlib
import seaborn as sns
import numpy as np
from pathlib import Path

# ── 可选：顶会排版风格（需要 pip install SciencePlots）────────────────
# import scienceplots
# plt.style.use(["science", "ieee", "no-latex"])

# ── 数据配置（Claude 根据用户实际任务填充）──────────────────────────
# 方式一：直接提供混淆矩阵数组
# CM = np.array([
#     [120,  5,  3],
#     [  8, 98,  4],
#     [  2,  6, 110],
# ])
# CLASS_NAMES = ["类别A", "类别B", "类别C"]

# 方式二：从预测标签计算（更常用）
from sklearn.metrics import confusion_matrix as sk_cm

Y_TRUE = [0, 1, 2, 0, 1, 2, 0, 1, 2]   # Claude 替换为实际真实标签列表
Y_PRED = [0, 1, 1, 0, 1, 2, 0, 0, 2]   # Claude 替换为实际预测标签列表
CLASS_NAMES = ["Class A", "Class B", "Class C"]   # Claude 替换为实际类别名

CM = sk_cm(Y_TRUE, Y_PRED)

# ── 归一化配置 ────────────────────────────────────────────────────────
# "true"  → 按真实标签归一化（每行和为 1，显示召回率分布）
# "pred"  → 按预测归一化（每列和为 1，显示精准率分布）
# "all"   → 按总数归一化
# None    → 不归一化，显示原始计数
NORMALIZE = "true"   # Claude 按需修改

if NORMALIZE is not None:
    if NORMALIZE == "true":
        CM_PLOT = CM.astype(float) / CM.sum(axis=1, keepdims=True)
    elif NORMALIZE == "pred":
        CM_PLOT = CM.astype(float) / CM.sum(axis=0, keepdims=True)
    elif NORMALIZE == "all":
        CM_PLOT = CM.astype(float) / CM.sum()
    fmt = ".2f"
    vmax = 1.0
else:
    CM_PLOT = CM
    fmt = "d"
    vmax = None

# ── 绘图 ─────────────────────────────────────────────────────────────
matplotlib.rcParams["font.size"] = 11

fig, ax = plt.subplots(figsize=(len(CLASS_NAMES) * 1.5 + 1.5,
                                 len(CLASS_NAMES) * 1.5 + 1.0))

sns.heatmap(
    CM_PLOT,
    annot=True, fmt=fmt,
    cmap="Blues",
    xticklabels=CLASS_NAMES,
    yticklabels=CLASS_NAMES,
    vmin=0, vmax=vmax,
    linewidths=0.5, linecolor="white",
    square=True,
    ax=ax,
)

ax.set_xlabel("Predicted Label", labelpad=10)
ax.set_ylabel("True Label", labelpad=10)
ax.set_title("{CHART_TITLE}")   # Claude 替换为实际标题，如 "Confusion Matrix on Test Set"

plt.tight_layout()

# ── 输出 ─────────────────────────────────────────────────────────────
OUT = Path("workspace/outputs/figures/{OUTPUT_NAME}")   # Claude 替换为输出路径
OUT.parent.mkdir(parents=True, exist_ok=True)
fig.savefig(OUT.with_suffix(".pdf"), bbox_inches="tight")
fig.savefig(OUT.with_suffix(".png"), dpi=300, bbox_inches="tight")
plt.close(fig)
print(f"[confusion_matrix] PDF → {OUT.with_suffix('.pdf')}")
print(f"[confusion_matrix] PNG → {OUT.with_suffix('.png')}")
