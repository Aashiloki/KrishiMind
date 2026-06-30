import asyncio
import os
from dotenv import load_dotenv
load_dotenv()

async def test():
    try:
        from agents.orchestrator import orchestrator_agent
        from google.adk.runners import InMemoryRunner
        
        print("API Key loaded:", bool(os.getenv("GEMINI_API_KEY")))
        print("Creating runner...")
        runner = InMemoryRunner(agent=orchestrator_agent)
        
        print("Running debug...")
        events = await runner.run_debug("What is the weather in Punjab?", quiet=True)
        
        print(f"Got {len(events)} events")
        for i, event in enumerate(events):
            print(f"Event {i}: {type(event).__name__}")
            if hasattr(event, 'model_response') and getattr(event.model_response, 'text', None):
                print(f"  model_response.text: {event.model_response.text[:200]}")
            if hasattr(event, 'text') and event.text:
                print(f"  text: {event.text[:200]}")
            if hasattr(event, 'output') and hasattr(event.output, 'text') and event.output.text:
                print(f"  output.text: {event.output.text[:200]}")
    except Exception as e:
        print(f"ERROR: {type(e).__name__}: {e}")
        import traceback
        traceback.print_exc()

asyncio.run(test())
