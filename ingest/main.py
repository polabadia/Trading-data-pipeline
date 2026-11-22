import extract as ext
import pandas as pd

url = "https://api.exchange.coinbase.com/products/BTC-USD/candles"
fetched = ext.dated_sequential_requests(url, start="2025-01-30T00:00:00Z", end="2026-12-12T00:00:00Z")

#print(fetched)

df = pd.DataFrame(
    fetched,
    columns=["time_epoch", "low", "high", "open", "close","volume"],
)

print(df)
'''
current_end = 0
for i in range(13):
    current_start = current_end
    current_end = current_start + 50
    print(pd.to_datetime(df["time_epoch"], unit="s").iloc[current_start:current_end])
    print("--------------------------------")
'''
print(df.duplicated().sum(axis=0))
#connection = duckdb.connect(database='warehouse/crypto.duckdb')
#connection.execute("CREATE SCHEMA IF NOT EXISTS raw")

#q = duckdb.query(f'SELECT * FROM read_json_auto("{fetched}")')

#print(fetched)


