# 框架架构设计

## 设计哲学

**agent-sci** 的核心设计原则：

1. **模块即插件**：每个功能模块是独立的"插件"，可以单独使用，互不耦合
2. **CLAUDE.md 分层**：根目录负责全局路由，模块目录负责专项指令，职责清晰
3. **框架与数据分离**：`modules/` 是框架代码（进 git），`workspace/` 是用户数据（不进 git）
4. **渐进式扩展**：从最简结构开始，按需添加模块，不强制一次性完整

---

## 目录结构

```
agent-sci/
│
├── CLAUDE.md                    # 根指令：全局约定 + 模块路由索引
├── README.md                    # GitHub 主页
├── .gitignore
│
├── modules/                     # ★ 核心扩展点：所有功能模块
│   ├── README.md                # 模块目录说明 + 新增模块指引
│   │
│   ├── ideas/                   # 想法孵化模块
│   │   ├── CLAUDE.md
│   │   └── templates/
│   │       └── idea_canvas.md
│   │
│   ├── experiments/             # 实验管理模块
│   │   ├── CLAUDE.md
│   │   ├── scripts/
│   │   │   └── exp_manager.py
│   │   └── templates/
│   │       ├── experiment_log.md
│   │       └── research_plan.md
│   │
│   ├── visualization/           # 可视化模块
│   │   ├── CLAUDE.md
│   │   └── scripts/
│   │       ├── plot_training.py
│   │       └── make_table.py
│   │
│   ├── literature/              # 文献管理模块
│   │   ├── CLAUDE.md
│   │   └── templates/
│   │       └── paper_notes.md
│   │
│   └── writing/                 # 论文写作模块
│       ├── CLAUDE.md
│       └── latex-templates/
│           └── README.md
│
├── workspace/                   # 用户工作数据（.gitignore 排除）
│   ├── ideas/                   # idea 文件
│   ├── experiments/             # 实验数据
│   ├── literature/              # 论文笔记
│   └── outputs/                 # 最终输出（图表、表格）
│
└── docs/                        # 框架文档
    ├── architecture.md          # 本文件
    ├── getting-started.md       # 快速入门
    └── contributing.md          # 贡献指南（添加新模块）
```

---

## CLAUDE.md 层级工作原理

Claude Code 会自动从当前目录向上逐层加载所有 `CLAUDE.md`。

```
用户在 modules/visualization/ 目录下工作时，Claude 加载：
  1. f:/agent-sci/CLAUDE.md             （全局路由 + 全局约定）
  2. f:/agent-sci/modules/visualization/CLAUDE.md  （可视化专项指令）
```

这意味着：
- **根 CLAUDE.md** 只写全局规则，不写细节
- **模块 CLAUDE.md** 只写本模块规则，不重复全局内容

---

## 扩展模式

### 添加新模块（最简）
```
modules/new-module/
└── CLAUDE.md
```

### 添加新模块（完整）
```
modules/new-module/
├── CLAUDE.md        # 必须
├── README.md        # 推荐
├── scripts/         # 如有可执行脚本
└── templates/       # 如有模板文件
```

### 添加新脚本到已有模块
直接在对应模块的 `scripts/` 目录下创建，
在模块的 `CLAUDE.md` 脚本列表中登记。

---

## 数据流

```
用户意图
  → 根 CLAUDE.md 路由到对应模块
  → 模块 CLAUDE.md 指导具体行为
  → 脚本/模板处理数据
  → 结果写入 workspace/
```

---

## 版本规划

| 版本 | 里程碑 |
|------|-------|
| v0.1 | 框架骨架 + 核心 5 模块基础功能 |
| v0.2 | 多实验对比图、专项图表（混淆矩阵/ROC）|
| v0.3 | LaTeX 会议模板填充（NeurIPS/ICML/CVPR）|
| v0.4 | 实验结果自动汇总报告 |
| v1.0 | 文档完整、测试覆盖、正式开源发布 |
