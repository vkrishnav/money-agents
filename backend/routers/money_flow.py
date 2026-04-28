import asyncio
import json
from fastapi import APIRouter, WebSocket, WebSocketDisconnect
from pydantic import BaseModel

from agents.coordinator import CoordinatorAgent

router = APIRouter(prefix="/api/flow", tags=["money-flow"])
coordinator = CoordinatorAgent()


class QuestionPayload(BaseModel):
    question: str


@router.get("/snapshot")
async def snapshot():
    """Current state of all domain agents + coordinator summary."""
    domain_reports = await coordinator.fetch_data()
    global_report = await coordinator.analyze()
    return {
        "domains": domain_reports,
        "global": global_report.to_dict(),
    }


@router.post("/analyze")
async def analyze(payload: QuestionPayload):
    """Route a natural-language question to relevant domain agents."""
    return await coordinator.route_question(payload.question)


@router.websocket("/stream")
async def stream(ws: WebSocket):
    """Push a fresh snapshot every 30 seconds over WebSocket."""
    await ws.accept()
    try:
        while True:
            domain_reports = await coordinator.fetch_data()
            global_report = await coordinator.analyze()
            payload = {
                "domains": domain_reports,
                "global": global_report.to_dict(),
            }
            await ws.send_text(json.dumps(payload))
            await asyncio.sleep(30)
    except WebSocketDisconnect:
        pass
    except Exception:
        await ws.close()
