# Module: literature — 文献阅读与管理

> 当前版本：v1.08 | 更新日期：2026-03-23

## 模块职责

系统化管理论文阅读流程：
- 直接读取 PDF 文件，自适应提取关键信息
- 生成结构化论文笔记（基于模板）
- 辅助撰写相关工作（Related Work）

---

## 目录结构

```
workspace/literature/
├── pdfs/                        # PDF 原文存放处
│   └── {作者年份}_{关键词}.pdf
├── {作者年份}_{关键词}.md        # 对应论文笔记
├── topic_{主题}.md              # 主题综合文档（跨论文）
├── index.yaml                   # 文献索引
└── related_work_{主题}.md       # 相关工作草稿
```

---

## PDF 阅读工作流（三层自适应决策）

### 触发条件

用户说以下任意内容时启动：
- "帮我读这篇论文 {文件名或路径}"
- "读一下 {pdf路径}"
- "分析这篇论文"

---

### 层1 — 初探（每次必须执行，固定步骤）

**始终先读 pages 1-2**，目标不是提取内容，而是建立"论文结构地图"：

提取以下信息：
- **标题、作者、发表venue**（期刊/会议名称）
- **总页数**（从页眉/页脚/PDF末页判断）
- **论文类型**（见层2判断标准）
- **Section 结构**（从目录或引言末尾"本文组织如下"获取各节标题及位置）

初探完成后，向用户展示结构地图：
```
论文：{标题}
类型：{类型} | 共 {N} 页 | 发表于 {venue}
结构：1.Introduction(p1) → 2.Related Work(p2-3) → 3.Method(p4-6) → 4.Experiments(p7-9) → 5.Conclusion(p10)
```

---

### 层2 — 类型路由（根据初探自动判断）

| 论文类型 | 判断依据 | 笔记模板 | 默认读取策略 |
|---------|---------|---------|------------|
| **短会议论文** | ≤12页，venue 为 NeurIPS/ICML/CVPR/ICLR/ACL 等 | `paper_notes.md` | 按 Section 边界两轮读完全文 |
| **长期刊/技术报告** | 13-20页，或 venue 为 TPAMI/IJCV/JMLR 等 | `paper_notes.md` | 初探后按 Section 边界精确分段读 |
| **综述论文** | >20页，或标题/摘要含 survey / review / overview | `paper_notes_survey.md` | 摘要→结论→分类体系→对比表格 |
| **系统论文** | 标题/摘要含 system / framework / platform | `paper_notes_system.md` | 重点读架构设计节和评估节 |
| **Workshop/短文** | ≤6页 | `paper_notes.md` | 一轮读完（pages 1-6） |

> 层2 识别完成后，**自动选定对应模板**，无需用户手动指定。
> 若类型判断有歧义，告知用户识别结果并确认后再继续。

---

### 层3 — 目标路由（询问用户）

初探展示结构地图后，**主动询问用户**：

> 「这篇论文共 X 页（{类型}），结构已识别。你想要哪种阅读模式？
> **(A) 快速扫读** — 只读摘要+结论，2分钟掌握核心要点
> **(B) 方法聚焦** — 精读 Method 节，理解技术细节
> **(C) 完整精读** — 逐节读完，填写完整笔记模板」

根据用户选择，执行对应策略：

#### 模式 A — 快速扫读
- 读：摘要（p1）+ 结论（最后1-2页）
- 输出：一段话总结，不生成完整笔记文件
- 适用：快速筛选论文是否值得精读

#### 模式 B — 方法聚焦
- 读：摘要（p1）+ 从结构地图定位 Method 节 + 实验结果节
- 输出：填写笔记模板的「方法」和「实验」部分，其他字段留空
- 适用：想学/借鉴具体技术方案

#### 模式 C — 完整精读
- 读：按论文类型策略，覆盖全文所有节
- 输出：填写完整 paper_notes.md 模板
- 结束时**主动询问用户**：「这篇论文与你的工作有什么关联？」并记录回答

---

### 读取硬规则（所有模式均适用）

- 每次调用 Read 工具读 PDF 时，**必须指定 pages 参数**
- 单次最多读 20 页；超出时分批读取
- 内容完全基于 PDF 原文，**不臆测、不补充原文未提及的信息**
- 实验数据直接引用原文数字，注明表格/图编号

