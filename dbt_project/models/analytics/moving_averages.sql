
-- Averages from rows with a window size smaller than the specified (in 
-- this case, the first 23 rows) are not nulled out, so there are partial window
-- artifacts at the beginning of the series.

SELECT candle_at, AVG(close_price) OVER (
    ORDER BY candle_at ASC
    ROWS BETWEEN 24 PRECEDING AND CURRENT ROW) AS day_average
FROM main_staging.stg_candles