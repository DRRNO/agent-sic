列出所有科研 idea，支持按状态筛选。

**执行步骤：**

- 如果 $ARGUMENTS 不为空（如"孵化中"、"已立项"、"已放弃"、"已完成"），运行：
  ```
  PYTHONIOENCODING=utf-8 /e/anaconda3/envs/agent-sci/python.exe modules/ideas/scripts/idea.py list --status "$ARGUMENTS"
  ```

- 如果 $ARGUMENTS 为空，运行：
  ```
  PYTHONIOENCODING=utf-8 /e/anaconda3/envs/agent-sci/python.exe modules/ideas/scripts/idea.py list
  ```

直接显示命令输出结果，无需额外解释。
