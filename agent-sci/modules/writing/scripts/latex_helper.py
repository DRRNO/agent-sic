"""
latex_helper.py — LaTeX 论文辅助工具

功能：
    compile  — 编译 .tex 文件，清晰显示错误（过滤无关日志）
    wordcount — 统计正文词数（排除注释和命令）
    check    — 检查常见写作问题（未引用图表、缺 label 等）
    clean    — 清理编译辅助文件（.aux .log .bbl .out 等）

用法：
    python latex_helper.py compile  --input paper.tex
    python latex_helper.py compile  --input paper.tex --engine xelatex
    python latex_helper.py wordcount --input paper.tex
    python latex_helper.py check    --input paper.tex
    python latex_helper.py clean    --input paper.tex

依赖：
    compile：需要本地安装 pdflatex / xelatex（MiKTeX 或 TeX Live）
    其余命令：纯 Python，无外部依赖
"""

import argparse
import re
import subprocess
import sys
from pathlib import Path


# ── compile ──────────────────────────────────────────────────────────
def compile_tex(input_path: Path, engine: str = "pdflatex") -> None:
    """编译 .tex 文件，过滤噪音日志，清晰展示错误和警告。"""
    if not input_path.exists():
        print(f"[错误] 找不到文件：{input_path}")
        sys.exit(1)

    out_dir = input_path.parent
    cmd = [
        engine,
        "-interaction=nonstopmode",
        f"-output-directory={out_dir}",
        str(input_path),
    ]
    print(f"[compile] 运行：{' '.join(cmd)}")
    result = subprocess.run(cmd, capture_output=True, text=True)

    # 过滤：只显示错误、警告、overfull/underfull
    lines = (result.stdout + result.stderr).splitlines()
    important = []
    capture = False
    for line in lines:
        if line.startswith("!"):          # LaTeX 错误
            capture = True
        if capture:
            important.append(line)
            if line.strip() == "":
                capture = False
        elif any(kw in line for kw in ["Warning", "Overfull", "Underfull"]):
            important.append(line)

    if result.returncode == 0:
        pdf_path = out_dir / input_path.with_suffix(".pdf").name
        print(f"[compile] 成功 → {pdf_path}")
        if important:
            print("\n[警告]")
            for l in important:
                print(" ", l)
    else:
        print(f"[compile] 编译失败（exit code {result.returncode}）")
        if important:
            print("\n[错误详情]")
            for l in important:
                print(" ", l)
        else:
            # 若过滤后无内容，输出末尾 30 行作为参考
            print("\n[日志末尾]")
            for l in lines[-30:]:
                print(" ", l)
        sys.exit(1)


# ── wordcount ─────────────────────────────────────────────────────────
def wordcount(input_path: Path) -> None:
    """统计正文词数（排除注释行和 LaTeX 命令参数）。"""
    if not input_path.exists():
        print(f"[错误] 找不到文件：{input_path}")
        sys.exit(1)

    text = input_path.read_text(encoding="utf-8", errors="ignore")

    # 移除注释行
    text = re.sub(r"%.*", "", text)
    # 移除 LaTeX 命令（保留命令参数中的文字）
    text = re.sub(r"\\[a-zA-Z]+\*?(\[.*?\])?(\{.*?\})?", " ", text)
    # 移除数学环境内容（简化处理）
    text = re.sub(r"\$\$.*?\$\$", " ", text, flags=re.DOTALL)
    text = re.sub(r"\$.*?\$", " ", text)
    # 移除 begin/end 块命令（equation, figure, table 等）
    text = re.sub(r"\\begin\{.*?\}.*?\\end\{.*?\}", " ", text, flags=re.DOTALL)
    # 移除标点符号
    text = re.sub(r"[^a-zA-Z\s]", " ", text)

    words = [w for w in text.split() if len(w) > 1]
    print(f"[wordcount] 文件：{input_path.name}")
    print(f"[wordcount] 估算词数（英文正文）：{len(words):,} 词")
    print("            注：该数字为估算值，排除了命令和数学公式。")


