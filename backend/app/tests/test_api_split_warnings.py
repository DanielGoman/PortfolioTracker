"""Portfolio split warnings and transaction view=adjusted (Phase 05-03)."""

from datetime import date, datetime
from decimal import Decimal
from unittest.mock import patch

from .. import models


def test_portfolio_includes_split_warnings_when_cache_fails(client, test_db):
    with patch(
        "app.api.endpoints.portfolio.MarketService.ensure_splits_cached",
        return_value=["Unable to refresh stock splits for XYZ."],
    ):
        r = client.get("/api/portfolio/")
    assert r.status_code == 200
    body = r.json()
    assert body.get("warnings") == ["Unable to refresh stock splits for XYZ."]


def test_transactions_adjusted_view_applies_split_factor(client, test_db):
    test_db.add(
        models.Transaction(
            ticker="ADJV",
            asset_name="Adj View",
            type="BUY",
            shares=Decimal("10"),
            price=Decimal("100"),
            currency="USD",
            fx_rate=Decimal("1"),
            ils_value=Decimal("1000"),
            date=date(2020, 1, 1),
        )
    )
    test_db.add(
        models.StockSplit(
            ticker="ADJV",
            split_date=date(2021, 1, 1),
            ratio=Decimal("2"),
            fetched_at=datetime.utcnow(),
        )
    )
    test_db.commit()

    with patch("app.api.endpoints.transactions.MarketService.ensure_splits_cached", return_value=[]):
        raw = client.get("/api/transactions/?view=raw")
        adj = client.get("/api/transactions/?view=adjusted")
    assert raw.status_code == 200
    assert adj.status_code == 200
    raw_row = next(x for x in raw.json() if x["ticker"] == "ADJV")
    adj_row = next(x for x in adj.json() if x["ticker"] == "ADJV")
    assert Decimal(str(raw_row["shares"])) == Decimal("10")
    assert Decimal(str(adj_row["shares"])) == Decimal("20")
    assert Decimal(str(adj_row["price"])) == Decimal("50")
