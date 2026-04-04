# Module: writing — 论文写作辅助

## 模块职责

辅助论文写作全流程：
- 论文结构设计与各章节写作
- 摘要、审稿回复等专项文档起草
- 段落润色与学术英文表达优化
- LaTeX 编译、词数统计、问题检查
- 引导用户获取和使用会议官方 LaTeX 模板

---

## 模板文件

| 模板 | 用途 |
|------|------|
| `templates/paper_plan.md` | 论文规划：一句话贡献、主张-证据矩阵、章节页面预算、主图规划、前置检查 |
| `templates/paper_structure.md` | 各章节（Abstract/Intro/Related/Method/Exp/Conclusion）写作框架与自查清单 |
| `templates/abstract_template.md` | Abstract 5 句式框架、填写示例、常用强动词、质量自查 |
| `templates/rebuttal_template.md` | 审稿回复逐条格式、常用短语库、完整示例 |
| `templates/slides_outline.md` | 演讲大纲：按场景分张数，每张 slide 一个核心信息 + 图表建议 + speaker note |

---

## 脚本

| 脚本 | 命令 | 功能 |
|------|------|------|
| `scripts/latex_helper.py` | `compile` | 调用 pdflatex/xelatex，清晰显示错误 |
| | `wordcount` | 统计正文英文词数（排除注释和命令） |
| | `check` | 检查未引用图表、缺 label、直引号等问题 |
| | `clean` | 清理 .aux .log .bbl 等编译辅助文件 |

```bash
# 使用示例
python modules/writing/scripts/latex_helper.py compile  --input paper.tex
python modules/writing/scripts/latex_helper.py wordcount --input paper.tex
python modules/writing/scripts/latex_helper.py check    --input paper.tex
python modules/writing/scripts/latex_helper.py clean    --input paper.tex
```

---

## LaTeX 模板获取

> 各会议官方 LaTeX 模板版权归各会议所有，框架不内置，用户自行下载。

| 会议/期刊 | 官方下载位置 |
|----------|------------|
| NeurIPS | https://neurips.cc → Author Instructions → LaTeX Style |
| ICML | https://icml.cc → Author Instructions → Style Files |
| CVPR / ICCV / ECCV | https://cvpr.thecvf.com → Author Guidelines |
| ICLR | https://openreview.net（模板随年度更新）|
| AAAI | https://aaai.org → Author Kit |
| ACL / EMNLP / NAACL | https://acl-org.github.io/ACLPUB/ → style files |
| IEEE Transactions | https://www.ieee.org → Author Center → LaTeX Style |
| Overleaf 模板库 | https://www.overleaf.com/latex/templates（搜索会议名） |

**本地组织方式**：下载后放入：
```
modules/writing/latex-templates/{会议名}/
├── main.tex
├── neurips_2024.sty   （或 .cls）
└── references.bib
```

---

## 写作工作流

### 阶段 0：叙事设计（开笔前必做）

**触发词**："帮我规划论文" / "论文怎么讲故事" / "起草论文计划"

Claude 行为：
1. 读 `workspace/ideas/contracts/{项目名}_contract.md`（若存在）→ 提取已有 Claims 和实验结果
2. 询问用户：
   - 目标 Venue（决定页面预算：ICLR/NeurIPS=9页，ICML=8页，CVPR/ACL=8页）
   - 论文类型（方法类 / 系统类 / 实证分析类 / 理论类）
   - 最强的一个定量结果（用于 Abstract 和 Introduction 前置）
3. 填写 `templates/paper_plan.md` 模板：
   - 先写"一句话贡献"——直接说"做了什么/比什么好多少"，不提领域背景
   - 填写主张-证据矩阵（从 contract 迁移 Claims，补充实验支撑）
   - 按 Venue 调整章节页面预算，确保合计 ≤ 上限
   - 描述 Figure 1 主图的对比内容（不只是架构图）
4. 完成 Front-loading Check：4 项全通过才算合格
   - 若有项未通过，明确告知用户缺什么，暂不继续
5. 保存到 `workspace/writing/{项目名}_paper_plan.md`
6. 询问：「哪条 Claim 还缺实验支撑？是否现在补充到 research_contract？」

> 叙事设计完成后，再进入阶段 1 细化各章节结构。

---

### 阶段 1：论文结构设计

**触发词**："帮我设计论文结构" / "论文大纲" / "各章节写什么"

Claude 行为：
1. 读 `templates/paper_structure.md`
2. 询问用户：研究类型（方法/系统/综述）+ 核心方法 + 主要实验结果
3. 为每个 Section 输出 2–4 句话的内容规划
4. 输出完整的节标题树（`\section` / `\subsection` 层级）

---

### 阶段 2：Abstract 写作

**触发词**："帮我写摘要" / "写 Abstract" / "摘要怎么写"

Claude 行为：
1. 读 `templates/abstract_template.md`
2. 询问用户：方法一句话描述 + 数据集 + 主要定量结果
3. 按 5 句式框架生成初稿（< 200 词）
4. 对照质量自查清单逐项检查并修正

---

### 阶段 3：逐章写作辅助

**触发词**："帮我写 related work" / "帮我写 introduction" / "写 {章节名}"

