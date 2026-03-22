import os

from src.predexon_request import PredexonRequest
from src.utils import save_parquet, save_json

# Input values
api_key = os.getenv("PREDEXON_API_KEY")
if not api_key:
	raise ValueError("Set PREDEXON_API_KEY before running this script")

slug = "bitcoin-up-or-down-march-10-9pm-et"


# No need to modify the code below.
client = PredexonRequest(api_key, slug)

print(client.get_outcome_token_ids())
token_up = client.get_token_id("Up")


data = client.get_btc_market_slugs()
save_json(data, "btc_5m_market_slugs.json")


market_times = client.get_market_times(token_up)
print("market start time: ", market_times["start_time"])
print("market close time: ", market_times["close_time"])
print("market end time: ", market_times["end_time"])
start_time_ms = market_times["start_time_ms"]
close_time_ms = market_times["close_time_ms"]


df = client.get_orderbook(token_up, start_time_ms, close_time_ms)
save_parquet(df, f"{slug}_orderbook.parquet")
""""""
