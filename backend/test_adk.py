import asyncio
import os
from google.adk import Agent
from google.adk.runners import InMemoryRunner

test_agent = Agent(name="Test", model="gemini-2.5-flash", instruction="Say hello")

async def test():
    os.environ["GEMINI_API_KEY"] = "mock_key"
    try:
        runner = InMemoryRunner(agent=test_agent)
        events = await runner.run_debug("Hi", quiet=True)
        # Find the final text response
        for event in events:
            # We assume event has text or model output
            print(event)
    except Exception as e:
        print(f"error: {e}")

if __name__ == "__main__":
    asyncio.run(test())
