"""Split-adjusted portfolio holdings (Phase 05-02)."""

from datetime import date, datetime
from decimal import Decimal
from unittest.mock import patch

from .. import models
from ..services.split_adjustment import cumulative_split_ratio


def test_cumulative_split_ratio_no_splits(test_db):
    assert cumulative_split_ratio(test_db, "ZZZ", date(2020, 1, 1), date(2025, 1, 1)) == Decimal("1")


def test_cumulative_split_ratio_forward_and_reverse(test_db):
    test_db.add(
        models.StockSplit(
            ticker="SPL",
            split_date=date(2021, 6, 1),
            ratio=Decimal("2"),
            fetched_at=datetime.utcnow(),
        )
    )
    test_db.add(
        models.StockSplit(
            ticker="SPL",
            split_date=date(2022, 1, 1),
            ratio=Decimal("0.5"),
            fetched_at=datetime.utcnow(),
        )
    )
    test_db.commit()
    assert cumulative_split_ratio(test_db, "SPL", date(2021, 1, 1), date(2021, 12, 31)) == Decimal("2")
    assert cumulative_split_ratio(test_db, "SPL", date(2021, 1, 1), date(2022, 6, 1)) == Decimal("1")
    assert cumulative_split_ratio(test_db, "CASH", date(2020, 1, 1), date(2025, 1, 1)) == Decimal("1")


def test_portfolio_doubles_shares_after_two_for_one_split(client, test_db):
    test_db.add(
        models.Transaction(
            ticker="SPLT",
            asset_name="Split Co",
            type="BUY",
            shares=Decimal("10"),
            price=Decimal("100"),
            currency="USD",
            fx_rate=Decimal("3.5"),
            ils_value=Decimal("3500"),
            date=date(2020, 1, 1),
        )
    )
    test_db.add(
        models.StockSplit(
            ticker="SPLT",
            split_date=date(2021, 6, 1),
            ratio=Decimal("2"),
            fetched_at=datetime.utcnow(),
        )
    )
    test_db.add(
        models.MarketPrice(
            ticker="SPLT",
            price=Decimal("50"),
            yesterday_close=Decimal("48"),
            quote_currency="USD",
        )
    )
    test_db.add(
        models.MarketPrice(
            ticker="USDILS=X",
            price=Decimal("3.6"),
            yesterday_close=Decimal("3.5"),
        )
    )
    test_db.commit()

    with patch("app.api.endpoints.portfolio.MarketService.ensure_splits_cached", return_value=[]):
        r = client.get("/api/portfolio/")
    assert r.status_code == 200
    data = r.json()
    pos = next(p for p in data["positions"] if p["ticker"] == "SPLT")
    assert Decimal(str(pos["shares"])) == Decimal("20")
    assert pos["split_adjusted"] is True
    # Cost 3500 ILS over 20 adj. shares => 175 ILS/share
    assert Decimal(str(pos["average_cost"])) == Decimal("175")
