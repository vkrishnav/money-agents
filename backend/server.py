import os
import sys
from pathlib import Path

from fastapi import FastAPI
from fastapi.middleware.cors import CORSMiddleware
from dotenv import load_dotenv

load_dotenv()

# ── Observability bootstrap ────────────────────────────────────────────────
_OBS_PATH = os.getenv(
    "AGENT_OBS_PATH",
    str(Path(__file__).resolve().parents[2] / "agent-observability"),
)
if os.path.isdir(_OBS_PATH) and _OBS_PATH not in sys.path:
    sys.path.insert(0, _OBS_PATH)

try:
    from tracer import init as _obs_init  # type: ignore
    _obs_init("money-agents")
except ImportError:
    pass  # observability not installed — continue without it

from routers.money_flow import router as money_flow_router

app = FastAPI(title="Money Agents API", version="0.1.0")

app.add_middleware(
    CORSMiddleware,
    allow_origins=["http://localhost:3090", "http://127.0.0.1:3090"],
    allow_credentials=True,
    allow_methods=["*"],
    allow_headers=["*"],
)

app.include_router(money_flow_router)


@app.get("/health")
def health():
    return {"status": "ok"}
