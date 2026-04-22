from langchain.agents import create_agent
from langchain_experimental.tools.python.tool import PythonREPLTool
from langchain_core.messages import HumanMessage
from common import llm
from pathlib import Path




# 1. 读取系统提示（不含任何变量）、
script_dir = Path(__file__).parent
file_path = script_dir / "../system_prompt.md"

try:
    with open(file_path, "r", encoding="utf-8") as f:
        data1 = f.read()
except FileNotFoundError:
    print(f"错误：文件 '{file_path}' 不存在")
    exit(1)
except UnicodeDecodeError:
    print("编码错误，请尝试其他编码（如 gbk）")
    exit(1)
except Exception as e:
    print(f"读取失败：{e}")
    exit(1)


# 1. 工具
tools = [PythonREPLTool()]

# 2. 系统提示（不含任何变量）
system_prompt = data1

# 3. 创建 Agent
agent = create_agent(
    model=llm,
    tools=tools,
    system_prompt=system_prompt
)

# 4. 用户具体任务（直接作为消息内容）
user_request = r"""
要求：
1. 向 C:\Users\Administrator\ai-agent-test\.temp 目录下写入一个新文件，名称是 output.html。
2. 写一个强手棋的游戏，能玩的。
3. 写入 output.html 文件时，如果重名了就在文件名后加上数字，例如 output_1.html、output_2.html 等，直到不重名为止。
"""

# 5. 执行（新版推荐用 messages 传递用户输入）
result = agent.invoke({"messages": [HumanMessage(content=user_request)]})

# 6. 提取最终答案
messages = result["messages"]
final_answer = messages[-1].content
print(final_answer)