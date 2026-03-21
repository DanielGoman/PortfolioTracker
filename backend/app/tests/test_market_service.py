import pytest
from sqlalchemy.orm import Session
from ..services.market import MarketService
from .. import models
from unittest.mock import patch, MagicMock
from decimal import Decimal
from datetime import datetime, timedelta

def test_fetch_live_prices_mock(test_db):
    # Mock yf.Tickers
    with patch("yfinance.Tickers") as mock_tickers:
        mock_aapl = MagicMock()
        # Mock fast_info as a dict-like object
        mock_aapl.fast_info = {
            "last_price": 150.0,
            "previous_close": 145.0,
            "currency": "USD",
        }

        mock_tickers.return_value.tickers = {"AAPL": mock_aapl}

        prices = MarketService.fetch_live_prices(["AAPL"])
        assert "AAPL" in prices
        assert prices["AAPL"]["price"] == Decimal("150.0")
        assert prices["AAPL"]["yesterday_close"] == Decimal("145.0")
        assert prices["AAPL"]["quote_currency"] == "USD"

def test_update_prices_cache(test_db: Session):
    with patch.object(MarketService, "fetch_live_prices") as mock_fetch:
        mock_fetch.return_value = {
            "AAPL": {
                "price": Decimal("150.0"),
                "yesterday_close": Decimal("145.0"),
                "quote_currency": "USD",
            }
        }
        
        # First call should succeed
        success = MarketService.update_prices_cache(test_db, ["AAPL"])
        assert success is True
        
        # Verify db
        db_price = test_db.query(models.MarketPrice).filter(models.MarketPrice.ticker == "AAPL").first()
        assert db_price is not None
        assert db_price.price == Decimal("150.0")
        
        # Verify metadata
        last_refresh = test_db.query(models.SystemMetadata).filter(models.SystemMetadata.key == "last_market_refresh").first()
        assert last_refresh is not None
        
        # Second call within 15s should fail (rate limited)
        success_2 = MarketService.update_prices_cache(test_db, ["AAPL"])
        assert success_2 is False
        
        # Call with force should succeed
        success_3 = MarketService.update_prices_cache(test_db, ["AAPL"], force=True)
        assert success_3 is True

def test_fetch_fx_rate(test_db):
    with patch.object(MarketService, "fetch_live_prices") as mock_fetch:
        mock_fetch.return_value = {
            "USDILS=X": {"price": Decimal("3.65"), "yesterday_close": Decimal("3.60")}
        }
        
        rate = MarketService.fetch_fx_rate("USD")
        assert rate["price"] == Decimal("3.65")
        assert rate["yesterday_close"] == Decimal("3.60")
