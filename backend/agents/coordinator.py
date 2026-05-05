import asyncio
import os
import sys
from pathlib import Path
from typing import Dict, List

from .base import MoneyAgent, MoneyFlowReport, FlowDirection, TopMover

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
from .stocks import StocksAgent
from .crypto import CryptoAgent
from .real_estate import RealEstateAgent
from .commodities import CommoditiesAgent
from .bonds import BondsAgent
from .private_equity import PrivateEquityAgent
from .forex import ForexAgent
from .derivatives import DerivativesAgent

DOMAIN_KEYWORDS: Dict[str, List[str]] = {
    "stocks":         ["stock", "equity", "share", "market", "nasdaq", "s&p", "dow", "spy", "qqq", "nyse", "earnings"],
    "crypto":         ["crypto", "bitcoin", "btc", "ethereum", "eth", "coin", "defi", "blockchain", "token", "nft"],
    "real_estate":    ["real estate", "housing", "zillow", "redfin", "mortgage", "property", "reit", "home price", "rent"],
    "commodities":    ["commodity", "oil", "gold", "silver", "wheat", "natural gas", "wti", "brent", "copper"],
    "bonds":          ["bond", "treasury", "yield", "fixed income", "debt", "interest rate", "fed", "duration"],
    "private_equity": ["private equity", "venture capital", "vc", "startup", "unicorn", "buyout", "lbo", "fund"],
    "forex":          ["forex", "currency", "fx", "dollar", "euro", "yen", "exchange rate", "usd", "eur", "jpy"],
    "derivatives":    ["derivative", "option", "future", "swap", "hedge", "call", "put", "volatility", "vix"],
}


class CoordinatorAgent(MoneyAgent):
    domain = "coordinator"
    tier = "coordinator"

    def __init__(self):
        super().__init__()
        self.agents: Dict[str, MoneyAgent] = {
            "stocks":         StocksAgent(),
            "crypto":         CryptoAgent(),
            "real_estate":    RealEstateAgent(),
            "commodities":    CommoditiesAgent(),
            "bonds":          BondsAgent(),
            "private_equity": PrivateEquityAgent(),
            "forex":          ForexAgent(),
            "derivatives":    DerivativesAgent(),
        }

    async def fetch_data(self) -> dict:
        results = await asyncio.gather(
            *[agent.analyze() for agent in self.agents.values()],
            return_exceptions=True,
        )
        return {
            name: r.to_dict() if isinstance(r, MoneyFlowReport) else {"error": str(r), "domain": name}
            for name, r in zip(self.agents.keys(), results)
        }

    @trace_agent("money-coordinator")
    async def analyze(self) -> MoneyFlowReport:
        domain_reports = await self.fetch_data()
        ok = {k: v for k, v in domain_reports.items() if "error" not in v}

        total_flow = sum(r.get("totalFlow", 0) for r in ok.values())
        sentiments = [r.get("sentiment", "neutral") for r in ok.values()]
        bullish = sentiments.count("bullish")
        bearish = sentiments.count("bearish")

        if bullish > bearish:
            direction, sentiment = FlowDirection.INFLOW, "bullish"
        elif bearish > bullish:
            direction, sentiment = FlowDirection.OUTFLOW, "bearish"
        else:
            direction, sentiment = FlowDirection.NEUTRAL, "neutral"

        top_movers = sorted(
            [TopMover(name=d, change_pct=r.get("totalFlow", 0), volume=r.get("totalFlow", 0))
             for d, r in ok.items()],
            key=lambda x: x.volume or 0, reverse=True,
        )
        cross = self._cross_sector_flows(ok)

        return MoneyFlowReport(
            domain="global",
            total_flow=round(total_flow, 2),
            direction=direction,
            top_movers=top_movers,
            sentiment=sentiment,
            confidence=0.78,
            sources=list(self.agents.keys()),
            summary=(
                f"Global economy {sentiment} across {len(ok)}/8 sectors. "
                f"${total_flow:.1f}B total tracked flow. "
                + (
                    "Money rotating: " + ", ".join(f"{f['from']}→{f['to']}" for f in cross[:2])
                    if cross else "No clear sector rotation detected"
                ) + "."
            ),
        )

    def _cross_sector_flows(self, reports: dict) -> list:
        outflows = [d for d, r in reports.items() if r.get("direction") == "outflow"]
        inflows  = [d for d, r in reports.items() if r.get("direction") == "inflow"]
        flows = []
        for src in outflows:
            for tgt in inflows:
                magnitude = min(
                    reports[src].get("totalFlow", 0),
                    reports[tgt].get("totalFlow", 0),
                )
                flows.append({"from": src, "to": tgt, "magnitude": round(magnitude, 2)})
        flows.sort(key=lambda x: x["magnitude"], reverse=True)
        return flows

    def _route_domains(self, question: str) -> list:
        q = question.lower()
        matched = [d for d, kws in DOMAIN_KEYWORDS.items() if any(kw in q for kw in kws)]
        return matched or list(self.agents.keys())

    @trace_agent("money-coordinator")
    async def route_question(self, question: str) -> dict:
        domains = self._route_domains(question)
        results = await asyncio.gather(
            *[self.agents[d].analyze() for d in domains],
            return_exceptions=True,
        )
        reports = {
            d: r.to_dict() if isinstance(r, MoneyFlowReport) else {"error": str(r)}
            for d, r in zip(domains, results)
        }

        lines = [f"Analysis for: \"{question}\"", ""]
        for domain, report in reports.items():
            if "error" not in report:
                lines.append(
                    f"**{domain.upper()}**: {report.get('summary', '')} "
                    f"[{report.get('sentiment', '?')} / ${report.get('totalFlow', 0):.1f}B]"
                )
        lines += ["", f"Routed to {len(domains)} domain agent(s): {', '.join(domains)}."]

        return {
            "question": question,
            "routed_to": domains,
            "reports": reports,
            "answer": "\n".join(lines),
        }
