将指定 idea 立项，自动更新状态并创建研究契约文件。

**执行步骤：**

1. 如果 $ARGUMENTS 不为空，直接运行：
   ```
   PYTHONIOENCODING=utf-8 /e/anaconda3/envs/agent-sci/python.exe modules/ideas/scripts/idea.py approve "$ARGUMENTS"
   ```

2. 如果 $ARGUMENTS 为空，先运行 `idea.py list` 展示当前所有 idea，
   然后询问用户：「要立项哪个 idea？」，获取名称后再运行 approve 命令。

3. 命令执行成功后，提示用户打开生成的研究契约文件，填写核心主张（C1/C2/C3）和目标投稿信息。

支持可选的自定义契约名称，例如：`/idea-approve attention_bias --contract-name 注意力偏差修正`
