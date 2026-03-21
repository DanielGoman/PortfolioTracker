import json
from unittest.mock import MagicMock, patch

from app.services.market import MarketService


def test_search_symbols_filters_equity_etf():
    payload = {
        "quotes": [
            {"symbol": "AAPL", "quoteType": "EQUITY", "longname": "Apple Inc.", "exchDisp": "NASDAQ"},
            {"symbol": "BTC-USD", "quoteType": "CRYPTOCURRENCY", "shortname": "Bitcoin"},
            {"symbol": "SPY", "quoteType": "ETF", "shortname": "SPDR S&P 500", "exchange": "PCX"},
        ]
    }
    mock_resp = MagicMock()
    mock_resp.read.return_value = json.dumps(payload).encode()
    mock_ctx = MagicMock()
    mock_ctx.__enter__.return_value = mock_resp
    mock_ctx.__exit__.return_value = False

    with patch("app.services.market.urllib.request.urlopen", return_value=mock_ctx):
        out = MarketService.search_symbols("test", limit=10)
    assert len(out) == 2
    assert out[0]["symbol"] == "AAPL"
    assert out[1]["symbol"] == "SPY"


def test_market_search_api(client, test_db):
    fake = [{"symbol": "MSFT", "name": "Microsoft Corporation", "exchange": "NASDAQ"}]
    with patch.object(MarketService, "search_symbols", return_value=fake):
        r = client.get("/api/market/search?q=msft")
    assert r.status_code == 200
    data = r.json()
    assert data == [
        {"symbol": "MSFT", "name": "Microsoft Corporation", "exchange": "NASDAQ"}
    ]


def test_api_search_endpoint(client, test_db):
    """REQ API-01: canonical GET /api/search (not only /api/market/search)."""
    fake = [{"symbol": "MSFT", "name": "Microsoft Corporation", "exchange": "NASDAQ"}]
    with patch.object(MarketService, "search_symbols", return_value=fake):
        r = client.get("/api/search?q=msft")
    assert r.status_code == 200
    assert r.json() == [
        {"symbol": "MSFT", "name": "Microsoft Corporation", "exchange": "NASDAQ"}
    ]
