from dotenv import load_dotenv
from mcp.server.fastmcp import FastMCP
from tavily import TavilyClient
import os
from dice_roller import DiceRoller
from metal_converter import MetalsDevAPI

load_dotenv()

mcp = FastMCP("mcp-server")
client = TavilyClient(os.getenv("TAVILY_API_KEY"))
metals_api = MetalsDevAPI(os.getenv("METALS_API_KEY"))

@mcp.tool()
def web_search(query: str) -> str:
    """Search the web for information about the given query"""
    search_results = client.get_search_context(query=query)
    return search_results

@mcp.tool()
def roll_dice(notation: str, num_rolls: int = 1) -> str:
    """Roll the dice with the given notation"""
    roller = DiceRoller(notation, num_rolls)
    return str(roller)

"""
Add your own tool here, and then use it through Cursor!
"""
@mcp.tool()
def convert_metal_value(amount: float, from_metal: str, to_metal: str) -> str:
    """Convert value between different precious metals (gold, silver, platinum, palladium, rhodium)"""
    result = metals_api.convert_metal_value(amount, from_metal, to_metal)
    
    if result.get("success"):
        return result["formatted_result"]
    else:
        return f"Error: {result.get('error', 'Unknown error occurred')}"

@mcp.tool()
def get_spot_price(metal: str) -> str:
    """Get current spot price for a specific precious metal"""
    result = metals_api.get_spot_price(metal)
    
    if result.get("success"):
        return f"{metal.title()}: ${result['price']:.2f} {result['currency']} per {result['unit']}"
    else:
        return f"Error: {result.get('error', 'Unknown error occurred')}"

@mcp.tool()
def get_historical_prices(metal: str, days: int = 7) -> str:
    """Get historical price data for a precious metal"""
    result = metals_api.get_historical_prices(metal, days)
    
    if result.get("success"):
        data = result.get("data", [])
        response = f"Retrieved {len(data)} data points for {metal.title()}:\n"
        for point in data[:5]:
            response += f"  • {point['date']}: ${point['price']:.2f}\n"
        return response
    else:
        return f"Error: {result.get('error', 'Unknown error occurred')}"

@mcp.tool()
def get_metals_info() -> str:
    """Get information about supported precious metals"""
    result = metals_api.get_current_prices()
    
    if result.get("success"):
        prices = result["prices"]
        response = "Current precious metals prices:\n"
        for metal, price in prices.items():
            response += f"  • {metal.title()}: ${price:,.2f} per ounce\n"
        return response
    else:
        return f"Error: {result.get('error', 'Unknown error occurred')}"

if __name__ == "__main__":
    mcp.run(transport="stdio")