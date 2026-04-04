创建一条新的科研 idea。

**执行步骤：**

1. 如果 $ARGUMENTS 不为空，直接运行：
   ```
   python modules/ideas/scripts/idea.py new --name "$ARGUMENTS"
   ```

2. 如果 $ARGUMENTS 为空，先问用户：「这个 idea 怎么命名？」，获取名称后再运行 new 命令。

3. 命令执行成功后，主动追问用户：「核心直觉是什么？用一两句话描述这个 idea 在解决什么问题。」

4. 根据用户回答，帮助填写 idea 文件中的「核心直觉」和「初步方案」字段（使用 Edit 工具写入文件）。

注意：使用 `PYTHONIOENCODING=utf-8` 环境变量运行，确保中文正确显示：
```
PYTHONIOENCODING=utf-8 /e/anaconda3/envs/agent-sci/python.exe modules/ideas/scripts/idea.py new --name "名称"
```
