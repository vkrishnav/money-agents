import random
from .base import MoneyAgent, MoneyFlowReport, FlowDirection, TopMover

_INSTRUMENTS = [
    ("VIX",             "volatility", 18.4,  -1.2),
    ("S&P 500 Futures", "equity_fut", 5250,   0.4),
    ("Nasdaq Futures",  "equity_fut", 18200,  0.6),
    ("Gold Futures",    "commodity",  2325,   0.5),
    ("Oil Futures",     "commodity",  82.5,   0.3),
    ("10Y Note Fut",    "rates",      109.2, -0.1),
    ("EUR/USD Fut",     "fx",         1.085,  0.1),
    ("Bitcoin CME",     "crypto",     68200,  1.5),
]


class DerivativesAgent(MoneyAgent):
    domain = "derivatives"
    tier = "specialist"

    async def fetch_data(self) -> dict:
        return {
            inst[0]: {
                "type": inst[1],
                "price": round(inst[2] * (1 + random.uniform(-0.005, 0.005)), 2),
                "change_pct": round(inst[3] + random.uniform(-0.3, 0.3), 2),
                "open_interest_b": round(random.uniform(0.5, 25), 1),
                "daily_volume_b": round(random.uniform(0.5, 40), 1),
            }
            for inst in _INSTRUMENTS
        }

    async def analyze(self) -> MoneyFlowReport:
        data = await self.fetch_data()
        vix = data.get("VIX", {}).get("price", 18)
        total_vol = sum(v["daily_volume_b"] for v in data.values())
        total_oi = sum(v["open_interest_b"] for v in data.values())

        movers = sorted(
            [TopMover(name=k, change_pct=v["change_pct"], volume=v["open_interest_b"])
             for k, v in data.items() if k != "VIX"],
            key=lambda x: abs(x.change_pct), reverse=True,
        )
        positive = sum(1 for m in movers if m.change_pct > 0)
        bull_ratio = positive / len(movers) if movers else 0.5
        direction = (
            FlowDirection.INFLOW if bull_ratio > 0.6
            else FlowDirection.OUTFLOW if bull_ratio < 0.4
            else FlowDirection.NEUTRAL
        )
        sentiment = "bullish" if bull_ratio > 0.6 else ("bearish" if bull_ratio < 0.4 else "neutral")
        fear_str = "elevated fear" if vix > 25 else ("complacent" if vix < 15 else "moderate fear")

        return MoneyFlowReport(
            domain="derivatives",
            total_flow=round(total_vol, 2),
            direction=direction,
            top_movers=movers[:5],
            sentiment=sentiment,
            confidence=0.65,
            sources=["CME Options (mock)", "CBOE (mock)"],
            summary=(
                f"Derivatives markets {sentiment} — ${total_vol:.1f}B daily, ${total_oi:.1f}B open interest. "
                f"VIX at {vix:.1f} ({fear_str})."
            ),
        )
