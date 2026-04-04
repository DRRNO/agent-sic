# Module: visualization — 图表生成

## 模块职责

生成论文级别的高质量图表，包括：
- 训练/验证曲线（Loss、Accuracy、自定义指标）
- 多实验对比曲线
- 学术三线表（LaTeX booktabs + Markdown）
- 专项图表（混淆矩阵、ROC、t-SNE 等，待扩展）

## 图表质量标准

所有输出图表必须满足：
- **格式**：同时导出 `.pdf`（矢量，投稿用）和 `.png`（预览，300 DPI）
- **风格**：学术简洁风，无多余装饰，关闭右/上边框
- **字体**：中文用 `Microsoft YaHei`（Windows）/ `SimHei`，英文用默认无衬线
- **标注**：自动标注最优点（最低 loss / 最高 acc）
- **分辨率**：PNG 300 DPI，PDF 矢量

## 三线表标准

- LaTeX 使用 `booktabs` 包（`\toprule \midrule \bottomrule`）
- 最优值自动加粗（用户可指定哪些列取最大/最小）
- 数值默认保留 2 位小数

## 脚本列表

| 脚本 | 功能 |
|------|------|
| `plot_training.py` | 单实验训练曲线，支持平滑（EMA） |
| `make_table.py` | 三线表生成，输出 LaTeX + Markdown |
| `plot_research_timeline.py` | 研究脉络图（时间轴 + 论文节点 + 影响关系箭头）|
| `render_mermaid.py` | 思维导图渲染（Mermaid 语法 → PNG + .mmd 源文件）|

## 输出路径约定

- 单实验图表 → `workspace/experiments/{exp_name}/figures/`
- 全局对比图表 → `workspace/outputs/figures/`

## 用户指令映射

| 用户说 | Claude 行为 |
|--------|------------|
| "画训练曲线" | 询问数据路径，调用 plot_training.py |
| "生成三线表" | 询问数据来源，调用 make_table.py |
| "画 {方向} 的研究脉络图" | 读 index.yaml 过滤相关论文，生成 JSON spec，调用 plot_research_timeline.py |
| "画 {方向} 的主题树 / 思维导图" | 读 topic_{方向}.md 或询问用户提供分类体系，生成 Mermaid 代码，调用 render_mermaid.py |
| "对比几个实验的曲线" | 读 templates/proplot_comparison.py，填充实验路径，写入 workspace/ 并运行 |
| "画混淆矩阵" | 读 templates/confusion_matrix.py，填充标签和类别，写入 workspace/ 并运行 |
| "画 ROC 曲线" | 读 templates/roc_curve.py，填充预测概率，写入 workspace/ 并运行 |

### 研究脉络图 JSON spec 格式

Claude 在调用 plot_research_timeline.py 前需生成如下 JSON（写入临时文件）：

```json
{
  "title": "图表标题",
  "papers": [
    {
      "id": "lewis2020_rag",
      "title": "论文标题",
      "year": 2020,
      "category": "foundational",
      "contribution": "核心贡献（一句话）"
    }
  ],
  "relationships": [
    {"from": "vaswani2017", "to": "lewis2020_rag", "label": "启发"}
  ]
}
```

`category` 合法值：`foundational`（奠基）/ `method`（方法）/ `survey`（综述）/ `application`（应用）/ `mine`（自己的工作）

### 思维导图 Mermaid 语法示例

```
mindmap
  root((RAG 研究))
    检索器设计
      Dense Retrieval
      BM25
    生成器
      GPT-3
      T5
    应用场景
      知识问答
```

调用：`python render_mermaid.py --code "..." --output workspace/outputs/figures/{名称}`

输出：PNG（300 DPI）+ .mmd 源文件（可在 VS Code/Obsidian 中编辑）

---

## 进阶可视化工具（模板驱动）

以下工具通过 `templates/` 中的模板文件调用。
Claude 读取对应模板，根据用户场景填充参数后写入 `workspace/` 并运行。

### 1. SciencePlots — 顶会排版训练曲线

**触发词**："投稿用图" / "论文用图" / "IEEE 风格" / "Nature 风格"

