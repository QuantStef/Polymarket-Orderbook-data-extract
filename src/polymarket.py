import requests
import pandas as pd
from dataclasses import dataclass


@dataclass
class polymarket_trade:
    start_date: int
    end_date: int
    trades_url: str = "https://data-api.polymarket.com/trades"

    def get_trades(self) -> pd.DataFrame:
        params = {"start_date": self.start_date, "end_date": self.end_date}
        response = requests.get(self.trades_url, params=params)
        response.raise_for_status()
        data = response.json()
        return pd.DataFrame(data)
