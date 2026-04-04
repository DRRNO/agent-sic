"""
roc_curve.py — ROC / AUC 曲线模板

适用场景：二分类或多分类任务的 ROC 曲线，适合论文插图。
使用方式：Claude 读取本模板，按实际标签和预测概率填充后写入 workspace/ 并运行。

依赖：pip install matplotlib numpy scikit-learn SciencePlots（可选）
"""

import matplotlib.pyplot as plt
import matplotlib
import numpy as np
from pathlib import Path
from sklearn.metrics import roc_curve, auc
from sklearn.preprocessing import label_binarize

# ── 可选：顶会排版风格 ────────────────────────────────────────────────
# import scienceplots
# plt.style.use(["science", "ieee", "no-latex"])

# ── 配置（Claude 根据实际任务填充）──────────────────────────────────

# 二分类示例：
# Y_TRUE   — 真实标签（0 / 1）
# Y_SCORE  — 模型对正类的预测概率（一维数组）
# CLASS_NAMES — 二元时只需两个名称，多类时列出所有类别

TASK = "binary"   # "binary" 或 "multiclass"

if TASK == "binary":
    # ── 二分类（Claude 替换以下数据）──────────────────────────────────
    Y_TRUE  = np.array([0, 0, 1, 1, 0, 1, 1, 0, 1, 0])
    Y_SCORE = np.array([0.1, 0.4, 0.35, 0.8, 0.2, 0.9, 0.7, 0.3, 0.85, 0.15])
    LABEL_NAME = "Positive"   # 正类名称

    fpr, tpr, _ = roc_curve(Y_TRUE, Y_SCORE)
    roc_auc = auc(fpr, tpr)

    matplotlib.rcParams["font.size"] = 11
    fig, ax = plt.subplots(figsize=(4.5, 4.0))

    ax.plot(fpr, tpr, lw=2, label=f"{LABEL_NAME} (AUC = {roc_auc:.3f})")
    ax.plot([0, 1], [0, 1], "k--", lw=1, alpha=0.6, label="Random")

    ax.set_xlim([0.0, 1.0])
    ax.set_ylim([0.0, 1.05])
    ax.set_xlabel("False Positive Rate")
    ax.set_ylabel("True Positive Rate")
    ax.set_title("{CHART_TITLE}")   # Claude 替换为实际标题
    ax.legend(loc="lower right")
    ax.spines["top"].set_visible(False)
    ax.spines["right"].set_visible(False)

else:
    # ── 多分类（One-vs-Rest，Claude 替换以下数据）──────────────────────
    CLASS_NAMES = ["Class A", "Class B", "Class C"]   # Claude 替换为实际类别
    N_CLASSES = len(CLASS_NAMES)

    # Y_TRUE_RAW  — 原始标签（整数，如 0/1/2）
    # Y_SCORE_ALL — 每个样本对每个类别的预测概率（shape: n_samples × n_classes）
    Y_TRUE_RAW  = np.array([0, 0, 1, 1, 2, 2, 0, 1, 2, 1])
    Y_SCORE_ALL = np.random.dirichlet(np.ones(N_CLASSES), size=len(Y_TRUE_RAW))
    # ── 以上三行由 Claude 替换为实际数据 ─────────────────────────────

    Y_TRUE_BIN = label_binarize(Y_TRUE_RAW, classes=list(range(N_CLASSES)))

    # 计算每类 ROC
    fpr_dict, tpr_dict, roc_auc_dict = {}, {}, {}
    for i in range(N_CLASSES):
        fpr_dict[i], tpr_dict[i], _ = roc_curve(Y_TRUE_BIN[:, i], Y_SCORE_ALL[:, i])
        roc_auc_dict[i] = auc(fpr_dict[i], tpr_dict[i])

    # 宏平均 ROC（macro-average）
    all_fpr = np.unique(np.concatenate([fpr_dict[i] for i in range(N_CLASSES)]))
    mean_tpr = np.zeros_like(all_fpr)
    for i in range(N_CLASSES):
        mean_tpr += np.interp(all_fpr, fpr_dict[i], tpr_dict[i])
    mean_tpr /= N_CLASSES
    macro_auc = auc(all_fpr, mean_tpr)

    # 配色
    COLORS = ["#2563EB", "#059669", "#D97706", "#7C3AED", "#DC2626"]

    matplotlib.rcParams["font.size"] = 11
    fig, ax = plt.subplots(figsize=(5.0, 4.5))

    # 每类曲线
    for i in range(N_CLASSES):
        ax.plot(fpr_dict[i], tpr_dict[i],
                lw=1.5, color=COLORS[i % len(COLORS)],
                label=f"{CLASS_NAMES[i]} (AUC={roc_auc_dict[i]:.3f})")

    # 宏平均
    ax.plot(all_fpr, mean_tpr, "k-", lw=2,
            label=f"Macro avg (AUC={macro_auc:.3f})")
    ax.plot([0, 1], [0, 1], "k--", lw=1, alpha=0.4)

    ax.set_xlim([0.0, 1.0])
    ax.set_ylim([0.0, 1.05])
    ax.set_xlabel("False Positive Rate")
    ax.set_ylabel("True Positive Rate")
    ax.set_title("{CHART_TITLE}")   # Claude 替换为实际标题
    ax.legend(loc="lower right", fontsize=9)
    ax.spines["top"].set_visible(False)
    ax.spines["right"].set_visible(False)

# ── 输出（二分类和多分类共用）────────────────────────────────────────
plt.tight_layout()
OUT = Path("workspace/outputs/figures/{OUTPUT_NAME}")   # Claude 替换为输出路径
OUT.parent.mkdir(parents=True, exist_ok=True)
fig.savefig(OUT.with_suffix(".pdf"), bbox_inches="tight")
fig.savefig(OUT.with_suffix(".png"), dpi=300, bbox_inches="tight")
plt.close(fig)
print(f"[roc_curve] PDF → {OUT.with_suffix('.pdf')}")
print(f"[roc_curve] PNG → {OUT.with_suffix('.png')}")