**Claude 行为**：
1. 读 `templates/scienceplots_curve.py`
2. 将 `{EXP_NAME}` 替换为用户实验目录，`{OUTPUT_NAME}` 替换为输出文件名
3. 在 `METRICS` 中填入用户数据对应的列名
4. 写入 `workspace/outputs/figures/xxx_curve.py` 并运行

**注意**：SciencePlots 覆盖字体，坐标轴标签使用英文；若无本地 LaTeX，在样式中加 `"no-latex"`

**依赖**：`pip install SciencePlots`

---

### 2. TikZ — 论文级矢量流程图 / 示意图

**触发词**："TikZ 图" / "画流程图" / "画示意图" / "马尔可夫链" / "注意力示意图"

**Claude 行为**：
1. 读 `templates/tikz_document.tex`（了解预加载包和节点样式）
2. 生成 `\begin{tikzpicture}` 内部代码，替换模板中的示例部分
3. 写入 `workspace/outputs/figures/xxx.tex`
4. 运行 `pdflatex workspace/outputs/figures/xxx.tex`（需本地 LaTeX）
5. 若无 LaTeX：仅保存 .tex，提示用户在 Overleaf 编译

**依赖**：MiKTeX / TeX Live（用户自行安装）；无 LaTeX 可用 Overleaf 在线编译

---

### 3. PlotNeuralNet — 3D 风格网络架构图

**触发词**："画模型架构图" / "画网络结构图" / "3D 网络图" / "画 {模型名} 的结构"

**Claude 行为**：
1. 读 `templates/plotneuralnet_arch.py`（了解层 API 和参数格式）
2. 询问用户网络层描述（或读取用户提供的 PyTorch 模型代码）
3. 填充 `arch` 列表中的层定义，将 `{MODEL_NAME}` 替换为实际名称
4. 写入 `workspace/outputs/figures/{model}_arch.py`
5. 提示用户在 PlotNeuralNet 仓库目录下运行该脚本

**依赖**：
- 克隆仓库：`git clone https://github.com/HarisIqbal88/PlotNeuralNet`
- 设置环境变量：`PLOTNEURALNET_PATH=/path/to/PlotNeuralNet`
- 本地 LaTeX（pdflatex）

---

### 4. ProPlot — 多实验曲线对比

**触发词**："对比几个实验" / "多实验曲线对比" / "实验对比图"

**Claude 行为**：
1. 读 `templates/proplot_comparison.py`
2. 将 `EXPERIMENTS` 列表替换为用户提供的实验路径和标签
3. 在 `METRICS` 中填入要对比的指标列名
4. 写入 `workspace/outputs/figures/comparison_xxx.py` 并运行

**依赖**：`pip install proplot SciencePlots`

---

### 5. 混淆矩阵

**触发词**："画混淆矩阵" / "confusion matrix" / "分类结果可视化"

**Claude 行为**：
1. 读 `templates/confusion_matrix.py`
2. 询问用户：真实标签、预测标签、类别名称、归一化方式（true/pred/none）
3. 填充 `Y_TRUE`、`Y_PRED`、`CLASS_NAMES`，设置 `NORMALIZE` 和标题
4. 写入 `workspace/outputs/figures/confusion_{name}.py` 并运行

**依赖**：`pip install seaborn scikit-learn`

---

### 6. ROC / AUC 曲线

**触发词**："画 ROC 曲线" / "ROC AUC" / "分类器性能曲线"

**Claude 行为**：
1. 读 `templates/roc_curve.py`
2. 询问用户：任务类型（binary/multiclass）、真实标签、预测概率、类别名称
3. 设置 `TASK`、`Y_TRUE`/`Y_SCORE`（二分类）或 `Y_TRUE_RAW`/`Y_SCORE_ALL`（多分类）
4. 写入 `workspace/outputs/figures/roc_{name}.py` 并运行

**依赖**：`pip install scikit-learn`

---

### 7. Netron — 模型结构查看器（仅说明）

**触发词**："查看模型结构" / "可视化 .pt 文件" / "可视化 ONNX"

**Claude 行为**：提示用户安装并使用 Netron（不生成代码文件）

```bash
pip install netron
python -c "import netron; netron.start('model.pt')"
# 或直接：netron model.pt
```

Netron 会在浏览器中打开交互式模型结构图，支持 .pt / .onnx / .pb 等格式。
