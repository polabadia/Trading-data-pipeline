-- First row should be deleted as it's daily return 
-- and log return are just filling values

WITH lagged AS (
    SELECT candle_at, close_price, 
           LAG(close_price,1,close_price-1) OVER (ORDER BY candle_at ASC) AS previous,
      FROM main_staging.stg_candles
)


SELECT candle_at, (close_price - previous)/previous AS daily_return,
        LOG(close_price/previous) AS log_return
FROM lagged

