"""
idea.py — Idea 记录与管理工具

功能：
    new     快速创建一条新 idea 文件（用户自定义命名）
    list    列出所有 idea，支持按状态筛选（含预览和统计）
    today   显示今天记录的所有 idea
    search  按关键词搜索 idea 内容
    show    显示指定 idea 的完整内容
    status  更新指定 idea 的状态
    approve 立项：更新状态为已立项，并创建研究契约文件
    stats   统计总览（各状态计数、活跃契约、最近记录）

存储结构：
    workspace/ideas/
    ├── YYYY-MM/
    │   └── YYYYMMDD_{name}.md
    └── contracts/
        └── {name}_contract.md

用法：
    python modules/ideas/scripts/idea.py new --name attention_bias
    python modules/ideas/scripts/idea.py new --name "多模态融合改进" --status 孵化中
    python modules/ideas/scripts/idea.py list
    python modules/ideas/scripts/idea.py list --status 孵化中
    python modules/ideas/scripts/idea.py today
    python modules/ideas/scripts/idea.py search transformer
    python modules/ideas/scripts/idea.py show attention_bias
    python modules/ideas/scripts/idea.py status attention_bias 已立项
    python modules/ideas/scripts/idea.py approve attention_bias
    python modules/ideas/scripts/idea.py stats
"""

import argparse
import sys
import re
from datetime import datetime
from pathlib import Path
from typing import Optional


# ── 路径配置 ─────────────────────────────────────────────────────────────────
ROOT = Path(__file__).parent.parent.parent.parent   # agent-sci/
WORKSPACE = ROOT / "workspace" / "ideas"
TEMPLATE = Path(__file__).parent.parent / "templates" / "idea_canvas.md"
CONTRACT_TEMPLATE = Path(__file__).parent.parent / "templates" / "research_contract.md"
CONTRACTS_DIR = WORKSPACE / "contracts"

STATUS_OPTIONS = ["孵化中", "已立项", "已放弃", "已完成"]

STATUS_EMOJI = {
    "孵化中": "🌱",
    "已立项": "🚀",
    "已放弃": "🗑️",
    "已完成": "✅",
}


def render_progress_bar(done: int, total: int, width: int = 6) -> str:
    """生成 ASCII 进度条，如 ▓▓░░░░ 2/6"""
    if total == 0:
        return f"{'░' * width} 0/0"
    filled = round(done / total * width)
    bar = "▓" * filled + "░" * (width - filled)
    suffix = " ✓" if done == total else ""
    return f"{bar} {done}/{total}{suffix}"


# ── 辅助函数 ──────────────────────────────────────────────────────────────────

def today_str() -> str:
    return datetime.now().strftime("%Y-%m-%d")

def today_prefix() -> str:
    return datetime.now().strftime("%Y%m%d")

def month_dir() -> Path:
    return WORKSPACE / datetime.now().strftime("%Y-%m")

def sanitize_name(name: str) -> str:
    """将名称转换为安全的文件名（保留中文、字母、数字、下划线、连字符）"""
    name = name.strip().replace(" ", "_")
    name = re.sub(r'[^\w\u4e00-\u9fff\-]', '', name)
    return name

def find_idea_file(name: str) -> Optional[Path]:
    """在 workspace/ideas 下递归查找匹配名称的文件（兼容旧接口）"""
    results = find_idea_files_all(name)
    return results[0] if results else None

def find_idea_files_all(name: str) -> list:
    """返回所有名称匹配的 idea 文件（排除 contracts/ 目录）"""
    if not WORKSPACE.exists():
        return []
    return [
        f for f in sorted(WORKSPACE.rglob("*.md"), reverse=True)
        if name.lower() in f.stem.lower()
        and "contracts" not in f.parts
    ]

def _resolve_one_file(name: str) -> Optional[Path]:
    """找到唯一匹配的 idea 文件；0 个或多个时打印错误并返回 None"""
    matches = find_idea_files_all(name)
    if not matches:
        print(f"[错误] 未找到匹配「{name}」的 idea")
        return None
    if len(matches) > 1:
        print(f"[错误] 「{name}」匹配到多个 idea，请用更精确的名称：")
        for m in matches:
            print(f"  {m.stem}")
        return None
    return matches[0]

def _update_status_in_file(file_path: Path, new_status: str) -> bool:
    """将文件中的状态字段更新为 new_status，返回是否成功替换"""
    content = file_path.read_text(encoding="utf-8")
    pattern = r'(\*\*状态\*\*[：:]\s*)`[^`]+`'
    new_content = re.sub(pattern, rf'\1`{new_status}`', content)
    if new_content == content:
        return False
    file_path.write_text(new_content, encoding="utf-8")
    return True

