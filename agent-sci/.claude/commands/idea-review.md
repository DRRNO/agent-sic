对"孵化中"的 idea 进行定期回顾，逐一做出决策，避免 idea 堆积成墓地。

**输入**：$ARGUMENTS 可为空（回顾全部孵化中 idea）

---

## 执行流程

### 第 0 步：获取待回顾列表

运行：
```
PYTHONIOENCODING=utf-8 /e/anaconda3/envs/agent-sci/python.exe modules/ideas/scripts/idea.py list --status 孵化中
```

若列表为空，回复：「所有 idea 都已完成决策，暂无待孵化的 idea。」并结束。

否则提示用户：「共有 N 个 idea 处于孵化中，我们来逐一回顾，对每个做一个决策。准备好了吗？」

---

### 第 1 步：逐一处理（每次只处理一个）

对列表中的每个 idea，按以下格式展示摘要：

```
─────────────────────────────────────────
📌 [idea 名称]
创建时间：YYYY-MM-DD  |  搁置：X 天
核心直觉：[从 idea 文件的"核心直觉"章节提取第一行]
─────────────────────────────────────────
```

然后询问：
「这个 idea 现在怎么处理？

  [R] 继续打磨 — 现在深化这个方案
  [A] 立项     — 创建研究契约，进入实验阶段
  [X] 放弃     — 记录原因后归档
  [S] 跳过     — 暂不处理，下次再看

请输入 R / A / X / S：」

根据用户选择执行：

- **[R] 继续打磨**：
  直接调用 `/idea-refine [名称]` 对该 idea 进行七维度深化。
  深化结束后询问是否继续回顾下一个。

- **[A] 立项**：
  运行：
  ```
  PYTHONIOENCODING=utf-8 /e/anaconda3/envs/agent-sci/python.exe modules/ideas/scripts/idea.py approve [名称]
  ```
  显示契约路径，然后继续下一个。

- **[X] 放弃**：
  先问：「放弃的原因是什么？（一句话，便于日后回顾）」
  等用户输入后运行：
  ```
  PYTHONIOENCODING=utf-8 /e/anaconda3/envs/agent-sci/python.exe modules/ideas/scripts/idea.py abandon [名称] --reason "[用户输入的原因]"
  ```
  确认后继续下一个。

- **[S] 跳过**：
  不做任何操作，继续下一个。

---

### 第 2 步：回顾完成汇总

全部 idea 处理完后输出汇总：

```
回顾完成！本次处理了 N 个 idea：
  ✅ 立项：X 个
  🔨 打磨中：X 个
  🗑️ 放弃：X 个
  ⏭️ 跳过：X 个
```

若有跳过的 idea，补充提示：「跳过的 X 个 idea 下次回顾时会继续出现。」

---

**注意**：回顾过程由用户主导，Claude 负责展示信息和执行操作。用户可以随时说「今天先到这里」终止回顾。
