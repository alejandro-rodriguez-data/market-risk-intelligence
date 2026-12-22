# 📈 Wall Street Market Risk & Anomaly Intelligence System

[![Daily Market Pipeline](https://github.com)](https://github.com)
![Warehouse](https://shields.io)
![Transformation](https://shields.io)
![Python](https://shields.io)

An end-to-end automated data engineering and quantitative risk analytics pipeline tracking major U.S. indices (**S&P 500**, **Nasdaq**) and leading mega-cap equities across **Technology** and **Financials** (`AAPL`, `MSFT`, `NVDA`, `JPM`, `GS`, `BAC`).

> 📂 **[View Latest Automated Daily Excel Risk Report](./reports/)** — Updated automatically Monday–Friday at market close by `github-actions[bot]`.

---

## 🎯 Business Problem & Impact
Standard retail market trackers focus exclusively on historical price charts, failing to alert portfolio managers when underlying risk regimes shift. This system automates daily post-market risk quantification—computing **Annualized Volatility, Maximum Drawdown, Sharpe Ratio, and Rolling Market Beta**—while isolating abnormal volume or price shocks (**Z-Score ≥ ±2.5σ**) and generating an executive risk report before the next trading session opens.

---

## 🏗️ Cloud Architecture & Data Flow

```text
[Yahoo Finance API] ──(yfinance / Python)──▶ [Google BigQuery: Raw Layer]
                                                    │ (Partitioned by trade_date, Clustered by ticker)
                                                    ▼
[Automated Excel Risk Report] ◀──(CI/CD Bot)── [dbt Core: SQL Transformations]
     (& Webhook Alerts)                             │ (20D/50D/200D Rolling Window Metrics + Data Tests)
                                                    ▼
                                          [Looker Studio / Tableau BI]
```

* **Data Ingestion:** Python (`yfinance`, `pandas`) extracting daily OHLCV market data.
* **Cloud Data Warehouse:** **Google BigQuery** (partitioned by `trade_date` and clustered by `ticker` and `anomaly_status` for query cost optimization).
* **Analytics Engineering:** **dbt Core** + Advanced SQL (20d, 50d, and 200d rolling window functions) with automated data quality tests.
* **Orchestration:** **GitHub Actions** scheduled Monday–Friday at **4:30 PM EST (21:30 UTC)** right after NYSE market close.
* **Automated Reporting & Alerting:** Automated daily Excel risk report generation committed to `reports/` plus Webhook notifications for statistical anomalies.

---

## 📊 Quantitative Risk Metrics & Anomaly Logic

| Metric | Formula / Window | Quantitative Purpose |
| :--- | :--- | :--- |
| **Rolling Moving Averages** | 20D, 50D, and 200D Simple Moving Averages (SMA) | Identifies short-, medium-, and long-term trend regimes. |
| **Annualized Volatility** | \(\sigma_{daily} \times \sqrt{252}\) (20D / 50D rolling) | Measures return dispersion and short-term volatility clustering. |
| **Maximum & Current Drawdown** | \((Close - Running\_Max) / Running\_Max\) | Tracks real-time peak-to-trough capital loss exposure. |
| **Rolling Sharpe Ratio (20D)** | \((R_{annualized} - 4.25\%) / \sigma_{annualized}\) | Evaluates risk-adjusted return against a 4.25% risk-free benchmark. |
| **Rolling Market Beta (50D)** | \(\text{COVAR\_SAMP}(R_i, R_{SP500}) / \text{VAR\_SAMP}(R_{SP500})\) | Quantifies systematic sensitivity relative to the S&P 500 (`^GSPC`). |
| **Anomaly Detection (Z-Score)** | \((X - \mu_{20D}) / \sigma_{20D}\) | Flags `WARNING` (\(\vert{}Z_{return}\vert{} \ge 1.8\) or \(Z_{volume} \ge 2.0\)) and `CRITICAL_ANOMALY` (\(\vert{}Z_{return}\vert{} \ge 2.5\) or \(Z_{volume} \ge 3.0\)). |

---

## ⚡ FinOps, Data Quality & Engineering Highlights
* **Query Cost Optimization (FinOps):** Raw and mart tables in BigQuery are **partitioned by `trade_date`** and **clustered by `ticker` and `anomaly_status`**, minimizing bytes scanned by downstream analytics queries.
* **Automated Data Governance (`dbt test`):** Enforces schema integrity (`not_null`, `unique`) and custom financial assertions prior to generating daily risk reports.
* **Idempotent Execution:** Safe re-runs in GitHub Actions without duplicating historical market records.

---

## 🚀 Repository Structure

```text
market-risk-intelligence/
├── .github/
│   └── workflows/
│       └── daily_market_pipeline.yml   # Automated CI/CD & daily NYSE close cron job
├── dbt_project/
│   ├── models/
│   │   ├── staging/                    # Data cleaning, sector mapping & log returns
│   │   └── marts/                      # Partitioned/clustered risk metrics & dbt tests
│   └── dbt_project.yml
├── reports/                            # Automated daily Excel risk reports (updated by CI/CD)
├── src/
│   ├── ingestion/
│   │   └── ingest_market_data.py       # Yahoo Finance -> BigQuery loader
│   └── alerts/
│       └── send_alerts.py              # Automated closing report & Z-score alerts
├── .gitignore
├── README.md
└── requirements.txt
```
