"""
make_table.py — 论文三线表生成工具

功能：
    将 CSV / 手动数据 转换为标准学术三线表
    同时输出 LaTeX (booktabs) 格式 和 Markdown 格式
    支持自动加粗最优值（最大/最小）

用法：
    python scripts/make_table.py --input results.csv
    python scripts/make_table.py --input results.csv --bold-max acc f1 --bold-min loss
    python scripts/make_table.py --input results.csv --output figures/table1 --caption "主实验结果对比"
    python scripts/make_table.py --demo   # 用内置示例数据测试

LaTeX 依赖：\\usepackage{booktabs} \\usepackage{multirow}（可选）
"""

import argparse
import sys
import pandas as pd
import numpy as np
from pathlib import Path


# ── 工具函数 ──────────────────────────────────────────────────────────────────

def bold_latex(val: str) -> str:
    return f"\\textbf{{{val}}}"

def bold_md(val: str) -> str:
    return f"**{val}**"

def format_val(v, decimals=2) -> str:
    """格式化数值，保留指定小数位"""
    if isinstance(v, float) or isinstance(v, np.floating):
        return f"{v:.{decimals}f}"
    return str(v)


def find_best_indices(series: pd.Series, mode: str) -> list:
    """找到列中最优值的索引（支持并列最优）"""
    numeric = pd.to_numeric(series, errors="coerce")
    if numeric.isna().all():
        return []
    if mode == "max":
        best = numeric.max()
    else:
        best = numeric.min()
    return list(numeric[numeric == best].index)


# ── LaTeX 三线表生成 ──────────────────────────────────────────────────────────

def to_latex(df: pd.DataFrame, bold_max: list, bold_min: list,
             caption: str, label: str, decimals: int) -> str:
    col_fmt = "l" + "c" * (len(df.columns) - 1)
    lines = []
    lines.append("\\begin{table}[htbp]")
    lines.append("  \\centering")
    lines.append(f"  \\caption{{{caption}}}")
    lines.append(f"  \\label{{tab:{label}}}")
    lines.append(f"  \\begin{{tabular}}{{{col_fmt}}}")
    lines.append("    \\toprule")

    # 表头
    header = " & ".join(str(c) for c in df.columns) + " \\\\"
    lines.append(f"    {header}")
    lines.append("    \\midrule")

    # 预计算每列的最优行
    best_rows = {}
    for col in df.columns:
        col_str = str(col)
        if col_str in bold_max:
            best_rows[col] = (find_best_indices(df[col], "max"), "max")
        elif col_str in bold_min:
            best_rows[col] = (find_best_indices(df[col], "min"), "min")
        else:
            best_rows[col] = ([], None)

    # 数据行
    for idx, row in df.iterrows():
        cells = []
        for col in df.columns:
            val_str = format_val(row[col], decimals)
            best_idxs, _ = best_rows[col]
            if idx in best_idxs:
                val_str = bold_latex(val_str)
            cells.append(val_str)
        line = " & ".join(cells) + " \\\\"
        lines.append(f"    {line}")

    lines.append("    \\bottomrule")
    lines.append("  \\end{tabular}")
    lines.append("\\end{table}")
    return "\n".join(lines)


# ── Markdown 三线表生成 ───────────────────────────────────────────────────────

def to_markdown(df: pd.DataFrame, bold_max: list, bold_min: list, decimals: int) -> str:
    # 预计算最优行
    best_rows = {}
    for col in df.columns:
        col_str = str(col)
        if col_str in bold_max:
            best_rows[col] = find_best_indices(df[col], "max")
        elif col_str in bold_min:
            best_rows[col] = find_best_indices(df[col], "min")
        else:
            best_rows[col] = []

    rows = []
    # 表头
    header = "| " + " | ".join(str(c) for c in df.columns) + " |"
    sep = "| " + " | ".join(["---"] * len(df.columns)) + " |"
    rows.append(header)
    rows.append(sep)

    # 数据行
    for idx, row in df.iterrows():
        cells = []
        for col in df.columns:
            val_str = format_val(row[col], decimals)
            if idx in best_rows[col]:
                val_str = bold_md(val_str)
            cells.append(val_str)
        rows.append("| " + " | ".join(cells) + " |")

    return "\n".join(rows)


