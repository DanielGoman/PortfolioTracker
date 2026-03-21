"""Stock split cache model and MarketService split ingestion."""

from datetime import date, datetime, timedelta
from decimal import Decimal
from unittest.mock import MagicMock, patch

import pandas as pd
import pytest

from .. import models
from ..database import run_sqlite_migrations
from ..services.market import MarketService


def test_stock_split_table_exists(test_db):
    from sqlalchemy import inspect

    run_sqlite_migrations()
    insp = inspect(test_db.get_bind())
    assert "stock_splits" in insp.get_table_names()


def test_fetch_and_upsert_inserts_ratio(test_db):
    mock_series = pd.Series([2.0], index=[pd.Timestamp("2020-06-01")])
    with patch("yfinance.Ticker") as MockTicker:
        inst = MagicMock()
        inst.splits = mock_series
        MockTicker.return_value = inst
        out = MarketService.fetch_splits_for_ticker(test_db, "AAPL")
        assert len(out) == 1
        assert out[0][0] == date(2020, 6, 1)
        assert out[0][1] == Decimal("2")
        warnings = MarketService.ensure_splits_cached(test_db, ["AAPL"], max_age_days=7)
        assert warnings == []

    row = test_db.query(models.StockSplit).filter(models.StockSplit.ticker == "AAPL").first()
    assert row is not None
    assert row.ratio == Decimal("2")


def test_stale_cache_refetches(test_db):
    old = datetime.utcnow() - timedelta(days=10)
    test_db.add(
        models.StockSplit(
            ticker="MSFT",
            split_date=date(2019, 1, 1),
            ratio=Decimal("2"),
            fetched_at=old,
        )
    )
    test_db.commit()

    calls = []

    def make_ticker(*_a, **_k):
        calls.append(1)
        inst = MagicMock()
        inst.splits = pd.Series([3.0], index=[pd.Timestamp("2021-01-01")])
        return inst

    with patch("yfinance.Ticker", side_effect=make_ticker):
        MarketService.ensure_splits_cached(test_db, ["MSFT"], max_age_days=7)

    assert len(calls) >= 1
    test_db.expire_all()
    r2021 = (
        test_db.query(models.StockSplit)
        .filter(
            models.StockSplit.ticker == "MSFT",
            models.StockSplit.split_date == date(2021, 1, 1),
        )
        .first()
    )
    assert r2021 is not None
    assert r2021.ratio == Decimal("3")


def test_fresh_cache_skips_yfinance(test_db):
    fresh = datetime.utcnow() - timedelta(days=1)
    test_db.add(
        models.StockSplit(
            ticker="GOOG",
            split_date=date(2022, 7, 15),
            ratio=Decimal("20"),
            fetched_at=fresh,
        )
    )
    test_db.commit()

    with patch("yfinance.Ticker") as MockTicker:
        MarketService.ensure_splits_cached(test_db, ["GOOG"], max_age_days=7)
        MockTicker.assert_not_called()
