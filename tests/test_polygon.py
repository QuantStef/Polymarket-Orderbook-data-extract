from web3 import Web3
from web3.middleware import ExtraDataToPOAMiddleware
import pandas as pd

RPC_URL = "https://polygon.drpc.org"
BLOCK_NUMBER = 84223750

w3 = Web3(Web3.HTTPProvider(RPC_URL))
w3.middleware_onion.inject(ExtraDataToPOAMiddleware, layer=0)

# Pull full tx objects so we can compute tx-field dimension
block = w3.eth.get_block(BLOCK_NUMBER, full_transactions=True)

tx_rows = [dict(tx) for tx in block.transactions]
tx_df = pd.DataFrame(tx_rows)

a = 1
b = len(tx_df)  # tx count
c = tx_df.shape[1]  # tx field count

print(f"Block tensor-like shape: {a}x{b}x{c}")
print(f"Raw block size (bytes): {block.size}")
print("Transaction fields (c):")
for i, col in enumerate(tx_df.columns, start=1):
    print(f"{i}. {col}")

if len(block.transactions) > 0:
    first_tx_dict = dict(block.transactions[0])
    print("\nFirst transaction (raw dict):")
    for k, v in first_tx_dict.items():
        print(f"{k}: {v}")

tx = block.transactions[0]
tx_hash = tx["hash"]  # HexBytes

receipt = w3.eth.get_transaction_receipt(tx_hash)
logs = receipt["logs"]

print("tx hash:", tx_hash.hex())
print("log count:", len(logs))
if logs:
    print("first log:", logs[0])
