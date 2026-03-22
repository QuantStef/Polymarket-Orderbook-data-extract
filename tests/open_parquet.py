import pandas as pd

path = "data/orderbook/bitcoin-up-or-down-march-10-9pm-et_orderbook.parquet"
df = pd.read_parquet(path)

print(df.shape)
print(df.columns)
print(df.head())
