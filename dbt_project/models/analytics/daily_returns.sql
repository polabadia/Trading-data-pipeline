SELECT candle_at, daily_return
FROM (SELECT candle_at, close_price, LAG(close_price,1,close_price) OVER (ORDER BY candle_at ASC) AS previous,
    (close_price - previous)/previous AS daily_return
FROM main_staging.stg_candles)