def parse_status(file_path: Path) -> str:
    """从文件内容中提取状态标签"""
    try:
        content = file_path.read_text(encoding="utf-8")
        match = re.search(r'\*\*状态\*\*[：:]\s*`([^`]+)`', content)
        if match:
            return match.group(1)
    except Exception:
        pass
    return "未知"

def parse_title(file_path: Path) -> str:
    """从文件第一行提取标题"""
    try:
        content = file_path.read_text(encoding="utf-8")
        first_line = content.strip().splitlines()[0]
        return first_line.lstrip("# ").strip()
    except Exception:
        return file_path.stem

def parse_contract_progress(file_path: Path) -> tuple:
    """解析契约文件状态检查表，返回 (已完成数, 总数)"""
    completed, total = 0, 0
    try:
        content = file_path.read_text(encoding="utf-8")
        for line in content.splitlines():
            if re.match(r'\s*-\s*\[x\]', line, re.IGNORECASE):
                completed += 1
                total += 1
            elif re.match(r'\s*-\s*\[ \]', line):
                total += 1
    except Exception:
        pass
    return completed, total

def parse_core_intuition(file_path: Path) -> str:
    """提取核心直觉章节的第一行有效内容，用于 list 预览（最多 60 字符）"""
    try:
        content = file_path.read_text(encoding="utf-8")
        in_section = False
        for line in content.splitlines():
            if re.match(r'^##\s+核心直觉', line):
                in_section = True
                continue
            if in_section:
                if line.startswith('##') or line.startswith('---'):
                    break
                stripped = line.strip()
                if stripped and not stripped.startswith('<!--'):
                    return stripped[:60]
    except Exception:
        pass
    return ""


# ── 子命令：new ───────────────────────────────────────────────────────────────

def cmd_new(args):
    safe_name = sanitize_name(args.name)
    if not safe_name:
        print("[错误] idea 名称无效，请重新输入")
        sys.exit(1)

    # 目标路径
    dir_path = month_dir()
    dir_path.mkdir(parents=True, exist_ok=True)
    file_name = f"{today_prefix()}_{safe_name}.md"
    file_path = dir_path / file_name

    if file_path.exists() and not args.force:
        print(f"[警告] 同名 idea 已存在：{file_path}")
        print("  使用 --force 覆盖，或换一个名称")
        sys.exit(1)

    # 读取模板
    if TEMPLATE.exists():
        content = TEMPLATE.read_text(encoding="utf-8")
        # 替换占位符
        title = args.name.strip()
        content = content.replace("{一句话标题}", title)
        content = content.replace("YYYY-MM-DD", today_str())
        content = content.replace("`孵化中` / `已立项` / `已放弃`",
                                  f"`{args.status}`")
    else:
        # 内嵌最简模板（防止模板文件丢失时仍可运行）
        content = f"""# {args.name}

> **创建时间**：{today_str()}
> **状态**：`{args.status}`

---

## 核心直觉

<!-- 用 1~3 句话说清楚这个想法的本质 -->


---

## 问题与动机


---

## 初步方案


---

## 下一步

- [ ]
"""

    file_path.write_text(content, encoding="utf-8")
    print(f"[完成] Idea 已创建")
    print(f"  文件：{file_path}")
    print(f"  状态：{args.status}")
    print(f"\n  现在打开文件，填写核心直觉和初步方案。")


# ── 子命令：list ──────────────────────────────────────────────────────────────

def cmd_list(args):
    if not WORKSPACE.exists() or not any(
        f for f in WORKSPACE.rglob("*.md") if "contracts" not in f.parts
    ):
        print("[信息] 暂无 idea 记录")
        print(f"  使用 `idea.py new --name {{名称}}` 创建第一个 idea")
        return

    # 收集所有 idea 文件（排除 contracts/），按时间倒序
    all_files = sorted(
        [f for f in WORKSPACE.rglob("*.md") if "contracts" not in f.parts],
        reverse=True
    )

    if args.status:
        all_files = [f for f in all_files if parse_status(f) == args.status]

    if not all_files:
        print(f"[信息] 没有状态为「{args.status}」的 idea")
        return

    # 按月分组输出
    current_month = None
    status_counter = {}
    for f in all_files:
        month = f.parent.name  # YYYY-MM
        if month != current_month:
            print(f"\n  {month}")
            print(f"  {'─' * 40}")
            current_month = month

        status = parse_status(f)
        status_counter[status] = status_counter.get(status, 0) + 1

        # 从文件名提取日期部分（格式化为 YYYY-MM-DD）
        raw = f.stem[:8]
        date_part = f"{raw[:4]}-{raw[4:6]}-{raw[6:8]}" if len(f.stem) >= 8 and raw.isdigit() else "          "
        name_part = f.stem[9:] if len(f.stem) > 9 else f.stem
        emoji = STATUS_EMOJI.get(status, "❓")
        print(f"  {date_part}  {emoji} {status:<4}  {name_part}")

        # 核心直觉预览
        intuition = parse_core_intuition(f)
        if intuition:
            print(f"             {'':>10}↳ {intuition}")

    # 统计摘要
    total = len(all_files)
    status_summary = "  ".join(
        f"{s}: {status_counter[s]}"
        for s in STATUS_OPTIONS
        if status_counter.get(s, 0) > 0
    )
    print(f"\n  共 {total} 条 idea  （{status_summary}）")


