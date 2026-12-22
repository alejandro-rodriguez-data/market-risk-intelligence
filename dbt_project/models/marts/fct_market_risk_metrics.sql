{{
    config(
        materialized='table',
        partition_by={
            "field": "trade_date",
            "data_type": "date",
            "granularity": "day"
        },
        cluster_by=["ticker", "anomaly_status"]
    )
}}

WITH base AS (
    SELECT * FROM {{ ref('stg_stock_prices') }}
),

sp500_benchmark AS (
    SELECT
        trade_date,
        daily_return AS market_return
    FROM base
    WHERE ticker = '^GSPC'
),

joined_market AS (
    SELECT
        b.*,
        m.market_return
    FROM base b
    LEFT JOIN sp500_benchmark m
        ON b.trade_date = m.trade_date
),

rolling_stats AS (
    SELECT
        trade_date,
        ticker,
        asset_sector,
        asset_type,
        open_price,
        high_price,
        low_price,
        close_price,
        volume,
        ROUND(daily_return * 100, 4) AS daily_return_pct,

        -- Medias móviles de precio (20, 50 y 200 días)
        ROUND(AVG(close_price) OVER (PARTITION BY ticker ORDER BY trade_date ROWS BETWEEN 19 PRECEDING AND CURRENT ROW), 2) AS sma_20d,
        ROUND(AVG(close_price) OVER (PARTITION BY ticker ORDER BY trade_date ROWS BETWEEN 49 PRECEDING AND CURRENT ROW), 2) AS sma_50d,
        ROUND(AVG(close_price) OVER (PARTITION BY ticker ORDER BY trade_date ROWS BETWEEN 199 PRECEDING AND CURRENT ROW), 2) AS sma_200d,

        -- Volatilidad histórica anualizada (ventana 20d y 50d)
        ROUND(STDDEV_SAMP(daily_return) OVER (PARTITION BY ticker ORDER BY trade_date ROWS BETWEEN 19 PRECEDING AND CURRENT ROW) * SQRT(252) * 100, 2) AS annualized_volatility_20d_pct,
        ROUND(STDDEV_SAMP(daily_return) OVER (PARTITION BY ticker ORDER BY trade_date ROWS BETWEEN 49 PRECEDING AND CURRENT ROW) * SQRT(252) * 100, 2) AS annualized_volatility_50d_pct,

        -- Pico histórico acumulado y Drawdown
        MAX(close_price) OVER (PARTITION BY ticker ORDER BY trade_date ROWS BETWEEN UNBOUNDED PRECEDING AND CURRENT ROW) AS running_peak_price,

        -- Estadísticos móviles 20d para Z-Score y Sharpe
        AVG(daily_return) OVER (PARTITION BY ticker ORDER BY trade_date ROWS BETWEEN 19 PRECEDING AND CURRENT ROW) AS avg_return_20d,
        STDDEV_SAMP(daily_return) OVER (PARTITION BY ticker ORDER BY trade_date ROWS BETWEEN 19 PRECEDING AND CURRENT ROW) AS std_return_20d,

        AVG(volume) OVER (PARTITION BY ticker ORDER BY trade_date ROWS BETWEEN 19 PRECEDING AND CURRENT ROW) AS avg_volume_20d,
        STDDEV_SAMP(volume) OVER (PARTITION BY ticker ORDER BY trade_date ROWS BETWEEN 19 PRECEDING AND CURRENT ROW) AS std_volume_20d,

        -- Beta móvil 50d vs S&P 500
        ROUND(
            SAFE_DIVIDE(
                COVAR_SAMP(daily_return, market_return) OVER (PARTITION BY ticker ORDER BY trade_date ROWS BETWEEN 49 PRECEDING AND CURRENT ROW),
                VAR_SAMP(market_return) OVER (PARTITION BY ticker ORDER BY trade_date ROWS BETWEEN 49 PRECEDING AND CURRENT ROW)
            ), 3
        ) AS beta_50d,

        daily_return,
        ingested_at
    FROM joined_market
),

final_metrics AS (
    SELECT
        trade_date,
        ticker,
        asset_sector,
        asset_type,
        close_price,
        volume,
        daily_return_pct,
        sma_20d,
        sma_50d,
        sma_200d,
        annualized_volatility_20d_pct,
        annualized_volatility_50d_pct,

        -- Drawdown actual (%)
        ROUND(SAFE_DIVIDE(close_price - running_peak_price, running_peak_price) * 100, 2) AS drawdown_pct,

        -- Ratio de Sharpe anualizado (ventana 20d, tasa libre de riesgo ~4.25% anual)
        ROUND(
            SAFE_DIVIDE((avg_return_20d * 252) - 0.0425, std_return_20d * SQRT(252)),
            2
        ) AS sharpe_ratio_20d,

        beta_50d,

        -- Z-Score de retorno de precio y volumen (20d)
        ROUND(SAFE_DIVIDE(daily_return - avg_return_20d, std_return_20d), 2) AS return_z_score_20d,
        ROUND(SAFE_DIVIDE(volume - avg_volume_20d, std_volume_20d), 2) AS volume_z_score_20d,

        ingested_at
    FROM rolling_stats
)

SELECT
    *,
    CASE
        WHEN ABS(return_z_score_20d) >= 2.5 OR volume_z_score_20d >= 3.0 THEN 'CRITICAL_ANOMALY'
        WHEN ABS(return_z_score_20d) >= 1.8 OR volume_z_score_20d >= 2.0 THEN 'WARNING'
        ELSE 'NORMAL'
    END AS anomaly_status
FROM final_metrics
