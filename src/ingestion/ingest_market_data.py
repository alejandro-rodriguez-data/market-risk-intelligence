import os
import yfinance as yf
import pandas as pd
from google.cloud import bigquery
from datetime import datetime, timezone

if os.path.exists("credentials/gcp_key.json"):
    os.environ["GOOGLE_APPLICATION_CREDENTIALS"] = "credentials/gcp_key.json"

PROJECT_ID = "market-risk-intelligence-pro"
DATASET_ID = "raw_market_data"
TABLE_ID = "daily_stock_prices"

TICKERS = ["^GSPC", "^IXIC", "AAPL", "MSFT", "NVDA", "AMZN", "GOOGL", "JPM", "GS"]

def extract_market_data(tickers, period="2y"):
    print(f"Descargando datos históricos ({period}) para {len(tickers)} activos...")
    records = []
    ingested_at = datetime.now(timezone.utc)

    for ticker in tickers:
        df = yf.download(ticker, period=period, interval="1d", progress=False)
        if df.empty:
            print(f"⚠️ Sin datos para {ticker}")
            continue

        if isinstance(df.columns, pd.MultiIndex):
            df.columns = df.columns.get_level_values(0)

        df = df.reset_index()
        df["ticker"] = ticker
        df["ingested_at"] = ingested_at

        df = df.rename(columns={
            "Date": "trade_date",
            "Open": "open_price",
            "High": "high_price",
            "Low": "low_price",
            "Close": "close_price",
            "Volume": "volume"
        })

        cols = ["trade_date", "ticker", "open_price", "high_price", "low_price", "close_price", "volume", "ingested_at"]
        records.append(df[cols])

    final_df = pd.concat(records, ignore_index=True)
    final_df["trade_date"] = pd.to_datetime(final_df["trade_date"]).dt.date
    final_df["volume"] = final_df["volume"].fillna(0).astype("int64")
    return final_df

def load_to_bigquery(df):
    client = bigquery.Client(project=PROJECT_ID)
    dataset_ref = bigquery.Dataset(f"{PROJECT_ID}.{DATASET_ID}")
    dataset_ref.location = "US"
    client.create_dataset(dataset_ref, exists_ok=True)

    table_full_id = f"{PROJECT_ID}.{DATASET_ID}.{TABLE_ID}"
    job_config = bigquery.LoadJobConfig(
        write_disposition="WRITE_TRUNCATE",
        time_partitioning=bigquery.TimePartitioning(
            type_=bigquery.TimePartitioningType.DAY,
            field="trade_date",
        ),
        clustering_fields=["ticker"],
    )

    print(f"Cargando {len(df)} filas en BigQuery ({table_full_id})...")
    job = client.load_table_from_dataframe(df, table_full_id, job_config=job_config)
    job.result()
    print("✅ ¡Carga completada exitosamente en BigQuery!")

if __name__ == "__main__":
    data = extract_market_data(TICKERS, period="2y")
    load_to_bigquery(data)
