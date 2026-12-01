from datetime import datetime, timezone
from unittest.mock import Mock

import pytest
import requests

import ingest.extract as ext


class FakeResponse:
    def __init__(self, payload, status_error=None):
        self.payload = payload
        self.status_error = status_error
        self.raise_for_status_called = False

    def raise_for_status(self):
        self.raise_for_status_called = True
        if self.status_error is not None:
            raise self.status_error

    def json(self):
        return self.payload


def test_fetch_data_from_api_returns_json_and_passes_parameters(monkeypatch):
    payload = [{"time": 1704067200}]
    response = FakeResponse(payload)
    get = Mock(return_value=response)
    monkeypatch.setattr(ext.requests, "get", get)

    result = ext.fetch_data_from_api(
        "https://example.com/candles",
        start="2024-01-01T00:00:00Z",
        end="2024-01-02T00:00:00Z",
        timeout=25,
    )

    assert result == payload
    assert response.raise_for_status_called is True
    get.assert_called_once_with(
        "https://example.com/candles",
        params={
            "granularity": 3600,
            "start": "2024-01-01T00:00:00Z",
            "end": "2024-01-02T00:00:00Z",
        },
        timeout=25,
    )


def test_fetch_data_from_api_passes_none_for_optional_dates(monkeypatch):
    response = FakeResponse([])
    get = Mock(return_value=response)
    monkeypatch.setattr(ext.requests, "get", get)

    assert ext.fetch_data_from_api("https://example.com/candles") == []
    get.assert_called_once_with(
        "https://example.com/candles",
        params={"granularity": 3600, "start": None, "end": None},
        timeout=10,
    )


def test_fetch_data_from_api_returns_error_for_request_exception(monkeypatch):
    error = requests.exceptions.Timeout("request timed out")
    get = Mock(side_effect=error)
    monkeypatch.setattr(ext.requests, "get", get)

    result = ext.fetch_data_from_api("https://example.com/candles")

    assert result == {"error": "request timed out"}


def test_fetch_data_from_api_returns_error_for_http_status(monkeypatch):
    error = requests.exceptions.HTTPError("404 Client Error")
    response = FakeResponse({}, status_error=error)
    monkeypatch.setattr(ext.requests, "get", Mock(return_value=response))

    result = ext.fetch_data_from_api("https://example.com/candles")

    assert result == {"error": "404 Client Error"}
    assert response.raise_for_status_called is True


def test_sequential_requests_fetches_and_flattens_each_chunk(monkeypatch):
    calls = []
    responses = [[1, 2], [3, 4]]

    def fake_fetch(api_url, start, end):
        calls.append((api_url, start, end))
        return responses[len(calls) - 1]

    monkeypatch.setattr(ext, "fetch_data_from_api", fake_fetch)

    result = ext.sequential_requests(
        "https://example.com/candles",
        nchunks=2,
        start="2024-01-01T00:00:00Z",
    )

    assert result == [1, 2, 3, 4]
    assert calls == [
        (
            "https://example.com/candles",
            datetime(2024, 1, 1, 0, 0, tzinfo=timezone.utc),
            datetime(2024, 1, 13, 12, 0, tzinfo=timezone.utc),
        ),
        (
            "https://example.com/candles",
            datetime(2024, 1, 13, 13, 0, tzinfo=timezone.utc),
            datetime(2024, 1, 26, 1, 0, tzinfo=timezone.utc),
        ),
    ]


def test_sequential_requests_with_zero_chunks_returns_empty_list(monkeypatch):
    fetch = Mock()
    monkeypatch.setattr(ext, "fetch_data_from_api", fetch)

    assert ext.sequential_requests(
        "https://example.com/candles",
        nchunks=0,
        start="2024-01-01T00:00:00Z",
    ) == []
    fetch.assert_not_called()


def test_dated_sequential_requests_fetches_in_300_candle_chunks(monkeypatch):
    calls = []

    def fake_fetch(api_url, start, end):
        calls.append((api_url, start, end))
        return [len(calls)]

    monkeypatch.setattr(ext, "fetch_data_from_api", fake_fetch)

    result = ext.dated_sequential_requests(
        "https://example.com/candles",
        start="2024-01-01T00:00:00Z",
        end="2024-01-14T00:00:00Z",
    )

    assert result == [1, 2]
    assert calls == [
        (
            "https://example.com/candles",
            datetime(2024, 1, 1, 0, 0, tzinfo=timezone.utc),
            datetime(2024, 1, 13, 12, 0, tzinfo=timezone.utc),
        ),
        (
            "https://example.com/candles",
            datetime(2024, 1, 13, 13, 0, tzinfo=timezone.utc),
            datetime(2024, 1, 14, 1, 0, tzinfo=timezone.utc),
        ),
    ]


def test_dated_sequential_requests_normalizes_offsets_to_utc(monkeypatch):
    calls = []

    def fake_fetch(api_url, start, end):
        calls.append((start, end))
        return []

    monkeypatch.setattr(ext, "fetch_data_from_api", fake_fetch)

    ext.dated_sequential_requests(
        "https://example.com/candles",
        start="2024-01-01T02:00:00+02:00",
        end="2024-01-01T03:00:00+02:00",
    )

    assert calls == [
        (
            datetime(2024, 1, 1, 0, 0, tzinfo=timezone.utc),
            datetime(2024, 1, 1, 1, 0, tzinfo=timezone.utc),
        )
    ]


def test_dated_sequential_requests_allows_equal_dates(monkeypatch):
    fetch = Mock()
    monkeypatch.setattr(ext, "fetch_data_from_api", fetch)

    result = ext.dated_sequential_requests(
        "https://example.com/candles",
        start="2024-01-01T00:00:00Z",
        end="2024-01-01T00:00:00Z",
    )

    assert result == []
    fetch.assert_not_called()


@pytest.mark.parametrize(
    ("start", "end"),
    [
        ("2024-01-01T00:00:00", "2024-01-01T01:00:00"),
        ("2024-01-01T00:00:00Z", "2024-01-01T01:00:00"),
        ("2024-01-01T00:00:00", "2024-01-01T01:00:00Z"),
    ],
)
def test_dated_sequential_requests_rejects_naive_dates(start, end):
    with pytest.raises(
        ValueError,
        match="Start and end dates must include a timezone",
    ):
        ext.dated_sequential_requests(
            "https://example.com/candles",
            start=start,
            end=end,
        )

def test_dated_sequential_requests_rejects_end_before_start():
    with pytest.raises(
        ValueError,
        match="End date must be greater than or equal to start date",
    ):
        ext.dated_sequential_requests(
            "https://example.com/candles",
            start="2024-01-02T00:00:00Z",
            end="2024-01-01T00:00:00Z",
        )


@pytest.mark.parametrize(
    ("start", "end"),
    [
        ("2099-01-01T00:00:00Z", "2099-01-01T01:00:00Z"),
        ("2099-01-01T00:00:00Z", "2099-01-02T00:00:00Z"),
        ("2024-01-01T00:00:00Z", "2099-01-01T00:00:00Z"),
    ],
)
def test_dated_sequential_requests_rejects_future_dates(start, end):
    with pytest.raises(
        ValueError,
        match="Start and end dates must be less than or equal to the current date",
    ):
        ext.dated_sequential_requests(
            "https://example.com/candles",
            start=start,
            end=end,
        )

