import extract as ext
import loading as ld
import pandas as pd
import duckdb

url = "https://api.exchange.coinbase.com/products/BTC-USD/candles"
fetched = ext.dated_sequential_requests(url, start="2025-01-30T00:00:00Z", end="2025-02-27T00:00:00Z")


ld.drop_table(schema="raw", table="candles", db_path='warehouse/crypto.duckdb')

ld.load_raw_data_to_duckdb(fetched, db_path='warehouse/crypto.duckdb')

with duckdb.connect('warehouse/crypto.duckdb') as connection:
    #result_raw = connection.execute("SELECT * FROM raw.candles").fetchall()
    #df = pd.DataFrame(result_raw, columns=["time_epoch", "low" , "high", "open","close", "volume"])

    result_clean = connection.execute("SELECT candle_at, daily_return FROM (SELECT candle_at, close_price, " \
    "LAG(close_price,1,close_price) OVER (ORDER BY candle_at ASC) AS previous, (close_price - previous)/previous AS daily_return " \
    "FROM main_staging.stg_candles ORDER BY candle_at)").fetchall()
    df1 = pd.DataFrame(result_clean, columns=["candle_at","daily_return"])
    print(df1.head(50))


