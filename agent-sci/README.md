# agent-sci

> 面向科研人员的模块化 Claude Code 辅助框架

## 这是什么

**agent-sci** 是一个让 Claude Code 真正融入科研工作流的开源框架。
它不是一个简单脚本集合，而是一个**可扩展的科研辅助平台**，通过模块化架构
让 AI 理解并参与科研的每一个环节。

## 功能模块

| 模块 | 功能 |
|------|------|
| `ideas/` | Idea 孵化、创新点讨论、研究方向评估 |
| `experiments/` | 实验全生命周期管理（创建/追踪/归档） |
| `visualization/` | 训练曲线、三线表、专项图表生成 |
| `literature/` | 论文结构化笔记、文献综述辅助 |
| `writing/` | LaTeX 模板（NeurIPS/ICML/CVPR 等）、写作辅助 |

## 快速开始

```bash
git clone https://github.com/your-username/agent-sci.git
cd agent-sci
pip install matplotlib seaborn pandas numpy tabulate pyyaml
```

> 完整环境配置（可选包、MCP 服务器）见 [docs/environment.md](docs/environment.md)。

在 Claude Code 中打开项目目录，直接用中文交流：

```
"新建实验 baseline_v1"
"帮我画训练曲线"
"生成三线表"
"帮我读这篇论文"
"用 NeurIPS 模板起草摘要"
```

## 文档

- [快速入门](docs/getting-started.md)
- [环境配置](docs/environment.md)
- [架构设计](docs/architecture.md)
- [贡献指南](docs/contributing.md)

## 路线图

- [x] v0.1：框架骨架 + 核心 5 模块
- [ ] v0.2：多实验对比图、混淆矩阵、ROC 曲线
- [ ] v0.3：LaTeX 会议模板（NeurIPS / ICML / CVPR / ICLR）
- [ ] v0.4：实验结果自动汇总报告
- [ ] v1.0：正式发布

## 参与贡献

欢迎提交 Issue 和 PR！详见 [贡献指南](docs/contributing.md)。

## License

MIT
