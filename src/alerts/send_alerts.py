import os
import requests
from google.cloud import bigquery

PROJECT_ID = "market-risk-intelligence-pro"
# Ajusta 'analytics' o 'fct_market_risk' si tu profiles.yml o archivo .sql tienen otro nombre
TABLE_ID = f"{PROJECT_ID}.analytics_marts.fct_market_risk_metrics"
WEBHOOK_URL = os.getenv("DISCORD_WEBHOOK_URL")

# Usa la ruta creada por GitHub Actions si no hay variable de entorno
if not os.getenv("GOOGLE_APPLICATION_CREDENTIALS") and os.path.exists("credentials/gcp_key.json"):
    os.environ["GOOGLE_APPLICATION_CREDENTIALS"] = "credentials/gcp_key.json"

def send_market_alerts():
    if not WEBHOOK_URL:
        raise ValueError("Falta la variable de entorno DISCORD_WEBHOOK_URL")

    client = bigquery.Client(project=PROJECT_ID)

    query = f"""
        SELECT
            ticker,
            asset_sector,
            trade_date,
            ROUND(close_price, 2) AS price,
            ROUND(daily_return_pct, 2) AS return_pct,
            return_z_score_20d,
            volume_z_score_20d,
            annualized_volatility_20d_pct,
            drawdown_pct,
            sharpe_ratio_20d,
            beta_50d,
            anomaly_status
        FROM `{TABLE_ID}`
        WHERE trade_date = (SELECT MAX(trade_date) FROM `{TABLE_ID}`)
          AND anomaly_status IN ('CRITICAL_ANOMALY', 'WARNING')
        ORDER BY
            CASE anomaly_status WHEN 'CRITICAL_ANOMALY' THEN 1 ELSE 2 END,
            ABS(return_z_score_20d) DESC
    """

    results = list(client.query(query).result())

    if not results:
        message = (
            "✅ **NYSE Market Close Intelligence**\n"
            "No statistical anomalies or volume breakouts detected today (`NORMAL` regime across all tracked assets)."
        )
    else:
        trade_date = results[0].trade_date
        lines = [f"🚨 **WALL STREET RISK & ANOMALY ALERT — {trade_date}** 🚨\n"]
        for row in results:
            badge = "🔴 **CRITICAL**" if row.anomaly_status == "CRITICAL_ANOMALY" else "🟠 **WARNING**"
            direction = "📈" if row.return_pct > 0 else "📉"
            lines.append(
                f"{badge} | {direction} **{row.ticker}** ({row.asset_sector})\n"
                f"• **Price:** `${row.price}` (`{row.return_pct}%`) | **Z-Score (Ret/Vol):** `{row.return_z_score_20d}` / `{row.volume_z_score_20d}`\n"
                f"• **Risk Profile:** Vol(20d): `{row.annualized_volatility_20d_pct}%` | Drawdown: `{row.drawdown_pct}%` | Beta: `{row.beta_50d}` | Sharpe: `{row.sharpe_ratio_20d}`\n"
            )
        message = "\n".join(lines)

    response = requests.post(WEBHOOK_URL, json={"content": message})
    response.raise_for_status()
    print("Alertas enviadas con éxito a Discord.")

if __name__ == "__main__":
    send_market_alerts()
