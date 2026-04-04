"""
exp_manager.py — 实验文件管理工具

功能：
    new     : 创建标准实验文件夹结构（支持 --type 指定实验类型）
    list    : 列出所有实验及其状态
    check   : 检查实验完整性，列出缺失文件
    archive : 打包实验为 zip（便于迁移/备份）

支持的实验类型（--type）：
    general     通用实验（默认）
    sft         监督微调（SFT / LoRA / QLoRA）

用法：
    python modules/experiments/scripts/exp_manager.py new --name 20240322_baseline_v1
    python modules/experiments/scripts/exp_manager.py new --name 20240322_llama_sft_v1 --type sft
    python modules/experiments/scripts/exp_manager.py list
    python modules/experiments/scripts/exp_manager.py check --name 20240322_baseline_v1
    python modules/experiments/scripts/exp_manager.py archive --name 20240322_baseline_v1
"""

import argparse
import sys
import zipfile
from datetime import datetime
from pathlib import Path


# ── 路径配置 ─────────────────────────────────────────────────────────────────
# 脚本位于 modules/experiments/scripts/，向上 4 级到达项目根目录
_SCRIPT_DIR = Path(__file__).parent
TEMPLATE_DIR = _SCRIPT_DIR.parent / "templates"
PROJECT_ROOT = _SCRIPT_DIR.parent.parent.parent  # agent-sci/
EXP_DIR = PROJECT_ROOT / "workspace" / "experiments"

# ── 实验类型注册表 ────────────────────────────────────────────────────────────
# 新增类型：在此添加 "type_name": {"log": "log_template.md", "config": "config_template.yaml"}
EXP_TYPES = {
    "general": {
        "log": "experiment_log.md",
        "config": None,             # None = 使用内置通用模板
        "display": "通用实验",
    },
    "sft": {
        "log": "sft_experiment_log.md",
        "config": "sft_config.yaml",
        "display": "SFT 监督微调",
    },
}

REQUIRED_FILES = ["config.yaml", "log.md"]
REQUIRED_DIRS  = ["results", "figures"]

# ── 内置通用 config 模板（仅 general 类型使用，sft 使用专属 yaml）──────────────
_GENERAL_CONFIG = """\
# 实验超参配置 — {name}
# 类型：通用实验
# 创建时间：{date}
# 说明：将此文件中的占位符替换为实际配置

experiment:
  name: {name}
  type: general
  description: ""

model:
  type: ""

data:
  dataset: ""
  train_split: 0.8
  val_split: 0.1
  test_split: 0.1

training:
  batch_size: 32
  learning_rate: 1.0e-3
  epochs: 100
  optimizer: adam
  scheduler: cosine
  weight_decay: 1.0e-4

logging:
  log_interval: 10
  save_best: true
  metric: val_loss
  mode: min
"""


# ── 辅助函数 ──────────────────────────────────────────────────────────────────

def _today() -> str:
    return datetime.now().strftime("%Y-%m-%d")

def _read_template(filename: str) -> str:
    """读取模板文件内容，文件不存在时返回空字符串"""
    p = TEMPLATE_DIR / filename
    if p.exists():
        return p.read_text(encoding="utf-8")
    print(f"[警告] 模板文件不存在：{p}")
    return ""

def _replace_placeholders(content: str, name: str) -> str:
    """替换模板中的通用占位符"""
    return (content
            .replace("{实验名称}", name)
            .replace("YYYYMMDD_{name}_{version}", name)
            .replace("YYYY-MM-DD", _today()))


# ── 子命令：new ───────────────────────────────────────────────────────────────

