import os
import yfinance as yf
import pandas as pd
from google.cloud import bigquery

os.environ["GOOGLE_APPLICATION_CREDENTIALS"] = "gcp_key.json"

PROJECT_ID = "market-risk-portfolio"
DATASET_ID = "market_data"
TABLE_ID = "raw_daily_prices"
FULL_TABLE_ID = f"{PROJECT_ID}.{DATASET_ID}.{TABLE_ID}"

TICKERS = ["^GSPC", "^IXIC", "AAPL", "MSFT", "NVDA", "JPM", "GS", "BAC"]

def extract_and_load():
    print("Descargando datos históricos de Yahoo Finance...")
    df = yf.download(TICKERS, period="2y", interval="1d", group_by="ticker", auto_adjust=True)
    
    records = []
    for ticker in TICKERS:
        ticker_df = df[ticker].dropna().reset_index()
        ticker_df["ticker"] = ticker
        ticker_df = ticker_df.rename(columns={
            "Date": "trade_date",
            "Open": "open_price",
            "High": "high_price",
            "Low": "low_price",
            "Close": "close_price",
            "Volume": "volume"
        })
        records.append(ticker_df[["trade_date", "ticker", "open_price", "high_price", "low_price", "close_price", "volume"]])

    final_df = pd.concat(records, ignore_index=True)
    final_df["trade_date"] = pd.to_datetime(final_df["trade_date"]).dt.date

    client = bigquery.Client(project=PROJECT_ID)
    
    job_config = bigquery.LoadJobConfig(
        write_disposition="WRITE_TRUNCATE",
        time_partitioning=bigquery.TimePartitioning(
            type_=bigquery.TimePartitioningType.DAY,
            field="trade_date"
        ),
        clustering_fields=["ticker"],
        schema=[
            bigquery.SchemaField("trade_date", "DATE"),
            bigquery.SchemaField("ticker", "STRING"),
            bigquery.SchemaField("open_price", "FLOAT"),
            bigquery.SchemaField("high_price", "FLOAT"),
            bigquery.SchemaField("low_price", "FLOAT"),
            bigquery.SchemaField("close_price", "FLOAT"),
            bigquery.SchemaField("volume", "INTEGER"),
        ]
    )

    print(f"Cargando {len(final_df)} filas a BigQuery ({FULL_TABLE_ID})...")
    job = client.load_table_from_dataframe(final_df, FULL_TABLE_ID, job_config=job_config)
    job.result()
    print("¡Carga completada con éxito!")

if __name__ == "__main__":
    extract_and_load()
