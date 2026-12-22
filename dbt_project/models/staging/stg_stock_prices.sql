WITH raw_prices AS (
    SELECT
        trade_date,
        ticker,
        CASE
            WHEN ticker = '^GSPC' THEN 'S&P 500 Index'
            WHEN ticker = '^IXIC' THEN 'Nasdaq Composite'
            WHEN ticker IN ('AAPL', 'MSFT', 'NVDA', 'AMZN', 'GOOGL') THEN 'Big Tech'
            WHEN ticker IN ('JPM', 'GS') THEN 'Financials'
            ELSE 'Other'
        END AS asset_sector,
        CASE
            WHEN ticker IN ('^GSPC', '^IXIC') THEN 'Benchmark Index'
            ELSE 'Equity'
        END AS asset_type,
        ROUND(open_price, 4) AS open_price,
        ROUND(high_price, 4) AS high_price,
        ROUND(low_price, 4) AS low_price,
        ROUND(close_price, 4) AS close_price,
        volume,
        ingested_at
    FROM {{ source('raw_market_data', 'daily_stock_prices') }}
),

with_returns AS (
    SELECT
        *,
        LAG(close_price) OVER (PARTITION BY ticker ORDER BY trade_date) AS prev_close_price,
        SAFE_DIVIDE(
            close_price - LAG(close_price) OVER (PARTITION BY ticker ORDER BY trade_date),
            LAG(close_price) OVER (PARTITION BY ticker ORDER BY trade_date)
        ) AS daily_return,
        LN(
            SAFE_DIVIDE(
                close_price,
                LAG(close_price) OVER (PARTITION BY ticker ORDER BY trade_date)
            )
        ) AS log_return
    FROM raw_prices
)

SELECT * FROM with_returns
WHERE prev_close_price IS NOT NULL
