from langchain_mcp_adapters.client import MultiServerMCPClient
from langchain.agents import create_agent
from langchain_core.prompts import PromptTemplate
import os
import asyncio
from app.bailian.common import llm

print("AMAP_KEY:", os.getenv("AMAP_KEY"))
print("VSCODE_PID:", os.getenv("VSCODE_PID"))  # VS Code 终端特有变量

async def create_amap_mcp_client():
    amap_key = os.getenv("AMAP_KEY")
    mcp_config = {
        "amp":{
             "url": f"https://mcp.amap.com/sse?key={amap_key}",
             "transport": "sse"
        }
    } 
    
    client = MultiServerMCPClient(mcp_config)
    print(client)   

    tools = await client.get_tools()
    print(tools)
    return client, tools
    
async def create_and_run_agent():
    client, tools = await create_amap_mcp_client()     
    
    agent = create_agent(
        model = llm,
        tools = tools,
    )
    
    prompt_template = PromptTemplate.from_template(
        "你是一个助手，可以调用高德MCP工具。\n\n问题：{input}？")
    prompt = prompt_template.format(input="现在的天气怎么样")
    
    print("Prompt:", prompt)
    resp = await agent.invoke(prompt)
    print("Agent Response:", resp)
    return resp

asyncio.run(create_and_run_agent())