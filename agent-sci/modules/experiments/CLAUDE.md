# Module: experiments — 实验全生命周期管理

## 模块职责

管理实验从创建到归档的完整流程：
- 标准化实验目录结构
- 超参配置管理（config.yaml）
- 实验日志记录
- 实验对比与状态追踪

## 实验目录规范

所有实验数据存放于 `workspace/experiments/`（不进入 git）：

```
workspace/experiments/{YYYYMMDD}_{name}_{version}/
├── config.yaml          超参配置（必须，确保可复现）
├── log.md               实验记录（必须）
├── results/             原始输出（csv、json、ckpt 等）
└── figures/             该实验专属图表
```

**命名格式**：`YYYYMMDD_{实验目标}_{版本号}`
示例：`20240322_transformer_ablation_v2`

## 实验类型系统

新建实验时通过 `--type` 指定类型，不同类型使用不同的 config / log 模板：

| 类型 | `--type` | config 模板 | log 模板 | 适用场景 |
|------|---------|------------|---------|---------|
| 通用实验 | `general`（默认）| 内置通用模板 | `experiment_log.md` | 分类、检测等传统训练 |
| SFT 微调 | `sft` | `sft_config.yaml` | `sft_experiment_log.md` | LoRA / QLoRA / 全量微调 |

> 扩展新类型：在 `templates/` 下添加对应模板文件，在 `exp_manager.py` 的 `EXP_TYPES` 字典中注册即可。

## 使用方式

```bash
# 新建通用实验
python modules/experiments/scripts/exp_manager.py new --name 20240322_baseline_v1

# 新建 SFT 实验（自动套用 sft 模板）
python modules/experiments/scripts/exp_manager.py new --name 20240322_llama3_lora_v1 --type sft

# 查看所有实验 / 按类型筛选
python modules/experiments/scripts/exp_manager.py list
python modules/experiments/scripts/exp_manager.py list --type sft

# 检查实验完整性
python modules/experiments/scripts/exp_manager.py check --name {name}

# 打包归档
python modules/experiments/scripts/exp_manager.py archive --name {name}
```

## 用户指令映射

| 用户说 | Claude 行为 |
|--------|------------|
| "新建实验 {名称}" | 询问实验类型，运行 exp_manager.py new |
| "新建 SFT 实验 {名称}" | 直接运行 `new --type sft` |
| "列出所有实验" | 运行 exp_manager.py list |
| "列出 SFT 实验" | 运行 `list --type sft` |
| "检查实验 {名称}" | 运行 exp_manager.py check |
| "帮我写实验记录" | 读取 log.md，按模板字段逐一引导填写 |
| "根据 config 生成训练脚本" | 读取 config.yaml，生成对应框架的训练代码 |
| "复盘这个实验" / "分析实验结果" | 见「实验复盘工作流」章节 |
| "帮我设计消融实验" / "ablation" | 见「消融实验设计工作流」章节 |

---

## 实验复盘工作流

### 触发词

- "复盘这个实验"
- "分析实验结果"
- "这次实验说明了什么"

### 执行步骤

```
1. 读实验目录的 log.md + results/ 中的主要数字（核心指标）
2. 定位项目的研究契约：读 workspace/ideas/contracts/{项目名}_contract.md
   → 若不存在，询问用户「这个实验对应哪条研究主张？」
3. 对契约中每条 Claim 判断支撑程度：
   - 完整支撑：实验结果直接验证，指标达到预期
   - 部分支撑：有结果但不完整（缺数据集/缺基线/缺消融）→ 说明具体缺什么
   - 无支撑  ：结果与 Claim 无关或结果不理想 → 建议下一步
4. 输出结构化复盘报告：
   a. 结果 vs. 预期对比表：
      | Claim | 预期 | 实际结果 | 支撑程度 |
      |-------|------|---------|---------|
   b. 弱点清单（最多 3 条，按优先级排序）
   c. 建议的下一个实验（针对最弱的 Claim）

   报告完成后给出验证门路由建议（三选一）：
   - 路由 A（全面支撑）：所有主 Claim 已验证
     → 「建议进入消融实验设计阶段」
   - 路由 B（部分支撑）：有 Claim 仍缺实验
     → 列出最小补充实验集（不重复已有实验）
     → 补充完成后重新复盘
   - 路由 C（结果不支撑）：指标未达预期或与 Claim 无关
     → 两个选项：修改 Claim 以匹配实际 / 修改方法重新实验
     → 更新 research_contract.md 的 Claims 表

   注意：单数据集正面结果不能断言通用性 Claim，
         至少需 2 个数据集后再声明跨场景有效。

5. 询问用户：「是否将关键发现追加到 findings log？」
   → 是：读取 workspace/experiments/{项目名}_findings.md（不存在则基于模板创建）
       追加新行到对应表格（研究发现 or 工程发现）
   → 否：跳过
6. 询问用户：「是否更新研究契约中的实验结果表？」
   → 是：更新 research_contract.md 的"当前实验结果"表格
```

### Findings Log 路径规范

每个项目一份：`workspace/experiments/{项目名}_findings.md`
模板参见：`modules/experiments/templates/findings_log.md`

写论文 Experiments 节时，可将 findings log 作为辅助上下文提供给 Claude。

---

## 消融实验设计工作流

### 触发词

- "帮我设计消融实验"
- "主实验做完了，消融怎么设计"
- "ablation study 怎么做"

### 前提

至少一个主实验已通过复盘（验证门路由 A 或路由 B 补充完成）。

### 执行步骤

```
1. 读 workspace/ideas/contracts/{项目名}_contract.md 的 Claims 表
   + 最近主实验的 log.md（获取模型结构和关键组件信息）
2. 从 Method 描述或 paper_plan.md 中识别方法的核心组件列表
3. 为每个组件设计消融变体，记录三个字段：
   - 变体名称：具体的改动（如"去掉 cross-attention 层"）
   - 测试目的：验证该组件对哪条 Claim 的贡献
   - 预期变化：若该组件重要，性能预计下降多少
4. 按优先级分类排序：
   - HIGH：去掉关键组件（component ablation）
   - MEDIUM：替换为更简单变体（variant ablation）
   - LOW：超参敏感性测试（只在资源充裕时跑）
5. 输出消融计划表，询问用户：
   - 「哪些可以跳过？」
   - 「GPU 资源限制是多少？」
6. 用户确认后，为每个消融运行 exp_manager.py new，
   config 文件基于主实验 config 修改单一变量（每次只改一个因素）
7. 所有消融完成后，将结果追加到 findings log 的"研究发现"表
```

### 消融计划输出格式

```
## 消融计划：{项目名}

| 优先级 | 变体名 | 改动内容 | 验证 Claim | 预期影响 | 状态 |
|-------|--------|---------|-----------|---------|------|
| HIGH  | w/o cross-attn | 去掉跨注意力模块 | C1 | Acc ↓ ~5% | 待运行 |
| HIGH  | replace-ffn | FFN 替换为线性层 | C1 | 速度↑，效果↓ | 待运行 |
| MEDIUM| variant-pool | 平均池化替代最大池化 | C2 | 轻微下降 | 待运行 |
| LOW   | lr-sensitivity | lr 从 1e-4 → 5e-5 | — | 收敛变慢 | 可选 |
```

> 消融实验遵循"单变量原则"：每次只改一个因素，不同时修改多个组件。
> 负面结果同样记录，负面结果本身也是对 Claim 的支撑（该组件确实重要）。
