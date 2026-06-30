import asyncio
import os
from contextlib import asynccontextmanager
from fastapi import FastAPI, HTTPException
from fastapi.middleware.cors import CORSMiddleware
from pydantic import BaseModel
from dotenv import load_dotenv

# Load .env FIRST before any google-adk imports
load_dotenv()

from agents.orchestrator import orchestrator_agent
from google.adk.runners import InMemoryRunner

# ─────────────────────────────────────────────
# Singleton Runner — created ONCE at startup.
# Reusing one runner per server instance keeps
# quota usage low and avoids per-request overhead.
# ─────────────────────────────────────────────
_runner: InMemoryRunner = None

@asynccontextmanager
async def lifespan(app: FastAPI):
    global _runner
    api_key = os.getenv("GEMINI_API_KEY", "")
    if not api_key:
        print("[WARNING] GEMINI_API_KEY is not set in .env file!")
    _runner = InMemoryRunner(agent=orchestrator_agent)
    print("[OK] KrishiMind server started. Runner ready.")
    yield
    print("[--] KrishiMind server stopped.")


app = FastAPI(title="KrishiMind API", lifespan=lifespan)

app.add_middleware(
    CORSMiddleware,
    allow_origins=["*"],
    allow_methods=["*"],
    allow_headers=["*"],
)


class ChatRequest(BaseModel):
    message: str

class ChatResponse(BaseModel):
    reply: str


async def call_agent_with_retry(message: str, max_retries: int = 3) -> str:
    """
    Calls the ADK agent with exponential backoff on rate-limit errors.
    Free tier allows ~10 RPM. On 429, we wait and retry automatically
    instead of returning an error to the user.
    """
    for attempt in range(max_retries):
        try:
            session_id = f"ks_{abs(hash(message)) % 99999}"
            events = await _runner.run_debug(message, session_id=session_id, quiet=True)

            for event in reversed(events):
                # Try event.content.parts (newer ADK Event structure)
                content = getattr(event, "content", None)
                if content and hasattr(content, "parts"):
                    for part in content.parts:
                        t = getattr(part, "text", None)
                        if t and t.strip():
                            return t.strip()

                # Try model_response attribute (older ADK versions)
                mr = getattr(event, "model_response", None)
                if mr:
                    t = getattr(mr, "text", None)
                    if t and t.strip():
                        return t.strip()
                # Try direct .text attribute
                t = getattr(event, "text", None)
                if t and t.strip():
                    return t.strip()
                # Try .output.text
                out = getattr(event, "output", None)
                if out:
                    t = getattr(out, "text", None)
                    if t and t.strip():
                        return t.strip()
                    # output might itself be a string
                    if isinstance(out, str) and out.strip():
                        return out.strip()

            return "I processed your request but could not generate a response. Please try again."

        except Exception as e:
            err = str(e)
            if "429" in err or "RESOURCE_EXHAUSTED" in err:
                wait = 20 * (2 ** attempt)   # 20s → 40s → 80s
                print(f"[WAIT] Rate limit on attempt {attempt+1}. Sleeping {wait}s...")
                if attempt < max_retries - 1:
                    await asyncio.sleep(wait)
                    continue
                else:
                    # After all retries, return a graceful message instead of 500
                    return (
                        "KrishiMind is experiencing high traffic on the free tier right now. "
                        "Please wait about 1 minute and send your message again."
                    )
            # Any other error → bubble up
            print(f"[ERROR] {err}")
            raise


@app.post("/api/chat", response_model=ChatResponse)
async def chat(request: ChatRequest):
    if not os.getenv("GEMINI_API_KEY"):
        raise HTTPException(status_code=500, detail="GEMINI_API_KEY not set in .env file.")
    if _runner is None:
        raise HTTPException(status_code=500, detail="Server not ready yet.")

    reply = await call_agent_with_retry(request.message)
    return ChatResponse(reply=reply)


@app.get("/health")
async def health():
    return {
        "status": "ok",
        "api_key_set": bool(os.getenv("GEMINI_API_KEY")),
        "runner_ready": _runner is not None,
    }


@app.get("/")
async def root():
    return {"message": "KrishiMind API is running!"}
