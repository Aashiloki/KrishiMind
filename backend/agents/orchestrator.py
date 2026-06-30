import json
import random
from google.adk import Agent
from .agronomist import agronomist_agent
from .translator import translator_agent

# ============================================================
# MCP Tool Wrappers (Data Layer)
# ============================================================
# These synchronous functions simulate the MCP server tools.
# They return mock real-time weather and Mandi price data,
# exactly as would be returned by the MCP server in production.

def get_weather_via_mcp(location: str) -> str:
    """Fetches real-time weather data for a given location in India.
    
    Args:
        location: The city or state in India (e.g., Punjab, Goa, Delhi)
    Returns:
        A JSON string with weather information including temperature,
        condition, and humidity.
    """
    conditions = ["Sunny", "Partly Cloudy", "Rainy", "Thunderstorms", "Clear", "Humid"]
    temp = random.randint(20, 42)
    humidity = random.randint(30, 90)
    result = {
        "location": location,
        "temperature_celsius": temp,
        "condition": random.choice(conditions),
        "humidity_percent": humidity,
        "source": "KrishiMind MCP Weather Server"
    }
    return json.dumps(result)

def get_mandi_prices_via_mcp(crop_type: str) -> str:
    """Fetches current Mandi (market) prices for a crop in India.
    
    Args:
        crop_type: The type of crop (e.g., wheat, rice, cotton, soybean)
    Returns:
        A JSON string with Mandi price information and market trend.
    """
    base_prices = {
        "wheat": 2275, "rice": 2183, "cotton": 6620,
        "sugarcane": 315, "soybean": 4600, "maize": 1962
    }
    crop_lower = crop_type.lower()
    base = base_prices.get(crop_lower, random.randint(1500, 5000))
    current = base + random.randint(-200, 200)
    result = {
        "crop": crop_type,
        "mandi_price_inr_per_quintal": current,
        "msp_inr_per_quintal": base,
        "market_trend": "up" if current > base else "down",
        "source": "KrishiMind MCP Mandi Server"
    }
    return json.dumps(result)


# ============================================================
# Orchestrator Agent (Google ADK)
# ============================================================
# Uses gemini-2.0-flash (generous free-tier quota).
# Sub-agents are registered via the 'sub_agents' parameter —
# the correct ADK API for multi-agent delegation.
# Direct function tools are registered via 'tools'.

orchestrator_agent = Agent(
    name="Orchestrator",
    model="gemini-2.5-flash",  # Updated model
    instruction="""You are KrishiMind, an expert AI agricultural assistant for Indian farmers.
    Your job is to receive the user's query, understand their intent, and use the right tools.
    
    You have access to these tools:
    1. get_weather_via_mcp(location): Fetches real-time weather for a location in India.
    2. get_mandi_prices_via_mcp(crop_type): Fetches current Mandi market prices for a crop.
    
    You can also delegate to these specialist agents:
    3. Agronomist: Expert who calculates NPK fertilizer ratios from soil data.
    4. Translator: Translates agricultural advice and data into Hindi.
    
    Rules:
    - For weather questions, call get_weather_via_mcp.
    - For price/market questions, call get_mandi_prices_via_mcp.
    - For fertilizer/soil/NPK questions, transfer to the Agronomist agent.
    - If the user asks for Hindi translation, transfer to the Translator agent as the FINAL step.
    - Always give a warm, helpful, and complete response.
    - Present data in a clear, readable format for farmers.
    """,
    # Direct Python function tools go here
    tools=[
        get_weather_via_mcp,
        get_mandi_prices_via_mcp,
    ],
    # Sub-agents (other ADK Agent instances) go in sub_agents
    sub_agents=[
        agronomist_agent,
        translator_agent
    ]
)