---

### 笔记保存规范

- 文件命名：`{第一作者姓氏}{年份}_{1-2关键词}.md`
  示例：`he2016_resnet.md`、`vaswani2017_transformer.md`
- 保存路径：`workspace/literature/`
- 完成后展示笔记路径和一句话摘要

---

## 文献索引

### 索引文件

**路径**：`workspace/literature/index.yaml`

每篇论文一个条目，格式：

```yaml
papers:
  - id: he2016_resnet                    # 同笔记文件名（不含 .md）
    title: "Deep Residual Learning for Image Recognition"
    first_author: "He"
    year: 2016
    venue: CVPR
    type: method                         # method / survey / system / workshop
    keywords: [residual learning, image classification, CNN]
    status: done                         # done / reading / to_read
    note_file: he2016_resnet.md          # 笔记文件名，to_read 时填 ""
    relevance: 5                         # 1-5 星，与当前研究的相关度
    summary: "残差连接解决深层网络退化，ImageNet SOTA"
    added_date: 2026-03-23
    related_experiments: []              # 关联实验名，无则留空列表
```

字段详细说明见 `templates/index_entry.yaml`。

---

### 更新时机（强制规则）

| 场景 | 操作 |
|------|------|
| 完成论文精读（模式 B 或 C）| 追加条目到 index.yaml，status=done |
| 用户说"加入待读列表" | 追加条目，status=to_read，note_file="" |
| 用户开始读一篇待读论文 | 将对应条目的 status 改为 reading |
| index.yaml 不存在 | 首次写入时自动创建，含文件头注释 |

**首次创建时的文件头**：
```yaml
# agent-sci 文献索引
# 路径：workspace/literature/index.yaml
# 字段说明见 modules/literature/templates/index_entry.yaml

papers:
```

---

## 阅读队列

索引中 `status: to_read` 的条目构成阅读队列。在索引基础上额外记录两个字段：

| 字段 | 说明 | 合法值 |
|------|------|--------|
| `priority` | 阅读优先级 | `high` / `medium`（默认）/ `low` |
| `source` | 来源说明（为什么加这篇）| 自由文本，如 `"cited in vaswani2017"` / `"导师推荐"` |

**完整 to_read 条目示例**：
```yaml
- id: brown2020_gpt3
  title: "Language Models are Few-Shot Learners"
  first_author: "Brown"
  year: 2020
  venue: NeurIPS
  type: method
  keywords: [few-shot learning, language model, GPT]
  status: to_read
  note_file: ""
  relevance: 5
  summary: ""
  added_date: 2026-03-23
  related_experiments: []
  priority: high
  source: "cited in he2016_resnet 重要引用"
```

> `priority` 和 `source` 字段对 `status: done` 的条目可省略。

---

### 队列操作指令

| 用户说 | Claude 行为 |
|--------|------------|
| "把 {论文名} 加入待读列表" | 询问 priority 和 source，追加 to_read 条目到 index.yaml |
| "我的待读队列" / "待读清单" | 读 index.yaml，过滤 to_read，按 priority 分组展示（见格式） |
| "这篇优先读" / "提高 {id} 优先级" | 将对应条目 priority 改为 high |
| "不读这篇了" / "移出 {id}" | 询问确认后删除对应条目 |
| "开始读 {id}" | 将 status 改为 reading，进入 PDF 阅读工作流 |

**队列展示格式**：
```
## 待读队列（共 N 篇）

### 高优先级（N 篇）
| ID | 标题 | 年份 | Venue | 来源 | 相关度 |
|----|------|------|-------|------|--------|
| .. | .... | .... | ..... | .... | ★★★★★  |

### 中优先级（N 篇）
...

### 低优先级（N 篇）
...
```

---

## arXiv 搜索

> **前提**：需配置 arXiv MCP 服务器，见 [`docs/environment.md`](../../docs/environment.md)。
> 未配置时本章节的工具不可用，可手动填写 index.yaml 条目。

### 可用工具

| 工具 | 说明 |
|------|------|
| `arxiv_search(query, max_results=5)` | 按关键词搜索论文，返回元数据列表 |
| `arxiv_get_paper(arxiv_id)` | 按 arXiv ID 获取完整元数据，生成 YAML 条目 |

