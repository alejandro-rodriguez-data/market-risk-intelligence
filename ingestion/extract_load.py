import os
import sys
import time
import argparse
from datetime import datetime, timedelta, date
import pytz
import pandas as pd
import yfinance as yf
import pandas_market_calendars as mcal
from google.cloud import bigquery

from config import TICKERS, BQ_PROJECT_ID, BQ_DATASET, BQ_TABLE
from schemas import MarketBar


def is_nyse_trading_day(target_date: date) -> bool:
    nyse = mcal.get_calendar("NYSE")
    schedule = nyse.schedule(start_date=target_date, end_date=target_date)
    return not schedule.empty


def fetch_and_validate(tickers: list[str], start_date: date, end_date: date) -> pd.DataFrame:
    start_str = start_date.strftime("%Y-%m-%d")
    end_str = (end_date + timedelta(days=1)).strftime("%Y-%m-%d")

    print(f"Descargando datos desde {start_str} hasta {end_str}...")
    validated_records = []

    for ticker in tickers:
        try:
            tk = yf.Ticker(ticker)
            df_ticker = tk.history(start=start_str, end=end_str, auto_adjust=False)
            if df_ticker.empty:
                print(f"Sin datos para {ticker}")
                continue
            df_ticker = df_ticker.dropna(subset=["Close"])
            for idx, row in df_ticker.iterrows():
                record = MarketBar(
                    trade_date=idx.date(),
                    ticker=ticker,
                    open_price=float(row["Open"]),
                    high_price=float(row["High"]),
                    low_price=float(row["Low"]),
                    close_price=float(row["Close"]),
                    adj_close=float(row["Adj Close"]),
                    volume=int(row["Volume"])
                )
                validated_records.append(record.model_dump())
            print(f"OK: {ticker} ({len(df_ticker)} registros)")
            time.sleep(0.3)
        except Exception as e:
            print(f"Error descargando {ticker}: {e}")

    df_clean = pd.DataFrame(validated_records)
    if not df_clean.empty:
        df_clean["ingested_at"] = datetime.now(pytz.UTC)
    return df_clean


def load_to_bigquery(df: pd.DataFrame, target_date: date = None):
    client = bigquery.Client(project=BQ_PROJECT_ID)
    if target_date:
        partition_suffix = target_date.strftime("%Y%m%d")
        table_id = f"{BQ_PROJECT_ID}.{BQ_DATASET}.{BQ_TABLE}${partition_suffix}"
    else:
        table_id = f"{BQ_PROJECT_ID}.{BQ_DATASET}.{BQ_TABLE}"

    job_config = bigquery.LoadJobConfig(
        write_disposition=bigquery.WriteDisposition.WRITE_TRUNCATE,
        time_partitioning=bigquery.TimePartitioning(
            type_=bigquery.TimePartitioningType.DAY,
            field="trade_date"
        ),
        clustering_fields=["ticker"],
        schema=[
            bigquery.SchemaField("trade_date", "DATE", mode="REQUIRED"),
            bigquery.SchemaField("ticker", "STRING", mode="REQUIRED"),
            bigquery.SchemaField("open_price", "FLOAT64"),
            bigquery.SchemaField("high_price", "FLOAT64"),
            bigquery.SchemaField("low_price", "FLOAT64"),
            bigquery.SchemaField("close_price", "FLOAT64"),
            bigquery.SchemaField("adj_close", "FLOAT64"),
            bigquery.SchemaField("volume", "INT64"),
            bigquery.SchemaField("ingested_at", "TIMESTAMP"),
        ]
    )

    job = client.load_table_from_dataframe(df, table_id, job_config=job_config)
    job.result()
    print(f"Cargadas {len(df)} filas en {table_id}")


if __name__ == "__main__":
    parser = argparse.ArgumentParser()
    parser.add_argument("--dry-run", action="store_true")
    parser.add_argument("--backfill", action="store_true")
    args = parser.parse_args()

    ny_tz = pytz.timezone("America/New_York")
    today_ny = datetime.now(ny_tz).date()

    if args.backfill:
        start_dt = date(2024, 1, 1)
        df_market = fetch_and_validate(TICKERS, start_dt, today_ny)
        print(f"Total filas históricas validadas con Pydantic: {len(df_market)}")
        print(df_market.head())
        if not args.dry_run:
            load_to_bigquery(df_market)
    else:
        if not args.dry_run and not is_nyse_trading_day(today_ny):
            print(f"{today_ny} no es día hábil en NYSE. Finalizando limpiamente.")
            sys.exit(0)
        df_market = fetch_and_validate(TICKERS, today_ny, today_ny)
        print(f"Filas validadas para {today_ny}: {len(df_market)}")
        print(df_market)
        if not args.dry_run:
            if df_market.empty:
                raise ValueError(f"No se obtuvieron datos para {today_ny} en día hábil.")
            load_to_bigquery(df_market, today_ny)
