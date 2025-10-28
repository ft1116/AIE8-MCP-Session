from fastmcp import Client

async def main():
    # Connect via stdio to a local script
    async with Client("server.py") as client:
        tools = await client.list_tools()
        print(f"Available tools: {[tool.name for tool in tools]}")
        
        print("\n=== Testing Metals.dev Tools ===")
        
        # Test 1: Get metals info
        print("\n1. Testing get_metals_info:")
        result = await client.call_tool("get_metals_info", {})
        print(f"Result: {result}")
        
        # Test 2: Get spot price for gold
        print("\n2. Testing get_spot_price (gold):")
        result = await client.call_tool("get_spot_price", {"metal": "gold"})
        print(f"Result: {result}")
        
        # Test 3: Convert metal values
        print("\n3. Testing convert_metal_value (1 gold to silver):")
        result = await client.call_tool("convert_metal_value", {
            "amount": 1.0, 
            "from_metal": "gold", 
            "to_metal": "silver"
        })
        print(f"Result: {result}")
        
        # Test 4: Get historical prices
        print("\n4. Testing get_historical_prices (gold, 7 days):")
        result = await client.call_tool("get_historical_prices", {
            "metal": "gold", 
            "days": 7
        })
        print(f"Result: {result}")
        
        # Test 5: Test error handling (invalid metal)
        print("\n5. Testing error handling (invalid metal):")
        result = await client.call_tool("convert_metal_value", {
            "amount": 1.0, 
            "from_metal": "copper", 
            "to_metal": "gold"
        })
        print(f"Result: {result}")
        
        print("\n=== Testing Original Tools ===")
        
        # Test original web search
        print("\n6. Testing web_search:")
        result = await client.call_tool("web_search", {"query": "What is the capital of France?"})
        print(f"Result: {result}")
        
        # Test dice rolling
        print("\n7. Testing roll_dice:")
        result = await client.call_tool("roll_dice", {"notation": "2d6", "num_rolls": 1})
        print(f"Result: {result}")

if __name__ == "__main__":
    import asyncio
    asyncio.run(main())