import random
from .base import MoneyAgent, MoneyFlowReport, FlowDirection, TopMover

_PAIRS = [
    ("EUR/USD", 1.0842,  0.15),
    ("USD/JPY", 154.72, -0.22),
    ("GBP/USD", 1.2648,  0.08),
    ("USD/CHF", 0.9015, -0.10),
    ("AUD/USD", 0.6523,  0.12),
    ("USD/CAD", 1.3680, -0.05),
    ("USD/CNY", 7.2450, -0.03),
    ("USD/MXN", 17.145, -0.18),
]


class ForexAgent(MoneyAgent):
    domain = "forex"
    tier = "specialist"

    async def fetch_data(self) -> dict:
        return {
            pair: {
                "rate": round(rate * (1 + random.uniform(-0.003, 0.003)), 4),
                "change_pct": round(chg + random.uniform(-0.1, 0.1), 2),
                "daily_volume_b": round(random.uniform(20, 200), 1),
            }
            for pair, rate, chg in _PAIRS
        }

    async def analyze(self) -> MoneyFlowReport:
        data = await self.fetch_data()
        movers = sorted(
            [TopMover(name=pair, change_pct=v["change_pct"], volume=v["daily_volume_b"])
             for pair, v in data.items()],
            key=lambda x: abs(x.change_pct), reverse=True,
        )
        total_vol = sum(v["daily_volume_b"] for v in data.values())

        # USD strength: count pairs where USD gained
        usd_gaining = sum(
            1 for pair, v in data.items()
            if (pair.startswith("USD/") and v["change_pct"] > 0)
            or (pair.endswith("/USD") and v["change_pct"] < 0)
        )
        usd_ratio = usd_gaining / len(data)
        direction = (
            FlowDirection.INFLOW if usd_ratio > 0.6   # money flowing into USD
            else FlowDirection.OUTFLOW if usd_ratio < 0.4
            else FlowDirection.NEUTRAL
        )
        sentiment = "bullish" if usd_ratio > 0.6 else ("bearish" if usd_ratio < 0.4 else "neutral")

        return MoneyFlowReport(
            domain="forex",
            total_flow=round(total_vol, 2),
            direction=direction,
            top_movers=movers[:5],
            sentiment=sentiment,
            confidence=0.75,
            sources=["BIS FX Turnover (mock)", "Bloomberg FX (mock)"],
            summary=(
                f"FX markets — ${total_vol:.0f}B daily. "
                f"USD {'strengthening' if usd_ratio > 0.5 else 'weakening'} against majors."
            ),
        )
