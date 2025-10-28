"""
LangGraph with True MCP Integration using StateGraph
Follows the official langchain-mcp-adapters pattern
"""

import asyncio
from langchain_mcp_adapters.client import MultiServerMCPClient
from langgraph.graph import StateGraph, MessagesState, START
from langgraph.prebuilt import ToolNode, tools_condition
from langchain_openai import ChatOpenAI
import os
from dotenv import load_dotenv

load_dotenv()


async def main():
    """Main async function following official pattern"""
    print("=" * 70)
    print("LangGraph StateGraph with MCP Integration")
    print("=" * 70)
    print()
    
    try:
        # Check for OpenAI API key
        if not os.getenv("OPENAI_API_KEY"):
            print("⚠️  No OPENAI_API_KEY found in .env")
            print("Please add your OpenAI API key to use the LLM")
            print()
        
        # Initialize chat model
        print("1. Initializing chat model...")
        # Check for OpenAI API key
        if not os.getenv("OPENAI_API_KEY"):
            print("   ⚠️  No OPENAI_API_KEY found - will only use direct tool calls")
            model = None
        else:
            model = ChatOpenAI(model="gpt-4")
            print("   ✅ Chat model initialized")
        print()
        
        # Create MCP client with stdio transport
        print("2. Creating MCP client...")
        # Pass environment variables to the MCP server process
        env = os.environ.copy()
        client = MultiServerMCPClient(
            {
                "metals_server": {
                    "command": "uv",
                    "args": ["run", "python", "server.py"],
                    "transport": "stdio",
                    "env": env
                }
            }
        )
        print("   ✅ MCP client created")
        print()
        
        # Get tools
        print("3. Fetching MCP tools...")
        tools = await client.get_tools()
        print(f"   Found {len(tools)} tools:")
        for tool in tools:
            print(f"   • {tool.name}")
        print()
        
        if model:
            # Define the call model node
            def call_model(state: MessagesState):
                response = model.bind_tools(tools).invoke(state["messages"])
                return {"messages": response}
            
            # Build the graph
            print("4. Building StateGraph...")
            builder = StateGraph(MessagesState)
            builder.add_node("call_model", call_model)
            builder.add_node("tools", ToolNode(tools))
            builder.add_edge(START, "call_model")
            builder.add_conditional_edges("call_model", tools_condition)
            builder.add_edge("tools", "call_model")
            graph = builder.compile()
            print("   ✅ Graph compiled")
            print()
        else:
            graph = None
            print("4. No graph needed (no LLM available)")
            print()
        
        # Test queries
        print("5. Testing queries...")
        print("=" * 70)
        print()
        
        test_queries = [
            "Convert 2 ounces of gold to silver",
            "What is the current price of platinum?",
            "Roll 3d6 dice for me",
            "Search for information about silver market trends"
        ]
        
        for query in test_queries:
            print(f"Query: {query}")
            print("-" * 70)
            
            try:
                if graph:
                    response = await graph.ainvoke({"messages": query})
                    
                    # Debug: show all messages
                    print(f"Total messages: {len(response['messages'])}")
                    for i, msg in enumerate(response['messages'][-3:], 1):
                        print(f"  Message {i}: {type(msg).__name__}")
                        if hasattr(msg, 'tool_calls'):
                            print(f"    Tool calls: {msg.tool_calls}")
                        if hasattr(msg, 'content'):
                            content = str(msg.content)[:200]
                            print(f"    Content: {content}...")
                    
                    final_message = response["messages"][-1]
                    
                    if hasattr(final_message, 'content'):
                        print(f"Response: {final_message.content}")
                    else:
                        print(f"Response: {final_message}")
                else:
                    # Direct tool call for demonstration
                    print("Direct tool call (no LLM available):")
                    # Call a simple tool directly
                    if "convert" in query.lower() and "gold" in query.lower() and "silver" in query.lower():
                        tool = next(t for t in tools if t.name == "convert_metal_value")
                        result = await tool.ainvoke({"amount": 2.0, "from_metal": "gold", "to_metal": "silver"})
                        print(f"Tool Result: {result}")
                    else:
                        print("(Use OpenAI API key for full LLM functionality)")
                print()
            except Exception as e:
                print(f"Error: {e}")
                import traceback
                traceback.print_exc()
                print()
        
        print("=" * 70)
        print("✅ MCP Integration Complete!")
        print("=" * 70)
        
    except Exception as e:
        print(f"Error: {e}")
        import traceback
        traceback.print_exc()


if __name__ == "__main__":
    asyncio.run(main())

