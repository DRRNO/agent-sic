# 贡献指南

## 如何添加新功能模块

### Step 1：创建模块目录

```bash
mkdir -p modules/your-module/{scripts,templates}
```

### Step 2：编写模块 CLAUDE.md（必须）

`CLAUDE.md` 是模块的核心，告诉 Claude Code 这个模块的职责、
用法和行为规范。必须包含：

```markdown
# Module: {name} — {一句话描述}

## 模块职责
<!-- 这个模块解决什么问题 -->

## 使用方式
<!-- 用户如何触发，Claude 如何响应 -->

## 输出规范
<!-- 输出文件放哪里，格式是什么 -->
```

### Step 3：编写脚本（如有）

- 脚本放入 `modules/your-module/scripts/`
- 文件顶部必须有功能说明注释块（docstring）
- 必须支持 `--help` 参数
- 在模块 `CLAUDE.md` 的脚本列表中登记

### Step 4：编写模板（如有）

- 模板放入 `modules/your-module/templates/`
- 使用 `{占位符}` 标注需要替换的内容
- 保持 Markdown 格式规范

### Step 5：在 modules/README.md 中登记

在模块表格中添加一行，描述模块功能。

### Step 6：更新 docs/architecture.md

在目录结构图和版本规划中更新。

---

## 如何添加 LaTeX 会议模板

1. 从会议官网下载官方模板
2. 放入 `modules/writing/latex-templates/{会议名}/`
3. 在 `modules/writing/latex-templates/README.md` 更新模板状态表

---

## 代码规范

- Python 脚本：PEP 8，函数必须有 docstring
- Markdown 文件：标题层级不超过 3 级（###）
- 提交信息格式：`feat(module): 添加XXX` / `fix(module): 修复XXX`

---

## 提交流程

1. Fork 仓库
2. 创建功能分支：`git checkout -b feat/module-name`
3. 提交并推送
4. 发起 Pull Request，描述模块功能和用法
