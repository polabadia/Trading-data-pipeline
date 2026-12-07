WITH f_row AS (
        SELECT close_price
        FROM main_staging.stg_candles
        ORDER BY candle_at ASC
        LIMIT 1
),

-- First row should be deleted as it's daily return 
-- and log return are just filling values
lagged AS (
    SELECT candle_at, close_price, 
           LAG(close_price,1,close_price-1) OVER (ORDER BY candle_at ASC) AS previous,
      FROM main_staging.stg_candles
)


SELECT l.candle_at, (l.close_price - l.previous)/l.previous AS daily_return,
       LOG(l.close_price/l.previous) AS log_return,
       l.close_price/f.close_price AS cum_return
FROM lagged l, f_row f

