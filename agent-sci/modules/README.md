# Modules — 功能模块目录

每个子目录是一个独立功能模块，包含：
- `CLAUDE.md`：该模块的 Claude Code 专属指令
- `scripts/`：可执行脚本（可选）
- `templates/`：Markdown / LaTeX 模板（可选）
- `README.md`：模块说明（可选）

## 已有模块

| 模块 | 目录 | 功能 |
|------|------|------|
| 想法孵化 | `ideas/` | Idea 记录、评估、讨论 |
| 实验管理 | `experiments/` | 实验创建、追踪、归档 |
| 可视化 | `visualization/` | 训练曲线、三线表、专项图 |
| 文献管理 | `literature/` | 论文笔记、文献综述 |
| 论文写作 | `writing/` | LaTeX 模板、写作辅助 |

## 添加新模块

参考 `docs/contributing.md`。最简模块结构：

```
modules/your-module/
└── CLAUDE.md     # 必须，定义模块的 Claude 行为
```
