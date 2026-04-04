# SFT 实验记录：{实验名称}

> **实验ID**：`YYYYMMDD_{name}_{version}`
> **创建时间**：YYYY-MM-DD
> **实验类型**：SFT 监督微调
> **状态**：`进行中` / `已完成` / `已废弃`

---

## 实验目标

<!-- 本次微调要验证的核心假设，例如：
     - 验证 LoRA rank=16 在数据集 X 上是否优于 rank=8
     - 验证指令格式 A 是否比格式 B 带来更好的泛化
-->


---

## 模型配置

| 项目 | 内容 |
|------|------|
| 基础模型 | |
| 模型参数量 | |
| 微调方式 | `LoRA` / `QLoRA` / `全量微调` |
| torch dtype | `bfloat16` / `float16` / `float32` |
| 量化 | `4-bit` / `8-bit` / `无` |

### LoRA 配置（非 LoRA 可删除此节）

| 参数 | 值 | 说明 |
|------|-----|------|
| rank (r) | | 越大参数越多，表达力越强 |
| lora_alpha | | 缩放系数，通常 = 2r |
| lora_dropout | | |
| target_modules | | 目标层列表 |
| 可训练参数量 | | 填写百分比，如 0.8% |

---

## 数据集配置

| 项目 | 内容 |
|------|------|
| 数据集名称 | |
| 数据集来源 | HuggingFace / 自建 / 其他 |
| 训练集大小 | 条 |
| 验证集大小 | 条 |
| 数据格式 | `alpaca` / `sharegpt` / `custom` |
| max_length | tokens |
| train_on_prompt | `true` / `false` |

### 数据样例

```json
{
  "instruction": "",
  "input": "",
  "output": ""
}
```

---

## 训练超参

| 超参 | 值 |
|------|----|
| num_train_epochs | |
| per_device_train_batch_size | |
| gradient_accumulation_steps | |
| 等效全局 batch_size | |
| learning_rate | |
| lr_scheduler_type | |
| warmup_ratio | |
| optim | |
| weight_decay | |
| max_grad_norm | |
| bf16 / fp16 | |
| flash_attention_2 | |

---

## 实验环境

| 项目 | 内容 |
|------|------|
| GPU 型号 | |
| GPU 数量 | |
| 单卡显存 | GB |
| 训练框架 | transformers / trl / LLaMA-Factory / ... |
| transformers 版本 | |
| peft 版本 | |
| trl 版本 | |
| CUDA 版本 | |

---

## 运行命令

```bash
# 完整可复现的运行命令（填写实际命令）
python train.py \
  --config workspace/experiments/{exp_name}/config.yaml

# 或使用 LLaMA-Factory：
# llamafactory-cli train workspace/experiments/{exp_name}/config.yaml

# 或使用 torchrun 多卡：
# torchrun --nproc_per_node=2 train.py --config ...
```

---

## 训练过程

### 显存使用

| 阶段 | 显存占用 |
|------|---------|
| 模型加载后 | GB |
| 训练峰值 | GB |

### Loss 曲线

> 训练曲线图：`figures/training_curve.pdf`

| Epoch | Train Loss | Val Loss | 备注 |
|-------|-----------|---------|------|
| 1 | | | |
| 2 | | | |
| 3 | | | |

### 训练异常记录

<!-- 梯度爆炸、loss 不收敛、OOM 等问题及处理方式 -->


---

## 评估结果

### 损失指标

| 指标 | 值 |
|------|----|
| 最终 Train Loss | |
| 最终 Val Loss | |
| Perplexity（验证集）| |

### Benchmark 结果（如有）

| Benchmark | 基础模型 | 微调后 | 变化 |
|-----------|---------|--------|------|
| | | | |

### 生成质量（定性评估）

**好的案例：**
```
输入：
输出：
```

**差的案例：**
```
输入：
输出（问题描述）：
```

---

## 与 Baseline 对比

| 配置 | Train Loss | Val Loss | 备注 |
|------|-----------|---------|------|
| Baseline | | | |
| 本实验 | | | |

---

## 现象与分析

<!--
- 训练中观察到了什么异常？
- 结果符合预期吗？为什么？
- 哪些超参对结果影响最大？
-->


---

## 结论

<!--
- 本实验验证了什么
- 否定了什么假设
- 下一步应该调整哪些参数 / 尝试哪些方向
-->


---

## 下一步实验

- [ ]
- [ ]

---

## 变更日志

| 时间 | 变更内容 |
|------|---------|
| YYYY-MM-DD | 初始创建 |
