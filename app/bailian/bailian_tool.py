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

def create_clac_tools():
    return [add]

tools_dict = {
    "add": add
}

calc_tools = create_clac_tools()