### 触发词

- 「搜一下 {关键词} 的论文」
- 「arXiv 上找找 {关键词}」
- 「{关键词} 有什么最新工作」

### 完整工作流

```
用户：「搜一下 RAG 相关的论文」
  → 调用 arxiv_search("RAG retrieval augmented generation")
  → 展示 5 篇论文列表（含建议 index ID）

用户：「第 2 篇加入待读列表」
  → 调用 arxiv_get_paper("{arxiv_id}")
  → 自动生成 index.yaml 条目（status=to_read）
  → 询问：type / keywords / relevance / priority 是否需要修改？

用户确认后 → 追加写入 workspace/literature/index.yaml
```

> `type` 和 `keywords` 字段由用户确认后填写，其余字段自动填充。

---

## 其他指令映射

查询类指令统一**先读 `index.yaml`**，再按需加载对应 `.md` 笔记：

| 用户说 | Claude 行为 |
|--------|------------|
| "帮我写 related work" | 见「Related Work 草稿工作流」章节 |
| "检验这个 idea 的新颖性" / "有没有类似工作" | 见「新颖性检验工作流」章节 |
| "批量导入这些论文" / "把这几篇加入待读" | 见「批量导入工作流」章节 |
| "这个方向有哪些 SOTA" | 读 index.yaml → 按 keywords 过滤 → 按 year 排序 → 输出论文列表表格 |
| "读了多少论文" | 读 index.yaml → 统计 status=done 数量，按 type 分类展示 |
| "对比这几篇论文" | 读 index.yaml 定位条目 → 加载对应 .md → 输出对比表格（方法/数据集/指标）|
| "给我追这篇的参考文献" | 读对应 .md 中「重要引用」字段，列出追踪清单，询问是否加入待读列表 |
| "画 {方向} 的研究脉络图" | 读 index.yaml 过滤相关论文 → 生成 JSON spec → 调用 `visualization/scripts/plot_research_timeline.py` |
| "画 {方向} 的主题树" | 读 `topic_{方向}.md`（若存在）→ 生成 Mermaid mindmap 代码 → 调用 `visualization/scripts/render_mermaid.py` |

---

## 新颖性检验工作流

### 触发词

- "检验这个 idea 的新颖性"
- "我的想法是 {描述}，有没有类似工作"
- "这个方向做过了吗"

### 执行步骤

```
1. 用户描述 idea（或提供 idea 文件路径）
2. Claude 提取关键词（方法名、任务类型、技术组件，3~5 个）
3. 读 index.yaml → 按 keywords 字段匹配，找相关度最高的 3~5 篇
4. 若相关论文 ≥ 1 篇：
   a. 加载对应 .md 笔记（方法核心思路 + 局限字段）
   b. 输出对比表格：
      | 维度         | 用户 idea | {论文A} | {论文B} |
      |------------|---------|---------|---------|
      | 核心机制     |         |         |         |
      | 解决的问题   |         |         |         |
      | 关键差异     | ← 重点  |         |         |
   c. 判断新颖性等级：
      - 高度重叠（>70%）：明确告知，建议调整方向
      - 部分重叠（30~70%）：指出差异点，建议强调差异
      - 较少重叠（<30%）：确认新颖，提示需引用这些作为对比基线
5. 若 index.yaml 中无相关论文：
   → 提示「本地文献库未找到相关工作，建议先用 arXiv 搜索确认」
   → 询问是否立即搜索
6. 输出建议：如何调整 idea 以最大化新颖性，推荐对比基线论文
```

---

## 批量导入工作流

### 触发词

- "批量导入这些论文：{arXiv ID 列表}"
- "把这几篇都加入待读列表：{列表}"
- "我有一批论文要导入"

### 执行步骤

