import random
from .base import MoneyAgent, MoneyFlowReport, FlowDirection, TopMover


_METROS = [
    ("Austin TX",      420_000, 0.8),
    ("Miami FL",       560_000, 1.2),
    ("Phoenix AZ",     390_000, -0.3),
    ("New York NY",    780_000, 0.4),
    ("Los Angeles CA", 890_000, -0.6),
    ("Seattle WA",     720_000, 0.9),
    ("Dallas TX",      380_000, 1.1),
    ("Denver CO",      530_000, 0.2),
]


class RealEstateAgent(MoneyAgent):
    domain = "real_estate"
    tier = "specialist"

    async def fetch_data(self) -> dict:
        return {
            "metros": [
                {
                    "metro": name,
                    "median_price": int(price * (1 + random.uniform(-0.005, 0.005))),
                    "monthly_change_pct": round(chg + random.uniform(-0.2, 0.2), 2),
                    "homes_sold_monthly": random.randint(1_200, 8_500),
                    "months_supply": round(random.uniform(1.8, 4.2), 1),
                }
                for name, price, chg in _METROS
            ],
            "mortgage_rate_30y": round(7.12 + random.uniform(-0.05, 0.05), 2),
            "reit_index_change_pct": round(random.uniform(-1.5, 2.0), 2),
        }

    async def analyze(self) -> MoneyFlowReport:
        data = await self.fetch_data()
        metros = data["metros"]

        total_vol_b = sum(
            m["median_price"] * m["homes_sold_monthly"] / 1e9 for m in metros
        )
        avg_change = sum(m["monthly_change_pct"] for m in metros) / len(metros)
        movers = sorted(
            [TopMover(name=m["metro"], change_pct=m["monthly_change_pct"], volume=round(m["median_price"] / 1e6, 2))
             for m in metros],
            key=lambda x: abs(x.change_pct), reverse=True,
        )

        direction = (
            FlowDirection.INFLOW if avg_change > 0.3
            else FlowDirection.OUTFLOW if avg_change < -0.3
            else FlowDirection.NEUTRAL
        )
        sentiment = "bullish" if avg_change > 0.3 else ("bearish" if avg_change < -0.3 else "neutral")
        mortgage = data["mortgage_rate_30y"]

        return MoneyFlowReport(
            domain="real_estate",
            total_flow=round(total_vol_b, 2),
            direction=direction,
            top_movers=movers[:5],
            sentiment=sentiment,
            confidence=0.70,
            sources=["Zillow Research (mock)", "Redfin Data (mock)"],
            summary=(
                f"Housing market {sentiment} — ${total_vol_b:.1f}B monthly volume across 8 metros. "
                f"30yr mortgage at {mortgage}%. Avg price change: {avg_change:+.2f}%/mo."
            ),
        )
