import asyncio
import json
import logging
import random
from mcp.server import Server
from mcp.server.stdio import stdio_server
from mcp.types import Tool, TextContent, CallToolResult

# Configure logging
logging.basicConfig(level=logging.INFO)
logger = logging.getLogger("mcp_krishimind")

app = Server("krishimind-mcp-server")

@app.list_tools()
async def list_tools() -> list[Tool]:
    """List available tools for the MCP server."""
    return [
        Tool(
            name="get_weather",
            description="Get the mock real-time weather for a specific location in India.",
            inputSchema={
                "type": "object",
                "properties": {
                    "location": {
                        "type": "string",
                        "description": "The city or state in India (e.g., Punjab, Maharashtra, Delhi)"
                    }
                },
                "required": ["location"]
            }
        ),
        Tool(
            name="get_mandi_prices",
            description="Get the mock real-time Mandi (market) prices for a specific crop.",
            inputSchema={
                "type": "object",
                "properties": {
                    "crop_type": {
                        "type": "string",
                        "description": "The type of crop (e.g., wheat, rice, cotton)"
                    }
                },
                "required": ["crop_type"]
            }
        )
    ]

@app.call_tool()
async def call_tool(name: str, arguments: dict) -> list[TextContent]:
    """Handle tool execution requests."""
    logger.info(f"Calling tool: {name} with args: {arguments}")
    
    if name == "get_weather":
        location = arguments.get("location", "Unknown")
        # Mock weather data
        conditions = ["Sunny", "Partly Cloudy", "Rainy", "Thunderstorms", "Clear"]
        temp = random.randint(20, 42)
        humidity = random.randint(30, 90)
        
        result = {
            "location": location,
            "temperature_celsius": temp,
            "condition": random.choice(conditions),
            "humidity_percent": humidity
        }
        return [TextContent(type="text", text=json.dumps(result))]
        
    elif name == "get_mandi_prices":
        crop_type = arguments.get("crop_type", "Unknown")
        # Mock Mandi prices (in INR per Quintal)
        base_prices = {
            "wheat": 2275,
            "rice": 2183,
            "cotton": 6620,
            "sugarcane": 315,
            "soybean": 4600
        }
        
        crop_lower = crop_type.lower()
        base_price = base_prices.get(crop_lower, random.randint(1500, 5000))
        # Add some random fluctuation
        current_price = base_price + random.randint(-200, 200)
        
        result = {
            "crop": crop_type,
            "mandi_price_inr_per_quintal": current_price,
            "market_trend": "up" if current_price > base_price else "down"
        }
        return [TextContent(type="text", text=json.dumps(result))]
        
    else:
        raise ValueError(f"Unknown tool: {name}")

async def main():
    """Run the MCP server."""
    logger.info("Starting KrishiMind MCP Server...")
    # Initialize stdio server for MCP communication
    async with stdio_server() as (read_stream, write_stream):
        await app.run(read_stream, write_stream, app.create_initialization_options())

if __name__ == "__main__":
    asyncio.run(main())
