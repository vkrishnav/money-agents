import random
from .base import MoneyAgent, MoneyFlowReport, FlowDirection, TopMover

_INSTRUMENTS = [
    ("2Y Treasury",  4.88, -0.02),
    ("5Y Treasury",  4.52, -0.03),
    ("10Y Treasury", 4.35,  0.01),
    ("30Y Treasury", 4.52,  0.02),
    ("Corp IG (LQD)", 95.2, 0.1),
    ("Corp HY (HYG)", 77.8, 0.15),
    ("TIPS",          97.4, 0.05),
    ("Muni (MUB)",   104.6, 0.08),
]


class BondsAgent(MoneyAgent):
    domain = "bonds"
    tier = "specialist"

    async def fetch_data(self) -> dict:
        return {
            inst[0]: {
                "yield_or_price": round(inst[1] * (1 + random.uniform(-0.002, 0.002)), 3),
                "change": round(inst[2] + random.uniform(-0.01, 0.01), 3),
                "daily_volume_b": round(random.uniform(5, 80), 1),
            }
            for inst in _INSTRUMENTS
        }

    async def analyze(self) -> MoneyFlowReport:
        data = await self.fetch_data()
        movers = [
            TopMover(name=name, change_pct=round(v["change"], 3), volume=v["daily_volume_b"])
            for name, v in data.items()
        ]
        movers.sort(key=lambda x: abs(x.change_pct), reverse=True)
        total_vol = sum(v["daily_volume_b"] for v in data.values())

        ten_yr = data.get("10Y Treasury", {}).get("yield_or_price", 4.35)
        ten_yr_change = data.get("10Y Treasury", {}).get("change", 0)
        # rising yields → bond outflow (prices fall); falling yields → inflow
        direction = (
            FlowDirection.OUTFLOW if ten_yr_change > 0.02
            else FlowDirection.INFLOW if ten_yr_change < -0.02
            else FlowDirection.NEUTRAL
        )
        sentiment = "bearish" if direction == FlowDirection.OUTFLOW else (
            "bullish" if direction == FlowDirection.INFLOW else "neutral"
        )

        return MoneyFlowReport(
            domain="bonds",
            total_flow=round(total_vol, 2),
            direction=direction,
            top_movers=movers[:5],
            sentiment=sentiment,
            confidence=0.78,
            sources=["US Treasury (mock)", "FRED (mock)"],
            summary=(
                f"Fixed income {sentiment} — ${total_vol:.1f}B daily. "
                f"10Y yield at {ten_yr:.2f}% ({ten_yr_change:+.3f} bps today)."
            ),
        )