# ── 示例数据 ─────────────────────────────────────────────────────────────────

DEMO_DATA = {
    "方法": ["Baseline", "Method-A", "Method-B", "Ours"],
    "Accuracy (%)": [72.3, 74.8, 75.2, 78.9],
    "F1 Score": [0.701, 0.732, 0.748, 0.781],
    "Loss": [0.523, 0.487, 0.461, 0.412],
    "参数量 (M)": [25.3, 28.1, 31.4, 26.7],
}


# ── 主函数 ───────────────────────────────────────────────────────────────────

def main():
    parser = argparse.ArgumentParser(description="论文三线表生成工具")
    parser.add_argument("--input", "-i", default=None, help="输入 CSV 文件路径")
    parser.add_argument("--output", "-o", default=None,
                        help="输出文件路径前缀（不含扩展名），默认与输入同目录")
    parser.add_argument("--bold-max", nargs="+", default=[],
                        metavar="COL", help="这些列取最大值时加粗（如 acc f1）")
    parser.add_argument("--bold-min", nargs="+", default=[],
                        metavar="COL", help="这些列取最小值时加粗（如 loss）")
    parser.add_argument("--caption", "-c", default="实验结果对比",
                        help="LaTeX 表格标题")
    parser.add_argument("--label", "-l", default="main_results",
                        help="LaTeX \\label 名称")
    parser.add_argument("--decimals", "-d", type=int, default=2,
                        help="数值保留小数位数，默认 2")
    parser.add_argument("--demo", action="store_true",
                        help="使用内置示例数据运行演示")
    parser.add_argument("--print-only", action="store_true",
                        help="仅打印到终端，不保存文件")
    args = parser.parse_args()

    # ── 读取数据 ──────────────────────────────────────────────────
    if args.demo:
        df = pd.DataFrame(DEMO_DATA)
        args.bold_max = args.bold_max or ["Accuracy (%)", "F1 Score"]
        args.bold_min = args.bold_min or ["Loss"]
        out_prefix = Path("figures/demo_table")
        print("[演示] 使用内置示例数据\n")
    elif args.input:
        input_path = Path(args.input)
        if not input_path.exists():
            print(f"[错误] 找不到文件: {input_path}")
            sys.exit(1)
        df = pd.read_csv(input_path)
        out_prefix = Path(args.output) if args.output else input_path.parent / input_path.stem
    else:
        print("[错误] 请指定 --input 文件或使用 --demo")
        parser.print_help()
        sys.exit(1)

    if args.output:
        out_prefix = Path(args.output)

    # ── 生成表格 ──────────────────────────────────────────────────
    latex_str = to_latex(df, args.bold_max, args.bold_min,
                         args.caption, args.label, args.decimals)
    md_str = to_markdown(df, args.bold_max, args.bold_min, args.decimals)

    # ── 输出 ──────────────────────────────────────────────────────
    print("=" * 60)
    print("【Markdown 三线表】")
    print("=" * 60)
    print(md_str)
    print()
    print("=" * 60)
    print("【LaTeX 三线表 (booktabs)】")
    print("=" * 60)
    print(latex_str)
    print()

    if not args.print_only:
        out_prefix.parent.mkdir(parents=True, exist_ok=True)
        tex_path = out_prefix.with_suffix(".tex")
        md_path = out_prefix.with_suffix(".md")
        tex_path.write_text(latex_str, encoding="utf-8")
        md_path.write_text(md_str, encoding="utf-8")
        print(f"[完成] 已保存：")
        print(f"  LaTeX : {tex_path}")
        print(f"  Markdown: {md_path}")


if __name__ == "__main__":
    main()
