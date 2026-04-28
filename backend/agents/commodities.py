import random
from .base import MoneyAgent, MoneyFlowReport, FlowDirection, TopMover

_COMMODITIES = [
    ("WTI Crude",   82.40,  0.4),
    ("Brent Crude", 86.10,  0.3),
    ("Natural Gas",  2.18, -1.2),
    ("Gold",      2320.00,  0.6),
    ("Silver",      27.80,  0.8),
    ("Copper",       4.52,  0.5),
    ("Wheat",       545.00,-0.9),
    ("Corn",        440.00,-0.4),
    ("Soybeans",   1195.00, 0.2),
]


class CommoditiesAgent(MoneyAgent):
    domain = "commodities"
    tier = "specialist"

    async def fetch_data(self) -> dict:
        return {
            c[0]: {
                "price": round(c[1] * (1 + random.uniform(-0.01, 0.01)), 2),
                "change_pct": round(c[2] + random.uniform(-0.3, 0.3), 2),
                "daily_volume_b": round(random.uniform(0.5, 15.0), 2),
            }
            for c in _COMMODITIES
        }

    async def analyze(self) -> MoneyFlowReport:
        data = await self.fetch_data()
        movers = [
            TopMover(name=name, change_pct=v["change_pct"], volume=v["daily_volume_b"])
            for name, v in data.items()
        ]
        movers.sort(key=lambda x: abs(x.change_pct), reverse=True)
        total_vol = sum(v["daily_volume_b"] for v in data.values())
        positive = sum(1 for m in movers if m.change_pct > 0)
        bull_ratio = positive / len(movers)

        direction = (
            FlowDirection.INFLOW if bull_ratio > 0.6
            else FlowDirection.OUTFLOW if bull_ratio < 0.4
            else FlowDirection.NEUTRAL
        )
        sentiment = "bullish" if bull_ratio > 0.6 else ("bearish" if bull_ratio < 0.4 else "neutral")
        gold_change = data.get("Gold", {}).get("change_pct", 0)

        return MoneyFlowReport(
            domain="commodities",
            total_flow=round(total_vol, 2),
            direction=direction,
            top_movers=movers[:5],
            sentiment=sentiment,
            confidence=0.72,
            sources=["CME Group (mock)", "ICE (mock)"],
            summary=(
                f"Commodity markets {sentiment} — ${total_vol:.1f}B daily. "
                f"Gold {gold_change:+.1f}%, oil leading energy sector."
            ),
        )
