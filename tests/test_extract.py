import pytest
import extract as ext


def test_fetch_data_from_urls():
    url = "https://api.exchange.coinbase.com/products/BTC-USD/candles"
    assert ext.fetch_data_from_api(url) is not None