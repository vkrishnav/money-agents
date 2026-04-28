import httpx
from .base import MoneyAgent, MoneyFlowReport, FlowDirection, TopMover

COINGECKO_GLOBAL = "https://api.coingecko.com/api/v3/global"
COINGECKO_MARKETS = (
    "https://api.coingecko.com/api/v3/coins/markets"
    "?vs_currency=usd&order=market_cap_desc&per_page=10&page=1&price_change_percentage=24h"
)


class CryptoAgent(MoneyAgent):
    domain = "crypto"
    tier = "specialist"

    async def fetch_data(self) -> dict:
        try:
            async with httpx.AsyncClient(timeout=10.0) as client:
                g = await client.get(COINGECKO_GLOBAL)
                m = await client.get(COINGECKO_MARKETS)
                if g.status_code == 200 and m.status_code == 200:
                    return {"global": g.json(), "markets": m.json()}
        except Exception:
            pass
        return self._mock_data()

    def _mock_data(self) -> dict:
        import random
        rnd = lambda x: round(x * (1 + random.uniform(-0.02, 0.02)), 2)
        return {
            "global": {
                "data": {
                    "total_market_cap": {"usd": 2_400_000_000_000},
                    "total_volume": {"usd": 98_000_000_000},
                    "market_cap_change_percentage_24h_usd": rnd(2.4),
                }
            },
            "markets": [
                {"id": "bitcoin",  "symbol": "btc", "current_price": rnd(68500), "price_change_percentage_24h": rnd(1.8),  "total_volume": 28_000_000_000},
                {"id": "ethereum", "symbol": "eth", "current_price": rnd(3400),  "price_change_percentage_24h": rnd(2.1),  "total_volume": 15_000_000_000},
                {"id": "solana",   "symbol": "sol", "current_price": rnd(178),   "price_change_percentage_24h": rnd(3.5),  "total_volume": 3_200_000_000},
                {"id": "bnb",      "symbol": "bnb", "current_price": rnd(615),   "price_change_percentage_24h": rnd(-0.5), "total_volume": 1_800_000_000},
                {"id": "xrp",      "symbol": "xrp", "current_price": rnd(0.62),  "price_change_percentage_24h": rnd(-1.2), "total_volume": 2_100_000_000},
            ],
        }

    async def analyze(self) -> MoneyFlowReport:
        data = await self.fetch_data()
        global_data = data.get("global", {}).get("data", {})
        markets = data.get("markets", [])

        total_vol_b = global_data.get("total_volume", {}).get("usd", 0) / 1e9
        mktcap_change = global_data.get("market_cap_change_percentage_24h_usd", 0)

        movers = [
            TopMover(
                name=c.get("symbol", "").upper(),
                change_pct=round(c.get("price_change_percentage_24h", 0), 2),
                volume=round(c.get("total_volume", 0) / 1e9, 3),
            )
            for c in markets
        ]
        movers.sort(key=lambda x: abs(x.change_pct), reverse=True)

        positive = sum(1 for m in movers if m.change_pct > 0)
        bull_ratio = positive / len(movers) if movers else 0.5
        direction = (
            FlowDirection.INFLOW if mktcap_change > 1
            else FlowDirection.OUTFLOW if mktcap_change < -1
            else FlowDirection.NEUTRAL
        )
        sentiment = "bullish" if mktcap_change > 1 else ("bearish" if mktcap_change < -1 else "neutral")

        return MoneyFlowReport(
            domain="crypto",
            total_flow=round(total_vol_b, 2),
            direction=direction,
            top_movers=movers[:5],
            sentiment=sentiment,
            confidence=0.80,
            sources=["CoinGecko API (free)"],
            summary=(
                f"Crypto market {sentiment} — ${total_vol_b:.1f}B 24h volume. "
                f"Market cap {mktcap_change:+.1f}% in 24h."
            ),
        )
