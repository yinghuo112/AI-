from langchain.agents import create_agent
from langchain_experimental.tools.python.tool import PythonREPLTool
from langchain_core.prompts import PromptTemplate
# from langchain.prompts import PromptTemplate
from common import llm
# 定义工具
tools = [PythonREPLTool()]
tool_names = ["PythonREPLTool"]


# 创建提示词模板
prompt_template = PromptTemplate.from_template(template="""
尽你所能回答以下问题或执行用户的命令,你可以使用以下工具:{tool_names}
--
请按照一下格式进行思考:
'''
# 思考的过程
- 问题：你必须回答的输入问题
- 思考：你考虑因该怎么做
- 行动：要采取行动，应该是{tool_names}中的哪一个
- 行动输入：你要传递给工具的输入
- 观察：行动的结果
...(这个思考/行动/行动输入/观察你可以重复N次)
最终答案：对原始输入问题的最终答案
'''
--
注意: 
- PythonREPLTool工具的入参是python代码,不允许添加'''python 或 ''' py 等标记
要求:{input}
""")

# 创建智能体
agent = create_agent(
    model=llm,
    tools=tools,
    prompt=prompt_template
)



# 生成提示词
prompt = prompt_template.format(
    tool_names=", ".join(tool_names),
    input=r"""
要求
1. 向 C:\Users\Administrator\ai-agent-test\.temp 目录下写入一个新文件，名称是output.html.
2. 写一个企业的官网。
"""
)

print(prompt)

agent.invoke(prompt)
