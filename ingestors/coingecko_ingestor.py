import sys
from pathlib import Path
sys.path.insert(0, str(Path(__file__).parent.parent))

import urllib.request
import json
from base import BaseIngestor

BASE_URL = "https://api.coingecko.com/api/v3"


class CoinGeckoIngestor(BaseIngestor):
    """Ingest crypto market data from CoinGecko. Free, no API key needed."""

    def __init__(self, coin_ids: list[str], vs_currency: str = "usd"):
        super().__init__(source="coingecko")
        self.coin_ids = coin_ids
        self.vs_currency = vs_currency

    def fetch(self) -> list[dict]:
        ids = ",".join(self.coin_ids)
        url = (
            f"{BASE_URL}/coins/markets"
            f"?vs_currency={self.vs_currency}&ids={ids}"
            f"&order=market_cap_desc&sparkline=false"
        )
        with urllib.request.urlopen(url) as resp:
            coins = json.loads(resp.read())
        return [
            {
                "id": c["id"],
                "symbol": c["symbol"],
                "name": c["name"],
                "current_price": c["current_price"],
                "market_cap": c["market_cap"],
                "price_change_24h": c["price_change_percentage_24h"],
                "volume_24h": c["total_volume"],
            }
            for c in coins
        ]


if __name__ == "__main__":
    ingestor = CoinGeckoIngestor(coin_ids=["bitcoin", "ethereum", "solana"])
    for r in ingestor.ingest():
        print(r.data)
