from langchain_core.tools import tool
from pydantic import BaseModel, Field

from common import chatPromptTemplate, llm

class AddArgs(BaseModel):
    a: int = Field(..., description="第一个数字")
    b: int = Field(..., description="第二个数字")

@tool(
    description="add two numbers",
    args_schema=AddArgs,
)
def add(a, b):
    """add two numbers"""
    return a + b

# add_tools = Tool.from_function(
#     func=add,
#     name="add",
#     description="这是一个加法工具，输入两个数字，返回它们的和。"
# )

tools_dict = {
    "add": add
}


llm_with_tools = llm.bind_tools([add])

chain = chatPromptTemplate | llm_with_tools

resp = chain.invoke(input = {"role":"计算","domain":"数学","question":"使用工具计算1+1=？"})

print(resp)

# 遍历工具
for tools_calls in resp.tool_calls:
    print(tools_calls)
    
    args = tools_calls["args"]
    print(args)
    
    func_name = tools_calls["name"]
    print(func_name)

    tool_func = tools_dict[func_name] 
    
    tool_content = tool_func.invoke(args)
    print(tool_content)