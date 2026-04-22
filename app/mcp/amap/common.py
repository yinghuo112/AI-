from langchain_openai import ChatOpenAI
from langchain_core.prompts import ChatMessagePromptTemplate, ChatPromptTemplate
# ========== TOOls ==========
from pydantic import SecretStr,BaseModel, Field
from langchain_core.tools import tool
llm = ChatOpenAI(
    model="qwen3.6-plus",
    base_url="https://dashscope.aliyuncs.com/compatible-mode/v1",
    api_key=SecretStr("sk-5b1a89ba3cc249f380299a5deda7b0dd"),
    streaming=True,    
)

system_message_template = ChatMessagePromptTemplate.from_template(
    template="你是一位{role}专家，擅长回答{domain}领域的问题。",
    role="system",
)
 
human_message_template = ChatMessagePromptTemplate.from_template(
    template="用户问题:{question}",
    role="user",
)
# 创建提示词模板
chatPromptTemplate = ChatPromptTemplate.from_messages([
    system_message_template,
    human_message_template,   
])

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

create_calc_tools = create_clac_tools()
