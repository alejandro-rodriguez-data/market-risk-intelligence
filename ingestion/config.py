import os

TICKERS = [
    "^GSPC", "^IXIC",
    "AAPL", "MSFT", "NVDA", "GOOGL", "AMZN", "META",
    "JPM", "GS", "BAC", "V"
]

BQ_PROJECT_ID = os.getenv("GCP_PROJECT_ID", "tu-proyecto-gcp")
BQ_DATASET = "raw_market"
BQ_TABLE = "daily_ohlcv"
