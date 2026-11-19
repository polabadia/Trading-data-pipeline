import duckdb
import requests
import pandas as pd
import functools


def sequential_requests(func):
    @functools.wraps(func)
    def wrapper(*args, **kwargs):
        pass


def fetch_data_from_api(api_url, timeout=10, granularity=3600, start=None, end=None):
    """
    Fetch data from the specified API URL.

    Args:
        api_url (str): The URL of the API endpoint.
        timeout (int): The timeout for the API request in seconds. Default is 10 seconds.
        granularity (int): The granularity of the data (in seconds), specifies 
        how many seconds a single candle covers. Optional.
        start (str): The start time for the data in ISO 8601 format. Optional.
        end (str): The end time for the data in ISO 8601 format. Optional

    Returns:
        dict: The JSON response from the API or an error message.
    """
    try:
        params = {
            "granularity": granularity,
            "start": start,
            "end": end
        }
        response = requests.get(api_url, params=params, timeout=timeout)
        response.raise_for_status()
        return response.json()
    except requests.exceptions.RequestException as e:
        return {"error": str(e)}  


def store_raw_data(data, table_name):
    connection = duckdb.connect(database='warehouse/crypto.duckdb')
    connection.execute("CREATE SCHEMA IF NOT EXISTS raw")



url = "https://api.exchange.coinbase.com/products/BTC-USD/candles"
fetched = fetch_data_from_api(url,start="2026-01-02T00:00:00Z", end="2026-01-07T00:00:00Z")

df = pd.DataFrame(
    fetched,
    columns=["time_epoch", "low", "high", "open", "close","volume"],
)

#print(df)
print(pd.to_datetime(df["time_epoch"], unit="s"))
#connection = duckdb.connect(database='warehouse/crypto.duckdb')
#connection.execute("CREATE SCHEMA IF NOT EXISTS raw")

#q = duckdb.query(f'SELECT * FROM read_json_auto("{fetched}")')

#print(fetched)