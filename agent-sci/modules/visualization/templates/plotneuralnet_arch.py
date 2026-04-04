"""
plotneuralnet_arch.py — PlotNeuralNet 网络架构图模板

适用场景：论文中展示 CNN / Transformer / 自定义模型结构的 3D 风格架构图。
使用方式：Claude 读取本模板，按实际网络层填充后写入 workspace/，再在
          PlotNeuralNet 仓库目录下运行（需 LaTeX 环境）。

环境准备：
    1. 克隆仓库：git clone https://github.com/HarisIqbal88/PlotNeuralNet
    2. 安装依赖：pip install numpy  （仓库本身无额外 pip 依赖）
    3. 确保 pdflatex 可用（MiKTeX / TeX Live）

运行方式（在 PlotNeuralNet 仓库根目录下执行）：
    python /path/to/this_script.py
    # 会在当前目录生成 {NAME}.tex，然后自动调用 pdflatex 编译为 PDF

PlotNeuralNet API 参考：
    - Conv2d(name, s_filer, n_filer, offset, to, width, height, depth, caption)
    - Pool2d(name, offset, to, width, height, depth, opacity, caption)
    - Fc(name, s_filer, offset, to, width, height, depth, caption)
    - SoftMax(name, s_filer, offset, to, caption)
    - to_connection(src, dst)          — 层间连接线
    - to_skip(src, dst, pos)           — 跳跃连接（残差）

颜色宏（在 PlotNeuralNet 中）：
    RoyalBlue, Salmon, LightGreen, yellow, Orange, Purple ...
"""

import sys
# 将 PlotNeuralNet 仓库路径添加到 sys.path
# 运行前修改此路径，或设置环境变量 PLOTNEURALNET_PATH
import os
pnn_path = os.environ.get("PLOTNEURALNET_PATH", "../PlotNeuralNet")
sys.path.append(pnn_path)

from pycore.tikzeng import (   # noqa: E402
    to_head, to_cor, to_col,
    to_Conv, to_Pool, to_Fc, to_SoftMax,
    to_connection, to_skip, to_end,
)
from pycore.blocks import (    # noqa: E402
    block_2ConvPool, block_Unconv,
)

# ── 网络名称（输出文件名）────────────────────────────────────────────
NAME = "{MODEL_NAME}"   # Claude 替换为实际模型名，如 "my_cnn"

# ═══════════════════════════════════════════════════════════════════
# 在此处填入 Claude 根据网络结构生成的层定义
# 每个元素对应一条 TikZ 层描述
# ═══════════════════════════════════════════════════════════════════
arch = [
    to_head("../"),                    # 固定开头
    to_cor(),                          # 固定坐标系
    to_col(),                          # 固定颜色

    # ── 示例：简单 CNN（Claude 替换此部分）──────────────────────────
    to_Conv("conv1", 32, 32, offset="(0,0,0)",  to="(0,0,0)",
            width=2, height=40, depth=40, caption="Conv1"),
    to_Pool("pool1",                  offset="(0,0,0)",  to="(conv1-east)",
            width=1, height=32, depth=32, caption="Pool1"),
    to_Conv("conv2", 16, 64, offset="(1,0,0)",  to="(pool1-east)",
            width=3, height=32, depth=32, caption="Conv2"),
    to_Pool("pool2",                  offset="(0,0,0)",  to="(conv2-east)",
            width=1, height=16, depth=16, caption="Pool2"),
    to_Fc("fc1",    512,              offset="(2,0,0)",  to="(pool2-east)",
            width=2, height=3,  depth=3,  caption="FC"),
    to_SoftMax("out", 10,             offset="(1.5,0,0)", to="(fc1-east)",
            caption="Output"),

    to_connection("conv1", "pool1"),
    to_connection("pool1", "conv2"),
    to_connection("conv2", "pool2"),
    to_connection("pool2", "fc1"),
    to_connection("fc1",   "out"),
    # ──────────────────────────────────────────────────────────────

    to_end(),                          # 固定结尾
]

# ── 生成并编译（在 PlotNeuralNet 仓库目录下运行）────────────────────
def main():
    namefile = NAME
    to_generate(arch, namefile + ".tex")
    os.system(f"pdflatex {namefile}.tex")
    print(f"[plotneuralnet] PDF → {namefile}.pdf")

if __name__ == "__main__":
    try:
        from pycore.tikzeng import to_generate
        main()
    except ImportError:
        print("[plotneuralnet] 错误：找不到 pycore 模块。")
        print(f"  请确认 PLOTNEURALNET_PATH={pnn_path} 指向正确的仓库目录。")
        print("  克隆命令：git clone https://github.com/HarisIqbal88/PlotNeuralNet")
