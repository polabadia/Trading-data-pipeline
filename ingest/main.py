import extract as ext
import pandas as pd

url = "https://api.exchange.coinbase.com/products/BTC-USD/candles"
fetched = ext.dated_sequential_requests(url, start="2025-01-30T00:00:00Z", end="2026-11-01T00:00:00Z")

#print(fetched)

df = pd.DataFrame(
    fetched,
    columns=["time_epoch", "low", "high", "open", "close","volume"],
)

print(df)
print(df.duplicated().sum(axis=0))



