import random
from .base import MoneyAgent, MoneyFlowReport, FlowDirection, TopMover

_DEALS = [
    ("AI/ML Infra",      4.2,  12.5),
    ("Fintech",          2.8,   8.3),
    ("Healthcare IT",    3.1,   9.7),
    ("Defense Tech",     1.9,  15.2),
    ("Climate Tech",     2.4,  11.0),
    ("B2B SaaS",         5.6,   7.8),
    ("Biotech",          1.7,  13.4),
    ("Buyouts (LBO)",   18.3,   2.1),
]


class PrivateEquityAgent(MoneyAgent):
    domain = "private_equity"
    tier = "specialist"

    async def fetch_data(self) -> dict:
        return {
            sector: {
                "deal_volume_b": round(vol * (1 + random.uniform(-0.1, 0.1)), 2),
                "avg_multiple": round(mult + random.uniform(-0.5, 0.5), 1),
                "yoy_change_pct": round(random.uniform(-15, 25), 1),
            }
            for sector, vol, mult in _DEALS
        }

    async def analyze(self) -> MoneyFlowReport:
        data = await self.fetch_data()
        total_vol = sum(v["deal_volume_b"] for v in data.values())
        movers = sorted(
            [TopMover(name=k, change_pct=v["yoy_change_pct"], volume=v["deal_volume_b"])
             for k, v in data.items()],
            key=lambda x: x.volume or 0, reverse=True,
        )
        positive = sum(1 for m in movers if m.change_pct > 0)
        bull_ratio = positive / len(movers)
        direction = (
            FlowDirection.INFLOW if bull_ratio > 0.6
            else FlowDirection.OUTFLOW if bull_ratio < 0.4
            else FlowDirection.NEUTRAL
        )
        sentiment = "bullish" if bull_ratio > 0.6 else ("bearish" if bull_ratio < 0.4 else "neutral")
        top = movers[0]

        return MoneyFlowReport(
            domain="private_equity",
            total_flow=round(total_vol, 2),
            direction=direction,
            top_movers=movers[:5],
            sentiment=sentiment,
            confidence=0.60,
            sources=["PitchBook (mock)", "Crunchbase (mock)"],
            summary=(
                f"PE/VC markets {sentiment} — ${total_vol:.1f}B quarterly deal flow. "
                f"Hottest sector: {top.name} (${top.volume:.1f}B)."
            ),
        )
