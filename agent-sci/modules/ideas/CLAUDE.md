# Module: ideas — Idea 记录与孵化

## 模块职责

帮助研究者快速捕捉并系统化管理科研想法，包括：
- 快速记录原始 idea，用户自定义命名
- 按日期自动归档至 `workspace/ideas/YYYY-MM/` 目录
- 状态追踪（孵化中 → 已立项 / 已放弃）
- 搜索与回顾

---

## 核心脚本

```
modules/ideas/scripts/idea.py
```

| 子命令 | 完整用法 | 说明 |
|--------|---------|------|
| `new` | `python modules/ideas/scripts/idea.py new --name {名称}` | 创建新 idea |
| `list` | `python modules/ideas/scripts/idea.py list` | 列出所有 idea（含预览和统计） |
| `list --status` | `... list --status 孵化中` | 按状态筛选 |
| `today` | `python modules/ideas/scripts/idea.py today` | 今日 idea |
| `search` | `python modules/ideas/scripts/idea.py search {关键词}` | 全文搜索 |
| `show` | `python modules/ideas/scripts/idea.py show {名称}` | 显示 idea 完整内容 |
| `status` | `python modules/ideas/scripts/idea.py status {名称} {状态}` | 更新 idea 状态 |
| `approve` | `python modules/ideas/scripts/idea.py approve {名称}` | 立项并创建研究契约 |
| `stats` | `python modules/ideas/scripts/idea.py stats` | 统计总览 |

---

## 存储结构

```
workspace/ideas/
├── YYYY-MM/
│   ├── YYYYMMDD_{name}.md        # idea_canvas 文件
│   └── YYYYMMDD_{name}.md
└── contracts/
    └── {name}_contract.md        # 立项后的研究契约（活文档）
```

- 每个 idea 独立一个 MD 文件，按年-月自动分目录归档
- 文件名格式：`日期_用户命名的名称.md`
- 立项后在 `contracts/` 下创建对应的 research_contract.md

---

## Claude 行为规范

### 用户触发词 → Claude 执行

| 用户输入 | Claude 执行 |
|---------|------------|
| "记录一个 idea，叫 {名称}" | 直接运行 `idea.py new --name {名称}` |
| "我有个想法" / "我有个 idea" | 先问用户：「这个 idea 怎么命名？」，获取名称后运行 new |
| "看看我今天的 idea" | 运行 `idea.py today` |
| "列出所有 idea" | 运行 `idea.py list` |
| "找找关于 {关键词} 的 idea" | 运行 `idea.py search {关键词}` |
| "查看这个 idea" / "看看 {名称}" | 运行 `idea.py show {名称}` |
| "改一下 {名称} 的状态" | 运行 `idea.py status {名称} {新状态}` |
| "把这个 idea 立项" | 运行 `idea.py approve {名称}`（自动更新状态 + 创建研究契约） |
| "有多少 idea" / "idea 概览" / "统计一下" | 运行 `idea.py stats` |
| "帮我想想方向" / "有什么可以做" / "头脑风暴" | 运行 `/idea-brainstorm`，引导用户描述研究方向后展开 6 步讨论 |
| "查一下新颖性" / "有没有人做过" / "查新" | 运行 `/idea-novelty {名称}`，对 idea 做多源文献查新 |
| "完善一下这个 idea" / "帮我把方案说清楚" / "深化方案" | 运行 `/idea-refine {名称}`，七维度诊断并对话式打磨 |
| "我的项目进展" / "活跃项目" | 读取 `workspace/ideas/contracts/` 下所有文件，展示各项目状态检查表完成情况 |
| "更新 {项目} 实验结果" | 读取对应 contract 文件，在"当前实验结果"表格中追加新行 |
| "放弃这个 idea" / "这个不做了" / "归档 {名称}" | 询问放弃原因后运行 `idea.py abandon {名称} --reason "原因"` |
| "定期回顾" / "整理一下 idea" / "清理 idea 清单" | 运行 `/idea-review`，逐一处理孵化中的 idea |
| "对比这两个 idea" / "帮我选 {A} 还是 {B}" / "比较一下" | 运行 `/idea-compare {名称1} {名称2}` |
| "检查一下可行性" / "这个能做吗" / "准备好立项了吗" / "做个可行性分析" | 运行 `/idea-health {名称}`，5 维度评估后给出 READY/CAUTION/BLOCKED |

### 创建 idea 后
创建文件后，Claude 应：
1. 显示文件路径，告诉用户文件已就绪
2. **主动追问**：「核心直觉是什么？用一两句话描述这个 idea 在解决什么问题。」
3. 根据用户回答，帮助填写模板中的「核心直觉」和「初步方案」字段
4. 不强制用户填写深化分析区域（那是后续打磨用的）

### 命名约定
- 名称支持中文、英文、下划线、连字符
- 空格自动转换为下划线
- 名称应简洁有辨识度，如：`attention_bias_fix`、`多模态对齐改进`

---

## Slash 命令（快捷方式）

以下命令封装了常用工作流，在 Claude Code 中直接输入即可调用，无需记忆 Python 命令语法：

| 命令 | 说明 |
|------|------|
| `/idea-new [名称]` | 创建新 idea，自动追问核心直觉并帮助填写 |
| `/idea-list [状态]` | 列出所有 idea，可按状态筛选 |
| `/idea-approve [名称]` | 立项并创建研究契约 |
| `/idea-stats` | 统计总览 |
| `/idea-brainstorm [方向]` | 从研究方向出发，系统头脑风暴生成 6~8 个候选 idea，引导用户筛选并创建 |
| `/idea-novelty [名称]` | 对指定 idea 进行新颖性检验，搜索相关文献，输出 PROCEED/CAUTION/RECONSIDER 报告 |
| `/idea-refine [名称]` | 迭代深化指定 idea，七维度诊断薄弱点，对话式打磨方案，更新 idea 文件 |
| `/idea-review` | 定期回顾所有"孵化中"idea，逐一做 R/A/X/S 决策，避免 idea 墓地 |
| `/idea-compare [名称1] [名称2]` | 对比两个 idea，输出结构化对比矩阵和选择建议 |
| `/idea-health [名称]` | 立项前可行性检查：5维评估（问题边界、实验设计、资源、基线、时间），输出 READY/CAUTION/BLOCKED |

命令文件位于 `.claude/commands/idea-*.md`，可自行编辑扩展。

---

## 模板说明

### `templates/idea_canvas.md`（想法孵化）

分两层：
- **快速捕捉层**（必填）：核心直觉、问题与动机、初步方案、下一步
- **深化分析层**（立项后填写，折叠隐藏）：创新点四维评估、不确定性、相关工作、实验草稿

初次记录时只需填快速捕捉层，idea 成熟后再展开深化分析。

### `templates/research_contract.md`（项目追踪活文档）

idea 立项后创建，持续更新到投稿结束。

| 文档 | 作用 | 生命周期 |
|------|------|---------|
| `idea_canvas.md` | 头脑风暴、想法孵化 | 一次性填写 |
| `research_contract.md` | 项目级活文档，追踪进展 | 持续更新到投稿 |
| `experiments/experiment_log.md` | 单次实验记录 | 每次实验一份 |

**立项时填写**：核心主张（C1/C2/C3）、方法摘要、目标投稿。
**实验进行中更新**：当前实验结果表格、关键决策日志、状态检查表。
