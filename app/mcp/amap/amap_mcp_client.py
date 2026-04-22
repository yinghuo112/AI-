import sys
import os
from dotenv import load_dotenv

# 添加项目根目录到Python路径
project_root = os.path.abspath(os.path.join(os.path.dirname(__file__), '../../..'))
sys.path.insert(0, project_root)

# 加载环境变量（从项目根目录）
load_dotenv(os.path.join(project_root, '.env'))

from langchain_mcp_adapters.client import MultiServerMCPClient
from langchain.agents import create_agent
from langchain_core.prompts import PromptTemplate
import asyncio
from app.bailian.common import llm

print("AMAP_KEY:", os.getenv("AMAP_KEY"))
print("VSCODE_PID:", os.getenv("VSCODE_PID"))  # VS Code 终端特有变量

async def create_amap_mcp_client():
    amap_key = os.getenv("AMAP_KEY")
    if not amap_key:
        raise ValueError("AMAP_KEY environment variable is not set")
    mcp_config = {
        "amap":{
             "url": f"https://mcp.amap.com/sse?key={amap_key}",
             "transport": "sse"
         }
    } 
    
    client = MultiServerMCPClient(mcp_config)
    print("Client created:", client)   

    tools = await client.get_tools()
    print("Tools retrieved:", len(tools) if tools else 0)
    return client, tools
    
async def create_and_run_agent():
    client, tools = await create_amap_mcp_client()     
    
    if not tools:
        print("No tools retrieved from MCP client")
        return None
    
    # 创建提示模板 - 确保正确处理中文
    prompt_template = PromptTemplate.from_template(
        "你是一个助手，可以调用高德MCP工具。\n\n问题：{input}")
    
    # 格式化提示
    formatted_prompt = prompt_template.format(input="现在的天气怎么样")
    print("Prompt:", formatted_prompt.encode('utf-8'))  # 显示字节以确认编码
    
    # 创建代理 - 使用正确的参数
    agent = create_agent(
        model=llm,
        tools=tools,
    )
    
    # 按照文档示例，使用stream方法来执行代理
    print("Executing agent...")
    final_state = None
    # 创建初始状态
    initial_state = {"messages": [{"role": "user", "content": formatted_prompt}]}
    
    # 使用stream方法获取结果
    async for chunk in agent.astream(initial_state, stream_mode="updates"):
        print("Chunk:", chunk)
        # 更新最终状态
        if "agent" in chunk:
            final_state = chunk["agent"]
        elif "tools" in chunk:
            final_state = chunk["tools"]
        elif "__end__" in chunk:
            print("Agent execution completed")
    
    print("Final State:", final_state)
    return final_state

if __name__ == "__main__":
    asyncio.run(create_and_run_agent())