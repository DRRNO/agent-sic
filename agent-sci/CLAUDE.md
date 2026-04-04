# agent-sci — AI 科研辅助框架

> **版本**：v0.1.0-alpha
> **定位**：面向科研人员的模块化 Claude Code 辅助平台

---

## 框架全局导航

本框架采用**模块化架构**，每个功能模块独立存放于 `modules/` 下，
并携带自己的 `CLAUDE.md`。Claude Code 进入特定模块目录时会自动加载
对应指令。

```
modules/
├── ideas/          实验想法孵化与讨论
├── experiments/    实验全生命周期管理
├── visualization/  图表生成（训练曲线、三线表、专项图）
├── literature/     文献阅读与管理
└── writing/        论文写作与 LaTeX 模板
```

用户实际工作数据存放在 `workspace/`（已加入 .gitignore，不进仓库）。

---

## 全局行为约定

### 语言
- 与用户交流默认使用**中文**
- 代码注释、变量名使用**英文**
- 图表标签按用户要求决定中/英文

### 文件操作
- 读先于改：修改任何文件前必须先 Read
- 不创建不必要的文件
- 用户数据统一写入 `workspace/`，不污染框架代码

### 模块调用
当用户说出以下关键词时，引导至对应模块：

| 用户意图 | 对应模块 | 触发词示例 |
|---------|---------|----------|
| 头脑风暴 / 讨论 idea | `modules/ideas/` | "想法"、"idea"、"方向" |
| 实验管理 | `modules/experiments/` | "新建实验"、"实验记录"、"跑实验" |
| 画图 / 可视化 | `modules/visualization/` | "画图"、"曲线"、"三线表" |
| 读论文 / 文献 | `modules/literature/` | "读论文"、"笔记"、"文献" |
| 写论文 / LaTeX | `modules/writing/` | "写论文"、"LaTeX"、"投稿" |

### 扩展约定
- 新增功能模块：在 `modules/` 下创建新目录，参考 `docs/contributing.md`
- 新增脚本：放入对应模块的 `scripts/` 子目录
- 新增模板：放入对应模块的 `templates/` 子目录

### 版本管理约定（每次改动后必须执行）
每次修改任意模块的文件后：
1. 在该模块的 `CHANGELOG.md` 表格**顶部**插入新版本行（版本号、日期、一句话摘要）
2. 在该模块的 `changelog/` 目录下新建 `vX.XX.md`，填写详细更新内容
3. 同步更新 `modules/CHANGELOG.md` 中对应模块的当前版本号和摘要

版本号规则：小改动末位+1（v1.00→v1.01），新功能次位+1（v1.01→v1.10），破坏性变更主版本+1。

---

## 快速任务索引

```
新建实验        → python modules/experiments/scripts/exp_manager.py new --name {name}
画训练曲线      → python modules/visualization/scripts/plot_training.py --input {csv}
生成三线表      → python modules/visualization/scripts/make_table.py --input {csv}
查看所有实验    → python modules/experiments/scripts/exp_manager.py list
```

---

## 依赖环境

> 完整依赖列表和 MCP 配置见 [`docs/environment.md`](docs/environment.md)。

开发环境：Conda 环境 `agent-sci`（Python 3.10）。运行脚本前先执行：
```bash
conda activate agent-sci
```
