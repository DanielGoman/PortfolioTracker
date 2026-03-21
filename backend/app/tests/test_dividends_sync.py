"""MKT-05: dividend auto-insert is idempotent for same ticker + ex-date."""

from datetime import date
from decimal import Decimal
from unittest.mock import patch

import pandas as pd
import pytest

from app import models
from app.services import dividends as dividends_mod


@pytest.fixture
def dividend_ex_date() -> date:
    return date(2020, 6, 15)


def _mock_series(dividend_ex_date: date) -> pd.Series:
    return pd.Series([0.42], index=[pd.Timestamp(dividend_ex_date)])


def test_sync_dividends_idempotent_no_dup_on_second_run(client, test_db, dividend_ex_date):
    """Calling sync twice must not insert two DIVIDEND rows for the same date."""
    d = dividend_ex_date
    client.post(
        "/api/transactions/",
        json={
            "ticker": "CASH",
            "type": "DEPOSIT",
            "shares": 1,
            "price": 5_000_000,
            "currency": "ILA",
            "date": "2019-06-01",
        },
    )
    with patch(
        "app.api.endpoints.transactions.market.get_historical_fx", return_value=Decimal("3.5")
    ):
        client.post(
            "/api/transactions/",
            json={
                "ticker": "TEST",
                "type": "BUY",
                "shares": 100,
                "price": "10",
                "currency": "USD",
                "date": "2020-01-01",
            },
        )

    series = _mock_series(d)
    with (
        patch.object(dividends_mod, "_fetch_dividend_series", return_value=series),
        patch.object(dividends_mod, "get_asset_name", return_value="Test Co"),
        patch.object(dividends_mod.MarketService, "get_quote_currency", return_value="USD"),
        patch.object(dividends_mod, "get_historical_fx", return_value=Decimal("3.5")),
    ):
        n1 = dividends_mod.sync_dividends_for_tickers(test_db, ["TEST"])
        n2 = dividends_mod.sync_dividends_for_tickers(test_db, ["TEST"])

    assert n1 == 1
    assert n2 == 0

    rows = (
        test_db.query(models.Transaction)
        .filter(
            models.Transaction.ticker == "TEST",
            models.Transaction.type == "DIVIDEND",
            models.Transaction.date == d,
        )
        .all()
    )
    assert len(rows) == 1
