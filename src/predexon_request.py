import json
import requests
import pandas as pd
from datetime import datetime


class PredexonRequest:
    def __init__(self, api_key, slug):
        self.api_key = api_key
        self.slug = slug
        self.url = "https://gamma-api.polymarket.com/markets"

    def __str__(self):
        return f"PredexonRequest(slug={self.slug})"

    def _get_market(self):
        response = requests.get(self.url, params={"slug": self.slug}, timeout=20)
        response.raise_for_status()

        data = response.json()
        if not data:
            raise ValueError(f"No market found for slug: {self.slug}")

        return data[0]

    def get_btc_market_slugs(self, timeframe="5m", status="closed"):
        url = "https://api.predexon.com/v2/polymarket/crypto-updown"
        headers = {"x-api-key": self.api_key}

        limit = 200
        offset = 0
        slugs = []

        while True:
            params = {
                "asset": "btc",
                "timeframe": timeframe,
                "status": status,
                "limit": limit,
                "offset": offset,
            }

            response = requests.get(url, headers=headers, params=params, timeout=20)
            response.raise_for_status()
            payload = response.json()

            markets = payload["markets"]

            # collect only slug
            for m in markets:
                slugs.append(m["market_slug"])

            if not payload["pagination"]["has_more"]:
                break

            offset += limit

        return slugs

        response = requests.get(url, headers=headers, params=params, timeout=20)
        response.raise_for_status()
        payload = response.json()
        return payload

    def get_outcome_token_ids(self):
        market = self._get_market()
        outcomes = json.loads(market["outcomes"])
        token_ids = json.loads(market["clobTokenIds"])

        if len(outcomes) != len(token_ids):
            raise ValueError("Outcomes and token IDs do not align")

        return {
            outcome.upper(): {"outcome": outcome, "token_id": token_id}
            for outcome, token_id in zip(outcomes, token_ids)
        }

    def get_token_id(self, prediction):
        outcome_map = self.get_outcome_token_ids()
        normalized_prediction = prediction.strip().upper()

        try:
            return outcome_map[normalized_prediction]["token_id"]
        except KeyError as exc:
            available_outcomes = ", ".join(
                details["outcome"] for details in outcome_map.values()
            )
            raise ValueError(
                f"Prediction '{prediction}' not found. Available outcomes: {available_outcomes}"
            ) from exc

    def _iso_to_ms(self, iso_str):
        dt = datetime.fromisoformat(iso_str.replace("Z", "+00:00"))
        return int(dt.timestamp() * 1000)

    def get_market_times(self, token_id):
        url = "https://api.predexon.com/v2/polymarket/markets"
        headers = {"x-api-key": self.api_key}
        params = {"token_id": token_id, "limit": 1}

        response = requests.get(url, headers=headers, params=params, timeout=20)
        response.raise_for_status()
        payload = response.json()

        market = payload["markets"][0]

        start_time = market["start_time"]
        end_time = market["end_time"]
        close_time = market["close_time"]

        return {
            "title": market["title"],
            "start_time": start_time,
            "end_time": end_time,
            "close_time": close_time,
            "start_time_ms": self._iso_to_ms(start_time) if start_time else None,
            "end_time_ms": self._iso_to_ms(end_time) if end_time else None,
            "close_time_ms": self._iso_to_ms(close_time) if close_time else None,
        }

    def get_orderbook(self, token_id, start_time, end_time, depth=5):
        url = "https://api.predexon.com/v2/polymarket/orderbooks"
        headers = {"x-api-key": self.api_key}

        params = {
            "token_id": token_id,
            "start_time": start_time,
            "end_time": end_time,
            "limit": 200,  # API page size
        }

        response = requests.get(url, headers=headers, params=params, timeout=20)
        response.raise_for_status()

        payload = response.json()
        snapshots = payload["snapshots"]

        rows = []

        for snap in snapshots:
            row = {"time": pd.to_datetime(snap["timestamp"], unit="ms", utc=True)}

            bids = snap.get("bids", [])
            asks = snap.get("asks", [])

            for i in range(depth):
                if i < len(bids):
                    row[f"bid_{i + 1}_price"] = bids[i]["price"]
                    row[f"bid_{i + 1}_size"] = bids[i]["size"]
                else:
                    row[f"bid_{i + 1}_price"] = None
                    row[f"bid_{i + 1}_size"] = None

                if i < len(asks):
                    row[f"ask_{i + 1}_price"] = asks[i]["price"]
                    row[f"ask_{i + 1}_size"] = asks[i]["size"]
                else:
                    row[f"ask_{i + 1}_price"] = None
                    row[f"ask_{i + 1}_size"] = None

            rows.append(row)

        df = pd.DataFrame(rows)

        # enforce column order
        ordered_cols = ["time"]
        for i in range(1, depth + 1):
            ordered_cols += [f"bid_{i}_price", f"bid_{i}_size"]
        for i in range(1, depth + 1):
            ordered_cols += [f"ask_{i}_price", f"ask_{i}_size"]

        return df[ordered_cols]
