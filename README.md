# 📈 Wall Street Market Risk & Anomaly Intelligence System

An end-to-end automated data engineering and quantitative risk analytics pipeline tracking major U.S. indices (**S&P 500**, **Nasdaq**) and leading mega-cap equities across Technology and Financials.

## 🏗️ Architecture & Tech Stack
* **Data Ingestion:** Python (`yfinance`, `pandas`) extracting daily OHLCV market data.
* **Cloud Data Warehouse:** **Google BigQuery** (partitioned by `trade_date` and clustered by `ticker` and `anomaly_status` for query cost optimization).
* **Analytics Engineering:** **dbt Core** + Advanced SQL (20d, 50d, and 200d rolling window functions) with automated data quality tests.
* **Orchestration:** **GitHub Actions** scheduled Monday–Friday at **4:30 PM EST (21:30 UTC)** right after NYSE market close.
* **Automated Alerting:** Python Webhook integration dispatching daily risk snapshots and statistical anomaly alerts to Discord/Slack.
* **BI & Visualization:** Looker Studio / Tableau Public connected directly to BigQuery marts.

## 📊 Quantitative Risk Metrics & Anomaly Logic
* **Rolling Moving Averages:** 20-day, 50-day, and 200-day Simple Moving Averages (`SMA`).
* **Annualized Historical Volatility:** Rolling 20-day and 50-day standard deviation of daily returns scaled by \(\sqrt{252}\).
* **Maximum & Current Drawdown:** Real-time percentage decline from the cumulative running peak price.
* **Rolling Sharpe Ratio (20d):** Risk-adjusted return annualized against a 4.25% risk-free benchmark rate.
* **Rolling Market Beta (50d):** Covariance of asset returns relative to S&P 500 (`^GSPC`) variance (`COVAR_SAMP / VAR_SAMP`).
* **Statistical Anomaly Detection (Z-Score):** Flags `WARNING` (\(\vert{}Z_{return}\vert{} \ge 1.8\) or \(Z_{volume} \ge 2.0\)) and `CRITICAL_ANOMALY` (\(\vert{}Z_{return}\vert{} \ge 2.5\) or \(Z_{volume} \ge 3.0\)).

## 🚀 Repository Structure
```text
├── .github/workflows/
│   └── daily_market_pipeline.yml   # Automated CI/CD & daily NYSE close cron job
├── dbt_project/
│   ├── models/
│   │   ├── staging/                # Data cleaning, sector mapping & log returns
│   │   └── marts/                  # Partitioned/clustered risk metrics & dbt tests
│   └── dbt_project.yml
├── src/
│   ├── ingestion/
│   │   └── ingest_market_data.py   # Yahoo Finance -> BigQuery loader
│   └── alerts/
│       └── send_alerts.py          # Automated closing report & Z-score alerts
└── requirements.txt
```