def cmd_new(args):
    name = args.name or f"{datetime.now().strftime('%Y%m%d')}_exp_v1"
    exp_type = args.type

    if exp_type not in EXP_TYPES:
        print(f"[错误] 不支持的实验类型: {exp_type}")
        print(f"  可用类型: {', '.join(EXP_TYPES.keys())}")
        sys.exit(1)

    type_info = EXP_TYPES[exp_type]
    exp_path = EXP_DIR / name

    if exp_path.exists() and not args.force:
        print(f"[警告] 实验目录已存在：{exp_path}")
        print("  使用 --force 强制覆盖，或换一个名称")
        sys.exit(1)

    # 创建目录结构
    exp_path.mkdir(parents=True, exist_ok=True)
    (exp_path / "results").mkdir(exist_ok=True)
    (exp_path / "figures").mkdir(exist_ok=True)

    # ── 写入 config.yaml ──────────────────────────────────────────────────
    config_path = exp_path / "config.yaml"
    if type_info["config"]:
        config_content = _read_template(type_info["config"])
        if config_content:
            # 替换 output_dir 占位符
            config_content = config_content.replace(
                'output_dir: ""',
                f'output_dir: "workspace/experiments/{name}/results/"'
            ).replace(
                'merged_model_dir: ""',
                f'merged_model_dir: "workspace/experiments/{name}/results/merged/"'
            )
            config_path.write_text(config_content, encoding="utf-8")
        else:
            config_path.write_text(
                _GENERAL_CONFIG.format(name=name, date=_today()),
                encoding="utf-8"
            )
    else:
        config_path.write_text(
            _GENERAL_CONFIG.format(name=name, date=_today()),
            encoding="utf-8"
        )

    # ── 写入 log.md ───────────────────────────────────────────────────────
    log_path = exp_path / "log.md"
    log_content = _read_template(type_info["log"])
    if log_content:
        log_content = _replace_placeholders(log_content, name)
        log_path.write_text(log_content, encoding="utf-8")
    else:
        log_path.write_text(
            f"# 实验记录：{name}\n\n"
            f"> 类型：{type_info['display']}\n"
            f"> 创建时间：{_today()}\n",
            encoding="utf-8"
        )

    print(f"[完成] 实验目录已创建")
    print(f"  类型：{type_info['display']}")
    print(f"  路径：{exp_path}")
    print(f"  ├── config.yaml    <- 填写超参配置")
    print(f"  ├── log.md         <- 填写实验记录")
    print(f"  ├── results/       <- 存放原始结果（csv/json/ckpt 等）")
    print(f"  └── figures/       <- 存放该实验图表")


# ── 子命令：list ──────────────────────────────────────────────────────────────

def cmd_list(args):
    if not EXP_DIR.exists() or not any(EXP_DIR.iterdir()):
        print("[信息] workspace/experiments/ 下暂无实验记录")
        return

    exps = sorted([d for d in EXP_DIR.iterdir() if d.is_dir()], reverse=True)

    # 按类型筛选
    if args.type:
        exps = [e for e in exps if _detect_type(e) == args.type]
        if not exps:
            print(f"[信息] 没有类型为 [{args.type}] 的实验")
            return

    header = f"{'实验名称':<38} {'类型':^8} {'完整性':^8} {'结果数':^6} {'修改日期':^10}"
    print(header)
    print("-" * 75)

    for exp in exps:
        missing = [f for f in REQUIRED_FILES if not (exp / f).exists()]
        integrity = "OK" if not missing else f"MISS{len(missing)}"
        results_dir = exp / "results"
        n_results = len(list(results_dir.glob("*"))) if results_dir.exists() else 0
        mtime = datetime.fromtimestamp(exp.stat().st_mtime).strftime("%Y-%m-%d")
        exp_type = _detect_type(exp)
        print(f"{exp.name:<38} {exp_type:^8} {integrity:^8} {n_results:^6} {mtime:^10}")


def _detect_type(exp_path: Path) -> str:
    """从 config.yaml 中读取实验类型"""
    config = exp_path / "config.yaml"
    if config.exists():
        try:
            content = config.read_text(encoding="utf-8")
            for line in content.splitlines():
                if line.strip().startswith("type:"):
                    val = line.split(":", 1)[1].split("#")[0].strip().strip('"')
                    return val
        except Exception:
            pass
    return "?"


# ── 子命令：check ─────────────────────────────────────────────────────────────

