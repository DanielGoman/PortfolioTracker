"""Split-adjusted portfolio history (Phase 05-02)."""

from datetime import date, datetime, timedelta
from decimal import Decimal
from unittest.mock import patch

from sqlalchemy.orm import Session

from .. import models
from ..services.history import HistoryService


def test_recalculate_history_respects_stock_split(test_db: Session):
    day1 = date.today() - timedelta(days=3)
    day2 = date.today() - timedelta(days=2)
    day3 = date.today() - timedelta(days=1)

    test_db.add(
        models.Transaction(
            ticker="CASH",
            asset_name="Cash",
            type="DEPOSIT",
            shares=Decimal("0"),
            price=Decimal("1000000"),
            currency="ILA",
            fx_rate=Decimal("1.0"),
            ils_value=Decimal("10000"),
            date=day1,
        )
    )
    test_db.add(
        models.Transaction(
            ticker="AAPL",
            asset_name="Apple",
            type="BUY",
            shares=Decimal("10"),
            price=Decimal("150"),
            currency="USD",
            fx_rate=Decimal("3.5"),
            ils_value=Decimal("5250"),
            date=day2,
        )
    )
    test_db.add(
        models.StockSplit(
            ticker="AAPL",
            split_date=day3,
            ratio=Decimal("2"),
            fetched_at=datetime.utcnow(),
        )
    )
    test_db.commit()

    last = date.today()
    mock_prices = {
        day1: {"AAPL": Decimal("145")},
        day2: {"AAPL": Decimal("150")},
        day3: {"AAPL": Decimal("150")},
        last: {"AAPL": Decimal("160")},
    }
    mock_fx = {
        day1: {"USD": Decimal("3.4"), "ILS": Decimal("1.0"), "ILA": Decimal("1.0")},
        day2: {"USD": Decimal("3.5"), "ILS": Decimal("1.0"), "ILA": Decimal("1.0")},
        day3: {"USD": Decimal("3.5"), "ILS": Decimal("1.0"), "ILA": Decimal("1.0")},
        last: {"USD": Decimal("3.6"), "ILS": Decimal("1.0"), "ILA": Decimal("1.0")},
    }

    with patch("app.services.market.MarketService.ensure_splits_cached", return_value=[]), patch(
        "app.services.market.MarketService.get_historical_prices_batch"
    ) as mock_get_prices, patch(
        "app.services.market.MarketService.get_historical_fx_batch"
    ) as mock_get_fx:
        mock_get_prices.return_value = mock_prices
        mock_get_fx.return_value = mock_fx
        HistoryService.recalculate_history(test_db)

    history = test_db.query(models.PortfolioHistory).order_by(models.PortfolioHistory.date).all()
    by_date = {h.date: h for h in history}
    # After split (day3 onward), 20 adj. shares at 150 * 3.5 = 5250 / share ILS... mkt 20*150*3.5 = 10500, cash 4750 => 15250
    h3 = by_date[day3]
    assert h3.total_value_ils == Decimal("15250")
    # unrealized 10500 - 5250 = 5250; realized 0
    assert h3.total_pnl_ils == Decimal("5250")