Claude 行为：
1. 读 `templates/paper_structure.md` 对应章节结构
2. 询问用户提供相关论文列表（或读 `workspace/literature/index.yaml`）
3. 按结构分组，起草段落初稿
4. 标注引用位置（`\citep{key}`）

---

### 阶段 4：润色与表达优化

**触发词**："润色这段话" / "改善表达" / "学术英文"

Claude 行为：
- 保持原意，改善：主动语态、动词精确性、冗余词删除
- 常见替换：various → specific / some → X% of / we try → we propose
- 若有中文原稿：翻译后立即优化为学术英文风格

---

### 阶段 5：LaTeX 操作

**触发词**："修复 LaTeX 报错" / "编译我的论文" / "查词数" / "检查我的 LaTeX"

Claude 行为：
- 编译：运行 `latex_helper.py compile --input {file}`，解析错误信息，定位问题并修复
- 检查：运行 `latex_helper.py check --input {file}`，逐条说明发现的问题
- 词数：运行 `latex_helper.py wordcount --input {file}`，报告估算词数
- 修复错误：读取错误上下文，定位 .tex 文件中的问题行，提出修复方案

---

### 阶段 6：审稿回复（Rebuttal）

**触发词**："写 rebuttal" / "回复审稿意见" / "审稿回复"

Claude 行为：
1. 读 `templates/rebuttal_template.md`
2. 用户粘贴审稿意见（每位 Reviewer 的 Weakness / Questions）
3. 逐条分析：是否需要实验 / 是否是误解 / 是否需要修改
4. 按模板格式起草每条回复
5. 汇总修改列表（Summary of Changes）

---

### 阶段 7：演讲 Slides 大纲

**触发词**："帮我做 slides" / "准备汇报材料" / "做演讲大纲" / "会议汇报怎么讲"

Claude 行为：
1. 询问发言场景 → 确定幻灯片数量范围：
   - Poster Talk（3-5 min）：5-8 张
   - Spotlight（5-8 min）：8-12 张
   - Oral（15-20 min）：15-20 张
   - Invited Talk（30-45 min）：25-35 张
2. 读 `workspace/writing/{项目名}_paper_plan.md`（若存在）→ 提取一句话贡献 + 图表清单
3. 按 `templates/slides_outline.md` 起草大纲，每张 slide 填写：
   - **核心信息**（这张要传达的一句话）
   - **建议图表**（来自 paper_plan 图表清单，或建议新图类型）
   - **Speaker Note**（30 秒内要说的内容）
4. 规则自检：
   - [ ] 每张 slide 只有一个核心信息
   - [ ] 有图表的 slide 比例 ≥ 60%
   - [ ] 第一张内容 slide 不以"In this paper..."开头
   - [ ] 最后一张包含预判 Q&A
5. 保存到 `workspace/writing/{项目名}_slides_outline.md`
6. 告知用户：大纲是工具无关的，可用 PowerPoint / Keynote / Beamer / Canva 制作

---

## 写作规范

### 学术英文风格
- 主动语态优先（"We propose" 而非 "A method is proposed"）
- 避免模糊词：various、several、some → 改用具体数字或限定词
- 数字 < 10 用英文（one、two、three），≥ 10 用数字
- 简洁精确：删除 "it is important to note that"、"it is worth mentioning that"

### LaTeX 约定
- 图表引用：`\cref{fig:xxx}` / `\cref{tab:xxx}`（需 `cleveref` 包）
- 数学：行内 `$...$`，独立行 `\begin{equation} ... \end{equation}`
- 引用：`\citep{key}`（括号引用）/ `\citet{key}`（文内引用）
- 引号：使用 `` `...` `` 或 `` ``...'' ``，不用 `"..."`
- 图片目录：统一放 `figures/`
- 三线表：`\usepackage{booktabs}`，配合 `\toprule \midrule \bottomrule`
- 图标题在下方，表标题在上方

---

## 用户指令映射

| 用户说 | Claude 行为 |
|--------|------------|
| "帮我规划论文" / "论文怎么讲故事" | 读 paper_plan.md 模板，执行阶段0叙事设计，输出 paper_plan.md 文件 |
| "帮我设计论文结构" | 读 paper_structure.md，询问研究类型，输出各节内容规划 |
| "帮我写摘要 / Abstract" | 读 abstract_template.md，询问方法+结果，生成 5 句式初稿 |
| "帮我写 related work" | 读 paper_structure.md Related Work 节 + index.yaml，按分组起草 |
| "帮我写 Introduction" | 读 paper_structure.md Introduction 节，生成漏斗式结构草稿 |
| "润色这段话" | 保持原意，主动语态、精确动词、去冗余 |
| "修复 LaTeX 报错" | 运行 latex_helper.py compile，解析并修复错误 |
| "检查我的 LaTeX" | 运行 latex_helper.py check，逐条报告问题 |
| "查词数" | 运行 latex_helper.py wordcount |
| "清理辅助文件" | 运行 latex_helper.py clean |
| "写 rebuttal / 审稿回复" | 读 rebuttal_template.md，用户粘贴意见，逐条起草回复 |
| "用 {会议} 模板" | 定位 latex-templates/{会议}/ 目录；若不存在，给出官方下载链接 |
| "帮我做 slides / 演讲大纲" | 询问场景，读 slides_outline.md 模板，按场景起草幻灯片大纲 |
