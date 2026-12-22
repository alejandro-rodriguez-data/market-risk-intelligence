# 📈 U.S. Equity Risk & Anomaly Engine

[![Pipeline Status](https://github.com/actions/workflows/daily_market_pipeline.yml/badge.svg)](https://github.com/actions)
![Warehouse](https://shields.io/BigQuery-Partitioned_%26_Clustered-4285F4)
![Transformation](https://shields.io/dbt_Core-SQL_Window_Functions-FF694B)

Automated quantitative risk pipeline monitoring major U.S. benchmarks and mega-cap stocks. Generates daily institutional risk metrics and statistical outlier alerts after market close.

> 📂 **[Latest Automated Risk Workbook](./reports/)** — Updated every trading day via GitHub Actions.

---

## 🏗️ System Architecture

```text
[Yahoo Finance API] ──(Python)──▶ [BigQuery Raw Layer]
                                        │ (Partitioned by date, Clustered by ticker)
                                        ▼
[Excel Risk Report] ◀──(CI/CD)── [dbt Core SQL Models]
                                        │ (Rolling 20D/50D/200D Metrics + Data Tests)
                                        ▼
                                 [BI Visualization]
```

## 📊 Quantitative Methodology
* **Rolling Volatility:** 20-day and 50-day annualized return dispersion (`STDDEV * SQRT(252)`).
* **Market Beta (50D):** Asset covariance against S&P 500 variance (`COVAR_SAMP / VAR_SAMP`).
* **Drawdown & Sharpe:** Peak-to-trough capital decline and 20-day risk-adjusted return.
* **Z-Score Outliers:** Flags abnormal price swings (`|Z| >= 1.8`) or volume spikes (`Z >= 2.0`).

## ⚡ Engineering & FinOps Highlights
* **Cost Control:** BigQuery tables are partitioned by date and clustered by ticker to minimize query scan bytes.
* **Data Quality:** Automated `dbt test` checks enforce schema integrity prior to report generation.

## 🚀 Project Layout

```text
market-risk-intelligence/
├── .github/workflows/   # Scheduled NYSE close automation
├── dbt_project/         # Staging & mart SQL transformations
├── reports/             # Automated daily Excel outputs
├── src/
│   ├── ingestion/       # Market data extraction to BigQuery
│   └── alerts/          # Risk report & alert dispatchers
├── README.md
└── requirements.txt
```
