# 环境配置

> **单一权威来源**：所有依赖安装和 MCP 配置只在此文件维护。
> 新增依赖或 MCP 时，只需修改本文件。

---

## 开发环境（Conda）

本项目使用 **Conda** 管理 Python 环境，开发和测试统一在 `agent-sci` 环境中进行。

### 环境信息

| 项目 | 值 |
|------|----|
| 环境名 | `agent-sci` |
| Python 版本 | 3.10 |
| 管理工具 | Anaconda |

### 激活环境

```bash
conda activate agent-sci
```

> 所有开发、测试、脚本运行均在此环境中执行。

### 首次创建环境（已创建则跳过）

```bash
conda create -n agent-sci python=3.10 -y
conda activate agent-sci
pip install matplotlib seaborn pandas numpy tabulate pyyaml networkx requests mcp arxiv
```

---

## Python 依赖

### 必需包

```bash
# 在 agent-sci 环境中执行
pip install matplotlib seaborn pandas numpy tabulate pyyaml networkx requests
```

| 包 | 用途 |
|----|------|
| matplotlib | 训练曲线、图表绘制 |
| seaborn | 统计图表样式 |
| pandas | 数据读取与处理 |
| numpy | 数值计算 |
| tabulate | 三线表文本渲染 |
| pyyaml | 文献索引 YAML 读写 |
| networkx | 研究脉络图节点布局计算 |
| requests | Mermaid 在线渲染 API 调用 |

### 可选包

```bash
# 在 agent-sci 环境中执行
pip install mcp arxiv         # arXiv MCP 支持
pip install scienceplots      # 学术图表顶会排版（IEEE / Nature / Science 风格）
pip install proplot           # 多实验对比图（ProPlot 封装）
pip install pdf2image         # TikZ PDF → PNG 转换（需 poppler）

# networkx 和 requests 已在必需包中，无需单独安装
```

| 包 | 用途 |
|----|------|
| scienceplots | 顶会排版风格（visualization 模块 → templates/scienceplots_curve.py）|
| proplot | 多实验对比子图（visualization 模块 → templates/proplot_comparison.py）|
| pdf2image | TikZ 编译后 PDF → PNG 转换（需同时安装 poppler）|
| mcp | MCP 服务器运行时（arXiv MCP 需要）|
| arxiv | arXiv API 客户端（arXiv MCP 需要）|

### 外部工具（非 pip，按需安装）

| 工具 | 用途 | 安装 |
|------|------|------|
| MiKTeX / TeX Live | TikZ 图编译、PlotNeuralNet 架构图 | https://miktex.org / https://tug.org/texlive |
| PlotNeuralNet | 3D 风格网络架构图 | `git clone https://github.com/HarisIqbal88/PlotNeuralNet` |
| Netron | 模型结构可视化查看器（.pt / .onnx） | `pip install netron` |
| poppler | pdf2image 的底层依赖（PDF 解析） | Windows: https://github.com/oschwartz10612/poppler-windows |

---

## MCP 服务器配置

MCP 服务器在 Claude Code **用户级别**设置文件中配置：

- **路径**：`~/.claude/settings.json`（全局，推荐）
- 或项目级：`{项目根目录}/.claude/settings.json`

修改后重启 Claude Code 生效。

---

### arXiv MCP（文献搜索）

**功能**：在 Claude Code 对话中直接搜索 arXiv 论文，自动填充 index.yaml 元数据。

**安装依赖**：

```bash
pip install mcp arxiv
```

**settings.json 配置**：

```json
{
  "mcpServers": {
    "arxiv": {
      "command": "python",
      "args": ["/your/path/to/agent-sci/modules/literature/scripts/arxiv_mcp.py"]
    }
  }
}
```

> 将 `/your/path/to/agent-sci` 替换为实际绝对路径。
> Windows 示例：`"f:/agent-sci/modules/literature/scripts/arxiv_mcp.py"`

**验证**：重启 Claude Code 后说「搜一下 RAG 相关的论文」，若返回论文列表则配置成功。

**可用工具**：

| 工具 | 说明 |
|------|------|
| `arxiv_search(query, max_results=5)` | 按关键词搜索，返回论文列表和建议 index ID |
| `arxiv_get_paper(arxiv_id)` | 按 arXiv ID 获取元数据，生成 YAML 条目 |

---

### 完整 settings.json 示例

以下汇总所有当前 MCP 的配置，可直接复制使用：

```json
{
  "mcpServers": {
    "arxiv": {
      "command": "python",
      "args": ["/your/path/to/agent-sci/modules/literature/scripts/arxiv_mcp.py"]
    }
  }
}
```

---

### 添加新 MCP（面向贡献者）

1. 在对应模块的 `scripts/` 下创建 MCP 服务器脚本（参考 `modules/literature/scripts/arxiv_mcp.py`）
2. 在本文件新增一个配置节（`### {名称} MCP`），包含：功能说明、依赖安装、settings.json 片段、验证方法
3. 在"完整 settings.json 示例"中追加对应条目
4. 更新对应模块的 `CLAUDE.md`，注明可用工具和触发词
