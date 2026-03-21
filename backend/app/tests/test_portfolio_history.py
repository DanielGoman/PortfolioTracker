import pytest
from datetime import date, timedelta
from decimal import Decimal
from unittest.mock import patch
from sqlalchemy.orm import Session
from .. import models
from ..services.history import HistoryService

def test_recalculate_history_basic(test_db: Session):
    # Setup test data
    # 1. Deposit 10,000 ILS on day 1
    # 2. Buy 10 AAPL at 150 USD on day 2 (FX: 3.5 ILS/USD)
    # 3. Market moves: AAPL 160 USD on day 3 (FX: 3.6 ILS/USD)
    
    day1 = date.today() - timedelta(days=2)
    day2 = date.today() - timedelta(days=1)
    day3 = date.today()
    
    # Day 1: Deposit
    test_db.add(models.Transaction(
        ticker="CASH", asset_name="Cash", type="DEPOSIT",
        shares=Decimal("0"), price=Decimal("1000000"),
        currency="ILA", fx_rate=Decimal("1.0"), ils_value=Decimal("10000"),
        date=day1
    ))
    
    # Day 2: Buy AAPL
    # Cost = 10 * 150 * 3.5 = 5250 ILS
    test_db.add(models.Transaction(
        ticker="AAPL", asset_name="Apple", type="BUY", 
        shares=Decimal("10"), price=Decimal("150"), 
        currency="USD", fx_rate=Decimal("3.5"), ils_value=Decimal("5250"),
        date=day2
    ))
    test_db.commit()
    
    # Mock Market Data
    mock_prices = {
        day1: {"AAPL": Decimal("145")},
        day2: {"AAPL": Decimal("150")},
        day3: {"AAPL": Decimal("160")}
    }
    
    mock_fx = {
        day1: {"USD": Decimal("3.4"), "ILS": Decimal("1.0"), "ILA": Decimal("1.0")},
        day2: {"USD": Decimal("3.5"), "ILS": Decimal("1.0"), "ILA": Decimal("1.0")},
        day3: {"USD": Decimal("3.6"), "ILS": Decimal("1.0"), "ILA": Decimal("1.0")},
    }
    
    with patch("app.services.market.MarketService.get_historical_prices_batch") as mock_get_prices, \
         patch("app.services.market.MarketService.get_historical_fx_batch") as mock_get_fx:
        
        mock_get_prices.return_value = mock_prices
        mock_get_fx.return_value = mock_fx
        
        # Run recalculation
        HistoryService.recalculate_history(test_db)
        
        # Verify History Points
        history = test_db.query(models.PortfolioHistory).order_by(models.PortfolioHistory.date).all()
        assert len(history) == 3
        
        # Day 1: Just Cash (10,000 ILS)
        assert history[0].date == day1
        assert history[0].total_value_ils == Decimal("10000")
        assert history[0].total_pnl_ils == Decimal("0")

        # Day 2: Cash (4750) + AAPL (10 * 150 * 3.5 = 5250) = 10000 ILS
        # Wait, if I bought AAPL on day 2, at EOD I have 10 AAPL and 4750 cash.
        # Market price on day 2 is 150, FX is 3.5. Total value = 4750 + 10*150*3.5 = 10000.
        assert history[1].date == day2
        assert history[1].total_value_ils == Decimal("10000")
        assert history[1].total_pnl_ils == Decimal("0")

        # Day 3: Cash (4750) + AAPL (10 * 160 * 3.6 = 5760) = 10510 ILS;
        # unrealized = 5760 - 5250 = 510 (avg cost 525 ILS/share from day-2 BUY)
        assert history[2].date == day3
        assert float(history[2].total_value_ils) == 10510.0
        assert float(history[2].total_pnl_ils) == 510.0

def test_recalculate_history_empty(test_db: Session):
    HistoryService.recalculate_history(test_db)
    history = test_db.query(models.PortfolioHistory).all()
    assert len(history) == 0


def test_recalculate_history_ila_ta_agorot_prices(test_db: Session):
    """Historical batch prices for ILA equities are agorot; value must be in shekels."""
    day1 = date.today() - timedelta(days=1)
    day2 = date.today()
    test_db.add(
        models.Transaction(
            ticker="CASH",
            asset_name="Cash",
            type="DEPOSIT",
            shares=Decimal("0"),
            price=Decimal("500000"),
            currency="ILA",
            fx_rate=Decimal("1.0"),
            ils_value=Decimal("5000"),
            date=day1,
        )
    )
    test_db.add(
        models.Transaction(
            ticker="TEST.TA",
            asset_name="Test",
            type="BUY",
            shares=Decimal("1"),
            price=Decimal("200000"),
            currency="ILA",
            fx_rate=Decimal("1.0"),
            ils_value=Decimal("2000"),
            date=day1,
        )
    )
    test_db.commit()

    mock_prices = {
        day1: {"TEST.TA": Decimal("200000")},
        day2: {"TEST.TA": Decimal("210000")},
    }
    mock_fx = {
        day1: {"ILA": Decimal("1.0"), "ILS": Decimal("1.0")},
        day2: {"ILA": Decimal("1.0"), "ILS": Decimal("1.0")},
    }

    with patch(
        "app.services.market.MarketService.get_historical_prices_batch"
    ) as mock_get_prices, patch(
        "app.services.market.MarketService.get_historical_fx_batch"
    ) as mock_get_fx, patch(
        "app.services.market.MarketService.ensure_splits_cached", return_value=[]
    ):
        mock_get_prices.return_value = mock_prices
        mock_get_fx.return_value = mock_fx
        HistoryService.recalculate_history(test_db)

    history = test_db.query(models.PortfolioHistory).order_by(models.PortfolioHistory.date).all()
    assert len(history) == 2
    # day1: cash 3000 + position 2000 (200000 agorot → 2000 ILS)
    assert history[0].total_value_ils == Decimal("5000")
    # day2: cash 3000 + 2100
    assert history[1].total_value_ils == Decimal("5100")
    assert history[1].total_pnl_ils == Decimal("100")