# ── 子命令：today ─────────────────────────────────────────────────────────────

def cmd_today(_):
    prefix = today_prefix()
    dir_path = month_dir()

    if not dir_path.exists():
        print(f"[信息] 今天（{today_str()}）暂无 idea 记录")
        return

    today_files = sorted(dir_path.glob(f"{prefix}_*.md"))
    if not today_files:
        print(f"[信息] 今天（{today_str()}）暂无 idea 记录")
        return

    print(f"今天的 idea（{today_str()}）：\n")
    for f in today_files:
        status = parse_status(f)
        emoji = STATUS_EMOJI.get(status, "❓")
        name = f.stem[9:]  # 去掉日期前缀
        print(f"  {emoji} {status}  {name}")
        print(f"  → {f}")
        print()


# ── 子命令：search ────────────────────────────────────────────────────────────

def cmd_search(args):
    keyword = args.keyword.lower()
    if not WORKSPACE.exists():
        print("[信息] 暂无 idea 记录")
        return

    matched = []
    for f in sorted(WORKSPACE.rglob("*.md"), reverse=True):
        if "contracts" in f.parts:
            continue
        try:
            content = f.read_text(encoding="utf-8").lower()
            if keyword in content:
                # 找到关键词的上下文
                lines = f.read_text(encoding="utf-8").splitlines()
                context_lines = [
                    (i + 1, line.strip())
                    for i, line in enumerate(lines)
                    if keyword in line.lower() and line.strip()
                ]
                matched.append((f, context_lines[:2]))  # 最多显示 2 行上下文
        except Exception:
            continue

    if not matched:
        print(f"[信息] 未找到包含「{args.keyword}」的 idea")
        return

    print(f"搜索「{args.keyword}」— 共 {len(matched)} 条结果：\n")
    for f, contexts in matched:
        name = f.stem[9:] if len(f.stem) > 9 else f.stem
        print(f"  {name}")
        print(f"  {f}")
        for lineno, line in contexts:
            print(f"    L{lineno}: {line[:80]}")
        print()


# ── 子命令：show ──────────────────────────────────────────────────────────────

def cmd_show(args):
    file_path = _resolve_one_file(args.name)
    if file_path is None:
        sys.exit(1)

    print(file_path.read_text(encoding="utf-8"))
    print(f"{'─' * 50}")
    print(f"文件路径：{file_path}")


# ── 子命令：status ────────────────────────────────────────────────────────────

def cmd_status(args):
    file_path = _resolve_one_file(args.name)
    if file_path is None:
        sys.exit(1)

    success = _update_status_in_file(file_path, args.new_status)
    name_part = file_path.stem[9:] if len(file_path.stem) > 9 else file_path.stem

    if not success:
        print(f"[警告] 未能在文件中找到状态字段，请检查文件格式：{file_path}")
        sys.exit(1)

    print(f"[完成] {name_part} 状态已更新为「{args.new_status}」")


# ── 子命令：approve ───────────────────────────────────────────────────────────

