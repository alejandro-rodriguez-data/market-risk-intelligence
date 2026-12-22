# 📈 U.S. Equity Risk & Anomaly Engine

[![Pipeline](https://img.shields.io/badge//GitHub_Actions-Automated_Daily--2088FF?logo=githubactions&logoColor=white)](https://github.com/actions)
![Warehouse](https://img.shields.io/badge//BigQuery-Partitioned_%26_Clustered--4285F4?logo=googlebigquery&logoColor=white)
![Transformation](https://img.shields.io/badge//dbt_Core-SQL_Window_Functions--FF694B?logo=dbt&logoColor=white)

Automated quantitative risk pipeline monitoring major U.S. benchmarks and mega-cap stocks. Generates daily institutional risk metrics and statistical outlier alerts after market close.

> 📊 **[View Live Looker Studio Dashboard](https://datastudio.google.com/reporting/3f06ac7a-ad83-42c3-b226-40f966489811)** | 📂 **[Latest Automated Risk Workbook](./reports/)**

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
