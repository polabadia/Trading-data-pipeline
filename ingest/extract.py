import duckdb
import requests
import pandas as pd
from datetime import datetime, timedelta, timezone



def fetch_data_from_api(api_url, start=None, end=None,timeout=10):
    """
    Fetch data from coinbase API for the specified date range. Each request can fetch a maximum of 300 candles,
    so multiple requests may be needed for larger date ranges, this problem is handled by the sequential_requests
    and dated_sequential_requests functions. Each candle covers an hour for now.


    Args:
        api_url (str): The URL of the API endpoint.
        start (str): The start time for the data in ISO 8601 format. Optional.
        end (str): The end time for the data in ISO 8601 format. Optional
        timeout (int): The timeout for the API request in seconds. Default is 10 seconds.

    Returns:
        dict: The JSON response from the API or an error message.
    """
    try:
        params = {
            "granularity": 3600,
            "start": start,
            "end": end
        }
        response = requests.get(api_url, params=params, timeout=timeout)
        response.raise_for_status()
        return response.json()
    except requests.exceptions.RequestException as e:
        return {"error": str(e)}  


def sequential_requests(api_url, nchunks, start):
    """
    Fetch data from the API in sequential requests based on the specified number of chunks and start date.

    Args:
        api_url (str): The URL of the API endpoint.
        nchunks (int): The number of chunks to fetch.
        start (str): The start date in ISO 8601 format.

    Returns:
        list: A list of JSON responses from the API for each request.
    """
    all_candles = []
    start_dt = datetime.fromisoformat(start.replace("Z", "+00:00"))
    current_end = start_dt - timedelta(hours=1)
    for i in range(nchunks):
        current_start = current_end + timedelta(hours=1)
        current_end = current_start + timedelta(hours=300)
        chunk = fetch_data_from_api(api_url, current_start, current_end)
        all_candles.extend(chunk)
    return all_candles


def dated_sequential_requests(api_url, start, end):
    """
    Fetch data from the API in sequential requests based on the specified date range.

    Args:
        api_url (str): The URL of the API endpoint.
        start_date (str): The start date in ISO 8601 format.
        end_date (str): The end date in ISO 8601 format.

    Returns:
        list: A list of JSON responses from the API for each request.
    """
    MAX_CANDLES = 300
    all_candles = []
    start_dt = datetime.fromisoformat(start.replace("Z", "+00:00"))
    end_dt = datetime.fromisoformat(end.replace("Z", "+00:00"))

    if start_dt.tzinfo is None or end_dt.tzinfo is None:
        raise ValueError("Start and end dates must include a timezone.")
    start_dt = start_dt.astimezone(timezone.utc)
    end_dt = end_dt.astimezone(timezone.utc)
    now = datetime.now(timezone.utc)

    if end_dt < start_dt:
        raise ValueError("End date must be greater than or equal to start date.")
    if end_dt > now or start_dt > now:
        raise ValueError("Start and end dates must be less than or equal to the current date.")
    diff_in_hours = (end_dt - start_dt).total_seconds() / 3600

    current_end = start_dt - timedelta(hours=1)
    for remaining in range(0, int(diff_in_hours), MAX_CANDLES):
        chunk_size = min(MAX_CANDLES, diff_in_hours - remaining)
        current_start = current_end + timedelta(hours=1)
        current_end = current_start + timedelta(hours=chunk_size)
        chunk = fetch_data_from_api(api_url, current_start, current_end)
        all_candles.extend(chunk)
    return all_candles
