import duckdb
import requests
import pandas as pd
from datetime import datetime, timedelta



            



def fetch_data_from_api(api_url, start=None, end=None):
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
            "granularity": 3600,
            "start": start,
            "end": end
        }
        response = requests.get(api_url, params=params, timeout=10)
        response.raise_for_status()
        return response.json()
    except requests.exceptions.RequestException as e:
        return {"error": str(e)}  


def sequential_requests(api_url, start, end=None):
    """
    Fetch data from the API in sequential requests based on the specified date range.

    Args:
        api_url (str): The URL of the API endpoint.
        start_date (str): The start date in ISO 8601 format.
        end_date (str): The end date in ISO 8601 format.
        granularity (int): The granularity of the data (in seconds). Default is 3600 seconds.

    Returns:
        list: A list of JSON responses from the API for each request.
    """
    all_candles = []
    start_dt = datetime.fromisoformat(start.replace("Z", "+00:00"))
    #end_dt = datetime.fromisoformat(end.replace("Z", "+00:00"))
    #diff_in_hours = (end_dt - start_dt).total_seconds / 3600

    #TODO: queda fer la divisió euclideana de diff_hours entre 300
    #TODO: acabar d'encadenar bé els chunks
    current_end = start_dt - timedelta(hours=1)
    for i in range(5):
        current_start = current_end + timedelta(hours=1)
        current_end = current_start + timedelta(hours=300)
        chunk = fetch_data_from_api(api_url, current_start, current_end)
        all_candles.extend(chunk)
    return all_candles

def store_raw_data(data, table_name):
    connection = duckdb.connect(database='warehouse/crypto.duckdb')
    connection.execute("CREATE SCHEMA IF NOT EXISTS raw")



url = "https://api.exchange.coinbase.com/products/BTC-USD/candles"
fetched = sequential_requests(url,start= "2025-01-11T00:00:00Z")

#print(fetched)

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


