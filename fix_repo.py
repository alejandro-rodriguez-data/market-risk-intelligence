import os, subprocess

if os.path.exists("extract_market_data.py"):
    os.remove("extract_market_data.py")

readme = """# 📈 U.S. Equity Risk & Anomaly Engine

[![Pipeline Status](https://github.com)](https://github.com)
![Cloud](https://shields.io)
![Transform](https://shields.io)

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
"""

with open("README.md", "w", encoding="utf-8") as f:
    f.write(readme)

subprocess.run(["git", "add", "-A"], check=True)
subprocess.run(["git", "commit", "-m", "docs: clean root files and format README"], check=True)
subprocess.run(["git", "push", "origin", "main"], check=True)
os.remove("fix_repo.py")
print("¡Listo! Repositorio actualizado y limpio.")
