from langchain_core.output_parsers import JsonOutputParser
from langchain.agents import create_agent
from common import create_calc_tools,llm,chatPromptTemplate
from pydantic import BaseModel, Field
from langchain.agents import create_tool_calling_agent



class Output(BaseModel):
    args:str = Field(description="工具的入参")
    result:str = Field(description="工具的返回结果")

parser = JsonOutputParser(pydantic_object=Output)
format_instructions = parser.get_format_instructions()
print(format_instructions)

calc_tools = create_calc_tools

# 智能体初始化
agent = create_agent(
    tools=calc_tools,
    model=llm,
)

prompt = chatPromptTemplate.format_messages(
    role="计算",    
    domain="使用工具进行数学",
    question=f"""
    请阅读以下问题，并返回一个严格的json对象，不要使用Markdown代码块包裹！
    请务必使用 add 工具来计算以下表达式，不要直接输出计算结果。你必须调用工具，否则答案无效。
    格式要求：{format_instructions}
    
    问题：
    100+1=？
    """
)


# resp = agent.invoke({
#     "messages":[
#         {"role":"user","content":"你好，1+1=？"}        
#     ]
# })

resp = agent.invoke({"messages":prompt})
final_content = resp["messages"][-1].content
print("原始输出:", final_content)

# 用 parser 解析
parsed = parser.parse(final_content)
print("解析结果:", parsed)