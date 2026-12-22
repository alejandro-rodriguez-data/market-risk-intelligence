import os
import json
import requests
from google.cloud import bigquery

if os.path.exists("credentials/gcp_key.json"):
    os.environ["GOOGLE_APPLICATION_CREDENTIALS"] = "credentials/gcp_key.json"

PROJECT_ID = "market-risk-intelligence-pro"
TABLE_ID = "market-risk-intelligence-pro.analytics_marts_analytics_marts.fct_market_risk_metrics"
WEBHOOK_URL = os.getenv("DISCORD_WEBHOOK_URL", "")

def fetch_latest_market_summary():
    client = bigquery.Client(project=PROJECT_ID)
    query = f"""
        WITH latest_date AS (
            SELECT MAX(trade_date) AS max_date
            FROM `{TABLE_ID}`
        )
        SELECT
            m.trade_date,
            m.ticker,
            m.asset_sector,
            m.close_price,
            m.daily_return_pct,
            m.annualized_volatility_20d_pct,
            m.drawdown_pct,
            m.sharpe_ratio_20d,
            m.beta_50d,
            m.return_z_score_20d,
            m.volume_z_score_20d,
            m.anomaly_status
        FROM `{TABLE_ID}` m
        JOIN latest_date l
            ON m.trade_date = l.max_date
        ORDER BY ABS(m.return_z_score_20d) DESC
    """
    return client.query(query).to_dataframe()

def build_report_message(df):
    if df.empty:
        return "⚠️ No market data found for the latest trading day."

    trade_date = df["trade_date"].iloc[0]
    lines = [
        f"📊 **WALL STREET CLOSING RISK & ANOMALY REPORT ({trade_date})**",
        "--------------------------------------------------"
    ]

    anomalies = df[df["anomaly_status"].isin(["CRITICAL_ANOMALY", "WARNING"])]
    if anomalies.empty:
        lines.append("✅ **Market Regime:** Normal statistical behavior across tracked assets.\n")
    else:
        lines.append(f"🚨 **STATISTICAL ALERTS DETECTED ({len(anomalies)}):**")
        for _, row in anomalies.iterrows():
            icon = "🔴" if row["anomaly_status"] == "CRITICAL_ANOMALY" else "🟡"
            lines.append(
                f"{icon} **{row['ticker']}** ({row['anomaly_status']}): "
                f"Close `${row['close_price']:.2f}` ({row['daily_return_pct']:+.2f}%) | "
                f"Return Z-Score: `{row['return_z_score_20d']:+.2f}σ` | "
                f"Vol Z-Score: `{row['volume_z_score_20d']:+.2f}σ`"
            )
        lines.append("")

    lines.append("📈 **PORTFOLIO & BENCHMARK SNAPSHOT:**")
    for _, row in df.iterrows():
        lines.append(
            f"• **{row['ticker']}**: `${row['close_price']:.2f}` ({row['daily_return_pct']:+.2f}%) | "
            f"Vol(20d): `{row['annualized_volatility_20d_pct']:.1f}%` | "
            f"Sharpe: `{row['sharpe_ratio_20d']:.2f}` | "
            f"Beta: `{row['beta_50d']:.2f}` | "
            f"DD: `{row['drawdown_pct']:.2f}%`"
        )

    return "\n".join(lines)

def dispatch_webhook(message):
    print("\n" + message + "\n")
    if not WEBHOOK_URL:
        print("ℹ️ DISCORD_WEBHOOK_URL no configurada aún; reporte mostrado en consola.")
        return

    payload = {"content": message}
    response = requests.post(WEBHOOK_URL, data=json.dumps(payload), headers={"Content-Type": "application/json"})
    if response.status_code in (200, 204):
        print("✅ Alerta enviada correctamente al canal de Discord/Slack.")
    else:
        print(f"⚠️ Error al enviar webhook: {response.status_code} - {response.text}")

if __name__ == "__main__":
    df_latest = fetch_latest_market_summary()
    report = build_report_message(df_latest)
    dispatch_webhook(report)
