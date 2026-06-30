import asyncio
import os
from dotenv import load_dotenv

load_dotenv()

from agents.orchestrator import orchestrator_agent
from google.adk.runners import InMemoryRunner

async def main():
    runner = InMemoryRunner(agent=orchestrator_agent)
    events = await runner.run_debug("My soil has low nitrogen, and I live in Indore. What should I do?", quiet=True)
    
    print("Number of events:", len(events))
    for i, event in enumerate(events):
        print(f"--- Event {i} ---")
        print(type(event))
        print(event)
        
        # Try finding text
        try:
            mr = getattr(event, "model_response", None)
            if mr:
                print("mr.text:", getattr(mr, "text", None))
                
            out = getattr(event, "output", None)
            if out:
                print("out:", out)
                print("out.text:", getattr(out, "text", None))
                if isinstance(out, dict):
                    print("out dict:", out)
        except Exception as e:
            print("Error parsing event:", e)

if __name__ == "__main__":
    asyncio.run(main())