# ── check ─────────────────────────────────────────────────────────────
def check_paper(input_path: Path) -> None:
    """检查常见 LaTeX 写作问题。"""
    if not input_path.exists():
        print(f"[错误] 找不到文件：{input_path}")
        sys.exit(1)

    text = input_path.read_text(encoding="utf-8", errors="ignore")
    issues = []

    # 1. 图表有 label 但未被引用
    labels = set(re.findall(r"\\label\{(.*?)\}", text))
    refs   = set(re.findall(r"\\(?:ref|cref|autoref|eqref)\{(.*?)\}", text))
    unused = labels - refs
    for lbl in sorted(unused):
        issues.append(f"⚠ label 未被引用：\\label{{{lbl}}}")

    # 2. ref 引用了不存在的 label
    missing = refs - labels
    for ref in sorted(missing):
        issues.append(f"⚠ 引用了未定义的 label：\\ref{{{ref}}}")

    # 3. 图表没有 caption
    fig_blocks = re.findall(r"\\begin\{figure\}.*?\\end\{figure\}", text, re.DOTALL)
    for i, blk in enumerate(fig_blocks, 1):
        if "\\caption" not in blk:
            issues.append(f"⚠ 第 {i} 个 figure 环境缺少 \\caption")

    tab_blocks = re.findall(r"\\begin\{table\}.*?\\end\{table\}", text, re.DOTALL)
    for i, blk in enumerate(tab_blocks, 1):
        if "\\caption" not in blk:
            issues.append(f"⚠ 第 {i} 个 table 环境缺少 \\caption")

    # 4. 使用了 \cite 而非 \citep / \citet（提示，非错误）
    bare_cites = re.findall(r"(?<!p)(?<!t)\\cite\{", text)
    if bare_cites:
        issues.append(f"ℹ 检测到 {len(bare_cites)} 处 \\cite{{}}，"
                      "建议用 \\citep{{}} 或 \\citet{{}} 以区分括号和文内引用")

    # 5. 双引号（应用 `` '' 而非 ""）
    double_quotes = re.findall(r'"[^"]{1,40}"', text)
    if double_quotes:
        issues.append(f"⚠ 检测到 {len(double_quotes)} 处直引号 \"...\"，"
                      "LaTeX 中应使用 ``...''")

    # 6. 数字 < 10 用数字而非英文（简单提示）
    bare_digits = re.findall(r"(?<![\\$\-])\b[1-9]\b(?![%.])", text)
    if len(bare_digits) > 5:
        issues.append(f"ℹ 文中出现 {len(bare_digits)} 处单位数字（1–9），"
                      "建议 <10 的数字写成英文单词")

    print(f"[check] 文件：{input_path.name}")
    if issues:
        print(f"[check] 发现 {len(issues)} 个问题：\n")
        for issue in issues:
            print(" ", issue)
    else:
        print("[check] 未发现常见问题。")


# ── clean ─────────────────────────────────────────────────────────────
def clean(input_path: Path) -> None:
    """清理 LaTeX 编译产生的辅助文件。"""
    suffixes = [".aux", ".log", ".bbl", ".blg", ".out", ".toc",
                ".lof", ".lot", ".fls", ".fdb_latexmk", ".synctex.gz"]
    stem = input_path.parent / input_path.stem
    removed = []
    for suf in suffixes:
        target = stem.parent / (stem.name + suf)
        if target.exists():
            target.unlink()
            removed.append(target.name)

    if removed:
        print(f"[clean] 已删除 {len(removed)} 个辅助文件：")
        for f in removed:
            print(f"  {f}")
    else:
        print("[clean] 无辅助文件需要清理。")


# ── CLI ───────────────────────────────────────────────────────────────
def main():
    parser = argparse.ArgumentParser(description="LaTeX 论文辅助工具")
    sub = parser.add_subparsers(dest="command")

    p_compile = sub.add_parser("compile", help="编译 .tex 文件")
    p_compile.add_argument("--input", "-i", required=True, help=".tex 文件路径")
    p_compile.add_argument("--engine", "-e", default="pdflatex",
                           choices=["pdflatex", "xelatex", "lualatex"],
                           help="LaTeX 引擎（默认 pdflatex）")

    p_wc = sub.add_parser("wordcount", help="统计正文词数")
    p_wc.add_argument("--input", "-i", required=True, help=".tex 文件路径")

    p_check = sub.add_parser("check", help="检查常见写作问题")
    p_check.add_argument("--input", "-i", required=True, help=".tex 文件路径")

    p_clean = sub.add_parser("clean", help="清理辅助文件")
    p_clean.add_argument("--input", "-i", required=True, help=".tex 文件路径")

    args = parser.parse_args()
    if not args.command:
        parser.print_help()
        sys.exit(0)

    input_path = Path(args.input)
    if args.command == "compile":
        compile_tex(input_path, args.engine)
    elif args.command == "wordcount":
        wordcount(input_path)
    elif args.command == "check":
        check_paper(input_path)
    elif args.command == "clean":
        clean(input_path)


if __name__ == "__main__":
    main()
