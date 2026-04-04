# 快速入门

## 安装

```bash
git clone https://github.com/your-username/agent-sci.git
cd agent-sci
pip install matplotlib seaborn pandas numpy tabulate pyyaml
```

## 可选：环境增强

arXiv MCP 等可选功能的安装和配置，见 [环境配置文档](environment.md)。

## 在 Claude Code 中使用

在项目根目录打开 Claude Code，`CLAUDE.md` 会自动加载。
直接用自然语言和 Claude 交流即可：

```
你：新建一个实验，名字叫 transformer_ablation
你：帮我画训练曲线，数据在 workspace/experiments/xxx/results/log.csv
你：帮我生成三线表，数据如下：[粘贴数据]
你：我想读一篇论文，帮我创建笔记
你：我有一个新 idea，帮我整理一下
```

## 工作流示例

### 典型科研日

```
1. 早上：整理昨天的想法
   → "我昨天想到一个新方向，帮我记录下来..."

2. 跑实验前：创建实验
   → "新建实验 20240322_baseline_v1"

3. 实验完成：可视化结果
   → "帮我画训练曲线..."
   → "帮我生成主实验的三线表..."

4. 读论文：结构化记笔记
   → "帮我读这篇论文 [标题]"

5. 写作阶段：使用会议模板
   → "用 NeurIPS 模板，帮我起草摘要"
```

## 目录说明

| 目录 | 用途 | 是否进 git |
|------|------|----------|
| `modules/` | 框架功能模块 | 是 |
| `workspace/` | 你的实际工作数据 | 否 |
| `docs/` | 框架文档 | 是 |

> `workspace/` 中的内容不会提交到 git，请自行备份重要数据。