def cmd_approve(args):
    # A. 找到 idea 文件
    file_path = _resolve_one_file(args.name)
    if file_path is None:
        sys.exit(1)

    name_part = file_path.stem[9:] if len(file_path.stem) > 9 else file_path.stem
    contract_name = sanitize_name(args.contract_name) if args.contract_name else name_part

    # B. 更新状态为已立项
    _update_status_in_file(file_path, "已立项")

    # C. 创建研究契约
    CONTRACTS_DIR.mkdir(parents=True, exist_ok=True)
    contract_path = CONTRACTS_DIR / f"{contract_name}_contract.md"

    if contract_path.exists():
        print(f"[警告] 研究契约已存在，跳过创建（不覆盖）：{contract_path}")
    else:
        if CONTRACT_TEMPLATE.exists():
            ct_content = CONTRACT_TEMPLATE.read_text(encoding="utf-8")
            # 替换占位符
            ct_content = ct_content.replace("{课题名}", contract_name)
            # 立项时间行（只替换 metadata 区的第一处 YYYY-MM-DD）
            ct_content = ct_content.replace(
                "> **立项时间**：YYYY-MM-DD",
                f"> **立项时间**：{today_str()}"
            )
            # 来源 idea 路径
            try:
                rel_path = file_path.relative_to(ROOT).as_posix()
            except ValueError:
                rel_path = str(file_path)
            ct_content = ct_content.replace(
                "workspace/ideas/YYYY-MM/{idea文件名}.md",
                rel_path
            )
            # 状态行：去掉多选项，只保留"进行中"
            ct_content = ct_content.replace(
                "`进行中` / `已投稿` / `已结束`",
                "`进行中`"
            )
            # 关键决策日志初始日期
            ct_content = ct_content.replace(
                "| YYYY-MM-DD | | |",
                f"| {today_str()} | 立项 | 从 idea_canvas 立项 |"
            )
            contract_path.write_text(ct_content, encoding="utf-8")
        else:
            # 内嵌最简契约（防止模板丢失）
            try:
                rel_path = file_path.relative_to(ROOT).as_posix()
            except ValueError:
                rel_path = str(file_path)
            contract_path.write_text(
                f"# 研究契约：{contract_name}\n\n"
                f"> **立项时间**：{today_str()}\n"
                f"> **来源 Idea**：`{rel_path}`\n"
                f"> **状态**：`进行中`\n\n---\n\n"
                f"## 核心主张（Claims）\n\n"
                f"| # | 主张 | 验证实验 | 当前状态 |\n"
                f"|---|------|---------|----------|\n"
                f"| C1 | | | 待验证 |\n\n---\n\n"
                f"## 状态检查表\n\n"
                f"- [ ] idea_canvas 填写完整\n"
                f"- [ ] baseline 已复现\n"
                f"- [ ] 主实验完成\n"
                f"- [ ] 论文初稿完成\n"
                f"- [ ] 已投稿\n",
                encoding="utf-8"
            )

    # D. 打印摘要
    print(f"[完成] Idea 已立项")
    print(f"  状态：已立项")
    print(f"  Idea 文件：{file_path.relative_to(ROOT).as_posix() if file_path.is_relative_to(ROOT) else file_path}")
    print(f"  研究契约：{contract_path.relative_to(ROOT).as_posix() if contract_path.is_relative_to(ROOT) else contract_path}")
    print(f"\n  下一步：打开契约文件，填写核心主张（C1/C2/C3）和目标投稿。")


# ── 子命令：abandon ───────────────────────────────────────────────────────────

def cmd_abandon(args):
    file_path = _resolve_one_file(args.name)
    if file_path is None:
        sys.exit(1)

    _update_status_in_file(file_path, "已放弃")
    name_part = file_path.stem[9:] if len(file_path.stem) > 9 else file_path.stem

    if args.reason:
        content = file_path.read_text(encoding="utf-8")
        record = (
            f"\n\n## 放弃记录\n\n"
            f"**放弃日期**：{today_str()}\n"
            f"**原因**：{args.reason}\n"
        )
        file_path.write_text(content.rstrip() + record, encoding="utf-8")
        print(f"[完成] {name_part} 已放弃，原因已记录")
    else:
        print(f"[完成] {name_part} 状态已更新为「已放弃」")


# ── 子命令：stats ─────────────────────────────────────────────────────────────

