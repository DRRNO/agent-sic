# Abstract 写作模板

> 适用：Claude 辅助起草或优化论文摘要。
> 使用方式：用户提供方法概述 + 实验结果 → Claude 按模板填充 → 反复润色。

---

## 5 句式框架（方法论文）

```
[句1 — 背景/动机]
{领域} has {achieved/emerged as/become} {重要性},
but {核心挑战/现有局限} remains {challenging/unsolved/underexplored}.

[句2 — 问题]
Existing {approaches/methods/systems} {suffer from/are limited by/fail to}
{具体不足}, particularly when {场景/条件}.

[句3 — 方法]
In this paper, we propose/present/introduce {方法名},
a {类型} that {核心机制/关键设计}.

[句4 — 实验]
Extensive experiments on {数据集列表} demonstrate that {方法名}
{achieves/outperforms} {基线} by {X}% on {指标},
establishing new state-of-the-art {on/across} {任务}.

[句5 — 意义]
Our findings/results suggest that {更广泛的意义/未来方向}.
```

---

## 填写示例（RAG 方向）

**用户输入**：
> 方法：提出 AdaptiveRAG，根据查询复杂度自适应选择检索策略
> 结果：在 NQ 数据集上 EM +3.2%，在 TriviaQA 上 +2.1%
> 对比基线：标准 RAG

**填充结果**：

> Retrieval-Augmented Generation (RAG) has emerged as a powerful paradigm for knowledge-intensive NLP tasks, but naively retrieving a fixed number of passages regardless of query complexity leads to suboptimal performance. Existing RAG methods fail to adapt their retrieval strategy to the varying information needs of different queries, causing unnecessary overhead for simple questions and insufficient context for complex ones. In this paper, we propose **AdaptiveRAG**, a query-adaptive framework that dynamically selects the retrieval depth based on estimated query complexity. Experiments on Natural Questions and TriviaQA demonstrate that AdaptiveRAG achieves improvements of 3.2% and 2.1% EM over standard RAG, respectively, while reducing average retrieval latency by 40%. Our results suggest that adaptive retrieval is a critical yet underexplored dimension of RAG system design.

---

## 常见变体

### 综述论文 Abstract
```
[句1] 领域概述 + 快速发展
[句2] 综述范围（"In this survey, we provide a comprehensive review of..."）
[句3] 组织方式（分类体系）
[句4] 覆盖文献数量 + 时间跨度
[句5] 开放问题 + 未来方向
```

### 系统论文 Abstract
```
[句1] 应用场景 + 需求
[句2] 现有系统的不足
[句3] 系统设计目标 + 核心架构
[句4] 规模 / 吞吐量 / 延迟等系统指标
[句5] 开源 / 部署情况
```

---

## 常用强动词

| 描述动作 | 推荐词汇 |
|---------|---------|
| 提出方法 | propose, present, introduce, develop, design |
| 解决问题 | address, tackle, mitigate, alleviate |
| 实验验证 | demonstrate, show, establish, validate |
| 超越基线 | outperform, surpass, achieve, improve over |
| 分析发现 | reveal, uncover, identify, characterize |

---

## 质量自查

写完 Abstract 后检查：

- [ ] 是否包含方法名（不要只写 "our method"）
- [ ] 是否有具体数字（百分比、数据集名称）
- [ ] 是否控制在 150–250 词
- [ ] 是否避免了 "various / several / some / many" 等模糊词
- [ ] 是否独立可读（不依赖正文就能理解）
- [ ] 是否说明了为什么比现有方法好（不只是"更好"）
