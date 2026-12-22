import os
import pandas as pd
from google.cloud import bigquery

PROJECT_ID = "market-risk-intelligence-pro"
TABLE_ID = f"{PROJECT_ID}.analytics_marts_analytics_marts.fct_market_risk_metrics"
OUTPUT_DIR = "reports"
OUTPUT_FILE = os.path.join(OUTPUT_DIR, "daily_market_risk_report.xlsx")

if not os.getenv("GOOGLE_APPLICATION_CREDENTIALS") and os.path.exists("credentials/gcp_key.json"):
    os.environ["GOOGLE_APPLICATION_CREDENTIALS"] = "credentials/gcp_key.json"

def generate_excel_report():
    client = bigquery.Client(project=PROJECT_ID)

    query = f"""
        SELECT
            trade_date,
            ticker,
            asset_sector,
            asset_type,
            ROUND(close_price, 2) AS close_price,
            ROUND(daily_return_pct, 2) AS daily_return_pct,
            sma_20d,
            sma_50d,
            sma_200d,
            annualized_volatility_20d_pct,
            drawdown_pct,
            sharpe_ratio_20d,
            beta_50d,
            return_z_score_20d,
            volume_z_score_20d,
            anomaly_status
        FROM `{TABLE_ID}`
        WHERE trade_date = (SELECT MAX(trade_date) FROM `{TABLE_ID}`)
        ORDER BY
            CASE anomaly_status
                WHEN 'CRITICAL_ANOMALY' THEN 1
                WHEN 'WARNING' THEN 2
                ELSE 3
            END,
            ABS(return_z_score_20d) DESC
    """

    df_snapshot = client.query(query).to_dataframe()

    if df_snapshot.empty:
        print("No se encontraron datos para la fecha más reciente.")
        return

    df_anomalies = df_snapshot[df_snapshot["anomaly_status"].isin(["CRITICAL_ANOMALY", "WARNING"])]

    os.makedirs(OUTPUT_DIR, exist_ok=True)

    with pd.ExcelWriter(OUTPUT_FILE, engine="openpyxl") as writer:
        df_anomalies.to_excel(writer, sheet_name="Today_Anomalies", index=False)
        df_snapshot.to_excel(writer, sheet_name="Full_Market_Snapshot", index=False)

    print(f"Reporte Excel generado con éxito en: {OUTPUT_FILE} ({len(df_anomalies)} anomalías detectadas).")

if __name__ == "__main__":
    generate_excel_report()