def cmd_stats(_):
    if not WORKSPACE.exists():
        print("[信息] 暂无 idea 记录")
        return

    # 收集所有 idea 文件（排除 contracts/）
    all_files = [f for f in WORKSPACE.rglob("*.md") if "contracts" not in f.parts]

    if not all_files:
        print("[信息] 暂无 idea 记录")
        return

    # 按状态统计
    status_counter = {}
    for f in all_files:
        s = parse_status(f)
        status_counter[s] = status_counter.get(s, 0) + 1

    total = len(all_files)

    # 最近记录（按文件名日期排序取最新）
    dated_files = [f for f in all_files if len(f.stem) >= 8 and f.stem[:8].isdigit()]
    latest = max(dated_files, key=lambda f: f.stem[:8]) if dated_files else None

    # 契约列表
    contracts = []
    if CONTRACTS_DIR.exists():
        contracts = list(CONTRACTS_DIR.glob("*.md"))

    # 输出
    print("Idea 统计总览\n")
    print(f"  总计：{total} 条\n")
    print("  按状态：")
    for s in STATUS_OPTIONS:
        count = status_counter.get(s, 0)
        if count > 0:
            emoji = STATUS_EMOJI.get(s, "")
            print(f"    {emoji} {s:<4}  {count}")

    print(f"\n  研究契约：{len(contracts)} 个")
    for c in sorted(contracts):
        done, total = parse_contract_progress(c)
        bar = render_progress_bar(done, total)
        print(f"    → {c.name}  {bar}")

    if latest:
        date_display = f"{latest.stem[:4]}-{latest.stem[4:6]}-{latest.stem[6:8]}"
        print(f"\n  最近记录：{latest.name}（{date_display}）")

    # 搁置超过 14 天的孵化中 idea
    now = datetime.now().timestamp()
    stale = []
    for f in all_files:
        if parse_status(f) == "孵化中":
            try:
                idle_days = int((now - f.stat().st_mtime) / 86400)
                if idle_days >= 14:
                    name = f.stem[9:] if len(f.stem) > 9 else f.stem
                    stale.append((name, idle_days))
            except Exception:
                pass
    if stale:
        print(f"\n  ⚠️  待决策（搁置超过 14 天）：")
        for name, days in sorted(stale, key=lambda x: -x[1]):
            print(f"    {name}（搁置 {days} 天）")
        print(f"  提示：运行 /idea-review 进行定期回顾")


# ── 主入口 ────────────────────────────────────────────────────────────────────

def main():
    parser = argparse.ArgumentParser(
        description="Idea 记录与管理工具",
        formatter_class=argparse.RawDescriptionHelpFormatter,
        epilog="""
示例：
  python idea.py new --name attention_bias_correction
  python idea.py new --name "多模态融合改进" --status 已立项
  python idea.py list
  python idea.py list --status 孵化中
  python idea.py today
  python idea.py search transformer
  python idea.py show attention_bias
  python idea.py status attention_bias 已立项
  python idea.py approve attention_bias
  python idea.py approve attention_bias --contract-name 注意力偏差修正
  python idea.py stats
        """
    )
    sub = parser.add_subparsers(dest="command", required=True)

    # new
    p_new = sub.add_parser("new", help="创建新 idea")
    p_new.add_argument("--name", "-n", required=True,
                       help="idea 名称（支持中文，空格自动转下划线）")
    p_new.add_argument("--status", "-s", default="孵化中",
                       choices=STATUS_OPTIONS, help="初始状态，默认「孵化中」")
    p_new.add_argument("--force", "-f", action="store_true",
                       help="同名文件已存在时强制覆盖")

    # list
    p_list = sub.add_parser("list", help="列出所有 idea（含预览和统计）")
    p_list.add_argument("--status", "-s", default=None,
                        choices=STATUS_OPTIONS, help="按状态筛选")

    # today
    sub.add_parser("today", help="显示今天的 idea")

    # search
    p_search = sub.add_parser("search", help="按关键词搜索")
    p_search.add_argument("keyword", help="搜索关键词")

    # show
    p_show = sub.add_parser("show", help="显示指定 idea 的完整内容")
    p_show.add_argument("name", help="idea 名称（支持模糊匹配）")

    # status
    p_status = sub.add_parser("status", help="更新 idea 状态")
    p_status.add_argument("name", help="idea 名称（支持模糊匹配）")
    p_status.add_argument("new_status", choices=STATUS_OPTIONS, help="新状态")

    # abandon
    p_abandon = sub.add_parser("abandon", help="放弃 idea，可附带原因记录")
    p_abandon.add_argument("name", help="idea 名称（支持模糊匹配）")
    p_abandon.add_argument("--reason", "-r", default=None,
                           help="放弃原因（记录到文件末尾，便于日后回顾）")

    # approve
    p_approve = sub.add_parser("approve", help="立项：更新状态并创建研究契约")
    p_approve.add_argument("name", help="idea 名称（支持模糊匹配）")
    p_approve.add_argument("--contract-name", default=None,
                           help="契约文件名称，默认与 idea 同名")

    # stats
    sub.add_parser("stats", help="统计总览")

    args = parser.parse_args()
    WORKSPACE.mkdir(parents=True, exist_ok=True)

    dispatch = {
        "new":     cmd_new,
        "list":    cmd_list,
        "today":   cmd_today,
        "search":  cmd_search,
        "show":    cmd_show,
        "status":  cmd_status,
        "abandon": cmd_abandon,
        "approve": cmd_approve,
        "stats":   cmd_stats,
    }
    dispatch[args.command](args)


if __name__ == "__main__":
    main()
