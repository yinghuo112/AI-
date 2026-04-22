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

async def create_amap_mcp_client():
    amap_key = os.getenv("AMAP_KEY")
    if not amap_key:
        raise ValueError("AMAP_KEY environment variable is not set")
    mcp_config = {
        "amap": {
            "url": f"https://mcp.amap.com/sse?key={amap_key}",
            "transport": "sse"
        }
    }
    client = MultiServerMCPClient(mcp_config)
    tools = await client.get_tools()
    print(f"Successfully retrieved {len(tools)} tools from Gaode MCP")
    return client, tools

async def create_and_run_agent():
    client, tools = await create_amap_mcp_client()
    
    if not tools:
        print("No tools retrieved from MCP client")
        return None
    
    # Define prompt template in English to avoid encoding issues
    prompt_template = PromptTemplate.from_template(
        "You are an assistant that can call Gaode MCP tools.\n\nQuestion: {input}"
    )
    
    # Create prompt - asking for Beijing South Station coordinates
    formatted_prompt = prompt_template.format(input="What is the latitude and longitude of Beijing South Station?")
    print(f"Prompt: {formatted_prompt}")
    
    # Create agent
    agent = create_agent(
        model=llm,
        tools=tools,
    )
    
    # Execute agent using stream method
    print("Executing agent...")
    final_state = None
    initial_state = {"messages": [{"role": "user", "content": formatted_prompt}]}
    
    # Process the agent's response stream
    async for chunk in agent.astream(initial_state, stream_mode="updates"):
        # Print chunk for debugging (without emojis to avoid encoding issues)
        if "model" in chunk:
            # Extract and print meaningful information from the chunk
            messages = chunk["model"].get("messages", [])
            for msg in messages:
                if hasattr(msg, 'content') and msg.content:
                    # Print first 100 chars of content to avoid too much output
                    content_preview = msg.content[:100] + ("..." if len(msg.content) > 100 else "")
                    print(f"Model response: {content_preview}")
                if hasattr(msg, 'tool_calls') and msg.tool_calls:
                    for tool_call in msg.tool_calls:
                        print(f"Tool call: {tool_call.get('name', 'Unknown')} with args: {tool_call.get('args', {})}")
        elif "tools" in chunk:
            print(f"Tools result: {chunk['tools']}")
        elif "__end__" in chunk:
            print("Agent execution completed")
    
    print("Final state received")
    return final_state

if __name__ == "__main__":
    asyncio.run(create_and_run_agent())