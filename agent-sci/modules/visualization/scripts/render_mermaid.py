"""
render_mermaid.py — Mermaid 思维导图渲染工具

功能：
    接收 Mermaid 语法代码，调用 mermaid.ink 在线 API 渲染为 PNG，
    同时保存 .mmd 源文件（可在 VS Code / Obsidian 中编辑）

用法：
    python render_mermaid.py --input diagram.mmd --output mindmap_rag
    python render_mermaid.py --code "mindmap\\n  root((RAG))" --output mindmap_rag
    python render_mermaid.py --demo   # 内置演示

离线降级：
    若无法连接 mermaid.ink，仅保存 .mmd 源文件并提示手动渲染方式。

手动渲染方式（离线时）：
    - VS Code：安装 "Markdown Preview Mermaid Support" 扩展
    - Obsidian：内置支持，直接粘贴 .mmd 内容
    - 在线：访问 https://mermaid.live 粘贴代码
"""

import argparse
import base64
import sys
from pathlib import Path

import requests


MERMAID_INK_URL = "https://mermaid.ink/img/{encoded}?type=png"
TIMEOUT_SECONDS = 15


def demo_code() -> str:
    return """mindmap
  root((RAG 研究))
    检索器设计
      Dense Retrieval
        DPR
        ANCE
      Sparse Retrieval
        BM25
      混合检索
    生成器
      GPT-3
      T5
      LLaMA
    应用场景
      知识问答
      对话系统
      文档摘要
    研究空白
      多跳推理
      跨语言检索"""


def encode_mermaid(code: str) -> str:
    """将 Mermaid 代码 Base64 编码（URL-safe）。"""
    encoded = base64.urlsafe_b64encode(code.encode("utf-8")).decode("ascii")
    return encoded


def render_online(code: str, output_stem: str) -> bool:
    """调用 mermaid.ink API 渲染为 PNG，返回是否成功。"""
    encoded = encode_mermaid(code)
    url = MERMAID_INK_URL.format(encoded=encoded)
    try:
        resp = requests.get(url, timeout=TIMEOUT_SECONDS)
        if resp.status_code == 200 and resp.content:
            png_path = Path(output_stem).with_suffix(".png")
            png_path.parent.mkdir(parents=True, exist_ok=True)
            png_path.write_bytes(resp.content)
            print(f"[mermaid] PNG → {png_path}")
            return True
        else:
            print(f"[mermaid] API 返回 {resp.status_code}，跳过 PNG 渲染。")
            return False
    except requests.exceptions.ConnectionError:
        print("[mermaid] 无法连接 mermaid.ink，跳过在线渲染。")
        return False
    except requests.exceptions.Timeout:
        print("[mermaid] 请求超时，跳过在线渲染。")
        return False


def save_mmd(code: str, output_stem: str) -> Path:
    """保存 .mmd 源文件。"""
    mmd_path = Path(output_stem).with_suffix(".mmd")
    mmd_path.parent.mkdir(parents=True, exist_ok=True)
    mmd_path.write_text(code, encoding="utf-8")
    print(f"[mermaid] .mmd → {mmd_path}")
    return mmd_path


def print_offline_hint(mmd_path: Path) -> None:
    print("\n离线渲染提示：")
    print(f"  1. VS Code：打开 {mmd_path}，安装 'Markdown Preview Mermaid Support' 查看")
    print(f"  2. Obsidian：粘贴 .mmd 内容到笔记的 ```mermaid 代码块")
    print(f"  3. 在线：访问 https://mermaid.live 粘贴内容")


def render(code: str, output_stem: str) -> None:
    """主渲染函数：在线 PNG + .mmd 源文件。"""
    # 始终保存 .mmd 源文件
    mmd_path = save_mmd(code, output_stem)

    # 尝试在线渲染 PNG
    success = render_online(code, output_stem)
    if not success:
        print_offline_hint(mmd_path)


def load_code(args) -> str:
    """从参数、文件或 stdin 获取 Mermaid 代码。"""
    if args.demo:
        return demo_code()
    if args.code:
        return args.code.replace("\\n", "\n")
    if args.input:
        return Path(args.input).read_text(encoding="utf-8")
    # 尝试 stdin
    if not sys.stdin.isatty():
        return sys.stdin.read()
    return None


def main():
    parser = argparse.ArgumentParser(
        description="Mermaid 思维导图渲染工具",
        formatter_class=argparse.RawDescriptionHelpFormatter,
    )
    parser.add_argument("--input", "-i", help=".mmd 源文件路径")
    parser.add_argument("--code", "-c", help="Mermaid 代码字符串（\\n 表示换行）")
    parser.add_argument("--output", "-o", default="workspace/outputs/figures/mindmap",
                        help="输出路径（不含扩展名），默认 workspace/outputs/figures/mindmap")
    parser.add_argument("--demo", action="store_true", help="使用内置演示数据")
    args = parser.parse_args()

    code = load_code(args)
    if not code:
        parser.print_help()
        sys.exit(1)

    output = args.output
    if args.demo and output == "workspace/outputs/figures/mindmap":
        output = "workspace/outputs/figures/mindmap_demo"

    render(code, output)


if __name__ == "__main__":
    main()
