# Polymarket OrderBook Extraction

Extract Polymarket order book snapshots for a market slug using the Predexon API and save the results to JSON and Parquet files.

## Requirements

- Python `>=3.13`
- `uv` installed

## Install Dependencies

From the project root:

```powershell
uv sync
```

If needed, add runtime packages explicitly:

```powershell
uv add requests pandas pyarrow
```

## Run

Use module execution from the project root:

```powershell
uv run -m scripts.orderbook_extraction
```

Do not run:

```powershell
uv add src
```

That command tries to install a third-party package named `src`, not your local `src/` folder.

## Configuration

Set API key in an environment variable:

```powershell
$env:PREDEXON_API_KEY = "your_api_key_here"
```

Optional (persistent across new terminals):

```powershell
setx PREDEXON_API_KEY "your_api_key_here"
```

If you use `setx`, open a new terminal before running.

Edit this value in `scripts/orderbook_extraction.py`:

- `slug`

## Output

The script writes:

- `btc_5m_market_slugs.json`
- `<slug>_orderbook.parquet`

Both files are created in the current working directory (project root when using the commands above).

## Troubleshooting

If you see `ModuleNotFoundError: No module named 'src'`, run with:

```powershell
uv run -m scripts.orderbook_extraction
```

If you see `Set PREDEXON_API_KEY before running this script`, set the variable and run again:

```powershell
$env:PREDEXON_API_KEY = "your_api_key_here"
uv run -m scripts.orderbook_extraction
```