```
1. 用户提供 arXiv ID 列表（支持：逗号分隔 / 换行分隔 / 空格分隔）
   或标题列表（title 模糊匹配 arxiv_search）
2. 逐个处理（每次调用 arxiv_get_paper）：
   - 展示进度：「[1/5] 获取 2301.00001...」
   - 生成 YAML 条目（status=to_read，priority=medium）
   - 检测 index.yaml 中是否已存在（按 id 比对），重复则标注跳过
3. 全部获取完成后，展示批量预览表格：
   | # | ID | 标题 | 年份 | Venue | 操作 |
   |---|----|------|------|-------|------|
   | 1 | 2301.00001 | ... | 2023 | NeurIPS | 待导入 |
   | 2 | 2301.00002 | ... | 2023 | ICML | 已存在（跳过）|
4. 询问用户：
   - 「是否统一设置 priority？（默认 medium）」
   - 「是否添加统一的 source 说明？」
5. 用户确认后，一次性批量追加到 index.yaml
6. 输出：「已导入 N 篇，跳过 M 篇（已存在）」
```

> **未配置 arXiv MCP 时的降级**：提示用户手动提供标题/年份/venue，
> Claude 填写最小必填字段（id/title/year/venue/status=to_read），追加到 index.yaml。

---

## Related Work 草稿工作流

### 触发词

- "帮我写 related work"
- "帮我写 {方向} 的相关工作"

### 执行步骤

```
1. 询问用户：
   a. Related Work 的方向关键词（如 "RAG, dense retrieval, knowledge-intensive NLP"）
   b. 本文方法名称（用于在草稿末段体现差异）
   c. 篇幅要求（短：1~2段 / 中：3~4段 / 长：5段以上，默认中）

2. 读 index.yaml → 过滤 keywords 匹配 + status=done 的条目
   → 若匹配 <3 篇：提示「精读论文不足，建议先精读更多相关文献」
   → 展示将使用的论文列表，询问用户是否需要增减

3. 加载每篇论文的 .md 笔记（提取：一句话总结、方法核心思路、局限）

4. 将论文按方法类别分组（参考各笔记的 keywords 和 type 字段）：
   示例分组：检索增强方法 / 知识编辑方法 / 端到端方法

5. 按以下结构生成草稿：
   [第1段] 领域背景 + 问题定义（2~3句）
   [每类1段] 该类方法综述：代表工作 → 共同局限 → 过渡到下一类
   [最后1段] 与本文方法的差异（明确差异，不评价优劣）

6. 草稿末尾附：
   - 引用列表（格式：\cite{id}，如 \cite{vaswani2017_transformer}）
   - to_read 中与方向相关的论文提醒：「以下论文尚未精读，可能需要补充」

7. 询问：「哪段需要调整？是否增加/删除某篇论文？」
```

---

## 主题综合文档

将某个研究方向的多篇笔记综合成一份结构化方向概览，用于写 related work 的前置整理。

### 触发词

| 用户说 | 操作 |
|--------|------|
| "整理一下 {方向} 的文献" | 生成主题综合文档 |
| "帮我做 {方向} 的文献综述框架" | 同上 |
| "更新 {主题} 的综合文档" | 重新扫描 index.yaml，刷新文档 |

### 文件命名

`topic_{方向名}.md`，保存至 `workspace/literature/`。

示例：`topic_rag.md`、`topic_sft_alignment.md`

### 生成流程

```
1. 询问用户：方向关键词（可多个，用于过滤 index.yaml）
2. 读 index.yaml → 过滤 keywords 字段包含任一关键词的条目
3. 分别加载 status=done 条目对应的 .md 笔记文件
4. 依次填写 topic_summary.md 模板：
   a. 时间线：按 year 排序，提炼每篇核心贡献
   b. 分类地图：按方法类别归类，参考各笔记的"方法"节
   c. 数据集：汇总各笔记的实验数据集字段
   d. 研究空白：综合各笔记的"局限"和"未来方向"字段，去重
   e. 覆盖论文列表：含所有 done + to_read 条目，标注状态
5. 保存文件，展示路径
6. 主动询问：「还有哪些论文需要加入？与你工作的关联是什么？」
```

> 若有 status=to_read 的条目（无笔记），在"覆盖论文列表"中标注"待读"，
> 并提示：「以下论文尚未精读，数据集和研究空白章节可能不完整。」

### 更新规则

每次新增论文笔记后，若该论文 keywords 与某个已有 topic 文档匹配，
询问用户是否同步更新对应的主题综合文档。

---

## 笔记必填字段（完整精读模式）

以下字段不得留空：
1. 一句话总结
2. 问题定义（解决什么 + 现有不足）
3. 方法核心思路
4. 主要实验结果（至少一项核心指标+数值）
5. 优点 & 局限
