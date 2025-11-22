import asyncio
from langchain_mcp_adapters.client import MultiServerMCPClient
from dotenv import load_dotenv
from langchain_openai import ChatOpenAI
from langchain_core.messages import ToolMessage
import json
from langchain_google_genai import ChatGoogleGenerativeAI
load_dotenv()

SERVERS = {
    "math": {
        "transport": "stdio",
        "command": r"C:/Users/prana/AppData/Roaming/Python/Python311/Scripts/uv.exe",
        "args": [
            "run",
            "fastmcp",
            "run",
            r"C:/Users/prana/Desktop/VS_CODE/mcp-clients/main.py"
        ]
    },
    "expense": {
        "transport": "streamable_http",  # if this fails, try "sse"
        "url": "https://splendid-gold-dingo.fastmcp.app/mcp"
    },
    "manim-server": {
            "command": "C:\\Users\\prana\\AppData\\Local\\Programs\\python\\Python313\\python.exe",
            "args": [
                r"C:\Users\prana\Desktop\manim-mcp-server\src\manim_server.py"
            ],
            "env": {
                "MANIM_EXECUTABLE": r"C:\Users\prana\AppData\Local\Programs\Python\Python313\Scripts\manim.exe"
            }
            }

}


async def main():
    client = MultiServerMCPClient(SERVERS)
    tools = await client.get_tools()
    #print(tools)

    named_tools = {tool.name: tool for tool in tools}
    #print(named_tools)
    llm = ChatGoogleGenerativeAI(model="gemini-2.5-flash", temperature=0)
    llm_with_tools = llm.bind_tools(tools)
    prompt = "Draw a rectangle  manim ttool"
   
    response = await llm_with_tools.ainvoke(prompt)
   
    if not getattr(response, "tool_calls", None):
        print("\nLLM Reply:", response.content)
        return

    tool_messages = []
    for tc in response.tool_calls:
        selected_tool = tc["name"]
        selected_tool_args = tc.get("args") or {}
        selected_tool_id = tc["id"]

        result = await named_tools[selected_tool].ainvoke(selected_tool_args)
        tool_messages.append(ToolMessage(tool_call_id=selected_tool_id, content=json.dumps(result)))
        

    final_response = await llm_with_tools.ainvoke([prompt, response, *tool_messages])
    print(f"Final response: {final_response.content}")
    

if __name__ == "__main__":
    asyncio.run(main())
