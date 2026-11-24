import pytest
import ingest.extract as ext


def test_fetch_data_from_urls():
    url = "https://api.exchange.coinbase.com/products/BTC-USD/candles"
    assert ext.fetch_data_from_api(url) is not None


def test_fetch_data_from_api_raises_request_errors(monkeypatch):
    error = ext.requests.exceptions.Timeout("request timed out")

    def raise_timeout(*args, **kwargs):
        raise error

    monkeypatch.setattr(ext.requests, "get", raise_timeout)

    with pytest.raises(ext.requests.exceptions.Timeout, match="request timed out"):
        ext.fetch_data_from_api("https://example.com")