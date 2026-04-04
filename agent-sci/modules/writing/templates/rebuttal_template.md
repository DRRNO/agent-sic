# 审稿回复模板（Rebuttal Template）

> 适用：论文被接收审稿意见后，撰写正式 Rebuttal。
> 使用方式：用户粘贴审稿意见 → Claude 逐条分析 + 填充本模板。

---

## 全文结构

```
[1] 开篇感谢段（1段）
[2] 全局声明（若所有审稿人共同提到某问题，在此统一回应）
[3] 逐审稿人回复（每位 Reviewer 一个块）
    ├── Reviewer #1
    │   ├── Weakness 1 / Question 1
    │   ├── Weakness 2 / Question 2
    │   └── ...
    ├── Reviewer #2
    └── ...
[4] 修改总结（列出所有已修改的地方，便于 Area Chair 确认）
```

---

## 开篇感谢段（模板）

```
We sincerely thank all reviewers for their thorough and constructive feedback.
We are encouraged that the reviewers found our work [认可点，如 "novel", "well-motivated",
"technically sound"]. Below, we address each concern point by point.
All references to changes in the paper are to the revised manuscript, with
modifications highlighted in blue.
```

---

## 逐条回复格式

每条意见按以下 4 步结构回复：

```markdown
**Reviewer #X, Weakness/Question Y: [意见标题（一句话）]**

> **[R#X]** "{引用原审稿意见的关键句}"

**Response:**
We [thank / appreciate / acknowledge] the reviewer for this [concern / question / suggestion].

[理解确认] We understand that the reviewer is concerned about [具体问题].

[实质回应] [用 1–3 段解释/反驳/补充实验。若有新实验，提供数据。]

[修改说明] We have [added / revised / clarified] [具体内容] in Section X (Lines Y–Z) of
the revised manuscript.
```

---

## 常用短语库

### 表示理解与感谢
```
We thank the reviewer for raising this important point.
We appreciate the reviewer's careful reading of our paper.
This is an insightful observation that we have addressed in the revision.
```

### 澄清误解
```
We apologize for the lack of clarity in the original paper.
We believe there may be a misunderstanding regarding [X].
To clarify: [解释]. We have made this clearer in Section X.
```

### 礼貌不同意
```
We respectfully disagree with this assessment.
While we understand the reviewer's concern, we believe [理由].
We note that [证据], which suggests [结论].
```

### 补充实验
```
To address this concern, we conducted additional experiments on [数据集/设置].
As shown in the newly added Table X, our method [结果].
These results further support our claim that [论点].
```

### 承诺修改
```
We have revised Section X to make this point clearer.
We have added [X] paragraphs / a new subsection on [主题] in [位置].
We will release the code/data upon acceptance.
```

---

## 完整示例

**场景**：审稿人认为与某基线的对比不公平

```markdown
**Reviewer #2, Weakness 3: Comparison with Baseline X may be unfair due to different
training data.**

> **[R#2]** "The proposed method uses additional training data from [Y], while
> Baseline X only uses [Z]. This makes the comparison unfair."

**Response:**
We thank the reviewer for this important concern. We acknowledge that the training
data setup merits more careful discussion.

To clarify: both our method and Baseline X use exactly the same training split of
[dataset]. The [Y] data mentioned in the paper refers only to [具体说明，例如预训练数据],
which Baseline X also uses (as stated in its original paper [引用]).

To further ensure a fair comparison, we have run an additional ablation that removes
[Y] from our training pipeline. As shown in the newly added Table 6, even without [Y],
our method outperforms Baseline X by [X]%, confirming that the improvement is not due
to data advantage.

We have revised Section 4.1 (Lines 312–325) to explicitly clarify the data setup for
all baselines.
```

---

## 修改总结（末尾可选）

```
## Summary of Changes

We list all major changes made to the revised manuscript:

1. **Section 4.1 (Lines 312–325):** Clarified training data setup for all baselines
   (addressing R2W3, R3W1).
2. **Table 6 (new):** Added ablation without external data (addressing R2W3).
3. **Section 3.2 (Lines 187–195):** Added complexity analysis of our algorithm
   (addressing R1W2).
4. **Appendix B (new):** Added detailed hyperparameter settings (addressing R1Q1, R3Q2).
```

---

## 注意事项

- **字数限制**：大多数会议 Rebuttal 限 500–700 词，提前确认
- **不要承诺无法完成的修改**（如"我们将重新训练所有实验"）
- **数字要准确**：所有补充实验数据需可复现
- **保持中立语气**：不要带情绪，即使审稿意见不合理
- **Area Chair 会读**：Rebuttal 不只是给审稿人看的，AC 需要理解全局
