import sys
from pathlib import Path
import pandas as pd

sys.path.append(str(Path(__file__).resolve().parents[1]))
from src.utils import _to_unix_ts
from src.polymarket import polymarket_trade

start = pd.Timestamp(2026, 3, 10)
end = pd.Timestamp(2026, 3, 11)
start_ts = _to_unix_ts(start)
end_ts = _to_unix_ts(end)

pm = polymarket_trade(start_date=start_ts, end_date=end_ts)
trades_df = pm.get_trades()
print(trades_df.columns)
