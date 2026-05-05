from abc import ABC, abstractmethod
from dataclasses import dataclass, field
from typing import List, Optional
from enum import Enum
import os
import sys
import time
from pathlib import Path

# ---------------------------------------------------------------------------
# Observability — graceful no-op if agent-observability isn't on the path
# ---------------------------------------------------------------------------
_OBS_PATH = os.getenv(
    "AGENT_OBS_PATH",
    str(Path(__file__).resolve().parents[3] / "agent-observability"),
)
if os.path.isdir(_OBS_PATH) and _OBS_PATH not in sys.path:
    sys.path.insert(0, _OBS_PATH)

try:
    from decorators import trace_agent  # type: ignore
except ImportError:
    def trace_agent(name):  # type: ignore[misc]
        return lambda fn: fn


class FlowDirection(str, Enum):
    INFLOW = "inflow"
    OUTFLOW = "outflow"
    NEUTRAL = "neutral"


@dataclass
class TopMover:
    name: str
    change_pct: float
    volume: Optional[float] = None


@dataclass
class MoneyFlowReport:
    domain: str
    total_flow: float  # billions USD
    direction: FlowDirection
    top_movers: List[TopMover]
    sentiment: str  # bullish | bearish | neutral
    confidence: float  # 0-1
    sources: List[str]
    timestamp: float = field(default_factory=time.time)
    summary: str = ""

    def to_dict(self) -> dict:
        return {
            "domain": self.domain,
            "totalFlow": self.total_flow,
            "direction": self.direction.value,
            "topMovers": [
                {"name": m.name, "changePct": m.change_pct, "volume": m.volume}
                for m in self.top_movers
            ],
            "sentiment": self.sentiment,
            "confidence": self.confidence,
            "sources": self.sources,
            "timestamp": self.timestamp,
            "summary": self.summary,
        }


class MoneyAgent(ABC):
    domain: str = ""
    tier: str = "specialist"

    def __init__(self):
        self._last_report: Optional[MoneyFlowReport] = None

    @abstractmethod
    async def fetch_data(self) -> dict:
        ...

    @abstractmethod
    async def analyze(self) -> MoneyFlowReport:
        ...

    @trace_agent("money-agent")
    async def run(self) -> MoneyFlowReport:
        self._last_report = await self.analyze()
        return self._last_report

    def last_report(self) -> Optional[MoneyFlowReport]:
        return self._last_report