def cmd_check(args):
    exp_path = EXP_DIR / args.name
    if not exp_path.exists():
        print(f"[错误] 找不到实验：{args.name}")
        print(f"  请确认路径：{EXP_DIR / args.name}")
        sys.exit(1)

    print(f"[检查] 实验：{args.name}")
    print(f"  类型：{_detect_type(exp_path)}")
    print()

    all_ok = True
    for f in REQUIRED_FILES:
        p = exp_path / f
        ok = p.exists()
        mark = "OK  " if ok else "MISS"
        if not ok:
            all_ok = False
        print(f"  [{mark}]  {f}")

    for d in REQUIRED_DIRS:
        p = exp_path / d
        if p.exists():
            n = len(list(p.glob("*")))
            print(f"  [OK  ]  {d}/  ({n} 个文件)")
        else:
            print(f"  [MISS]  {d}/")
            all_ok = False

    print()
    if all_ok:
        print("[结果] 实验结构完整")
    else:
        print("[结果] 存在缺失，建议补全后继续实验")


# ── 子命令：archive ────────────────────────────────────────────────────────────

def cmd_archive(args):
    exp_path = EXP_DIR / args.name
    if not exp_path.exists():
        print(f"[错误] 找不到实验：{args.name}")
        sys.exit(1)

    zip_path = EXP_DIR / f"{args.name}.zip"
    with zipfile.ZipFile(zip_path, "w", zipfile.ZIP_DEFLATED) as zf:
        for file in exp_path.rglob("*"):
            if file.is_file():
                zf.write(file, file.relative_to(EXP_DIR))

    size_kb = zip_path.stat().st_size / 1024
    print(f"[完成] 已打包：{zip_path}")
    print(f"  大小：{size_kb:.1f} KB")


# ── 主入口 ────────────────────────────────────────────────────────────────────

def main():
    type_list = "  ".join(f"{k}: {v['display']}" for k, v in EXP_TYPES.items())
    epilog = (
        f"实验类型（--type）：\n  {type_list}\n\n"
        "示例：\n"
        "  exp_manager.py new --name 20240322_baseline_v1\n"
        "  exp_manager.py new --name 20240322_llama3_sft_v1 --type sft\n"
        "  exp_manager.py list\n"
        "  exp_manager.py list --type sft\n"
        "  exp_manager.py check --name 20240322_baseline_v1\n"
        "  exp_manager.py archive --name 20240322_baseline_v1\n"
    )
    parser = argparse.ArgumentParser(
        description="实验文件管理工具",
        formatter_class=argparse.RawDescriptionHelpFormatter,
        epilog=epilog,
    )
    sub = parser.add_subparsers(dest="command", required=True)

    # new
    p_new = sub.add_parser("new", help="创建新实验目录")
    p_new.add_argument("--name", "-n", default=None,
                       help="实验名称，建议格式：YYYYMMDD_{描述}_{版本}")
    p_new.add_argument("--type", "-t", default="general",
                       choices=list(EXP_TYPES.keys()),
                       help="实验类型（默认：general）")
    p_new.add_argument("--force", "-f", action="store_true",
                       help="强制覆盖已有目录")

    # list
    p_list = sub.add_parser("list", help="列出所有实验")
    p_list.add_argument("--type", "-t", default=None,
                        choices=list(EXP_TYPES.keys()),
                        help="按类型筛选")

    # check
    p_check = sub.add_parser("check", help="检查实验完整性")
    p_check.add_argument("--name", "-n", required=True, help="实验名称")

    # archive
    p_archive = sub.add_parser("archive", help="打包实验为 zip")
    p_archive.add_argument("--name", "-n", required=True, help="实验名称")

    args = parser.parse_args()
    EXP_DIR.mkdir(parents=True, exist_ok=True)

    if args.command == "new":
        cmd_new(args)
    elif args.command == "list":
        cmd_list(args)
    elif args.command == "check":
        cmd_check(args)
    elif args.command == "archive":
        cmd_archive(args)


if __name__ == "__main__":
    main()
