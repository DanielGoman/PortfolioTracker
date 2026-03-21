"""Tests for BUY/SELL daily OHLC price verification."""

from datetime import date
from decimal import Decimal
from unittest.mock import patch

import pytest

from app.services.transaction_validation import (
    TransactionPriceVerificationError,
    verify_buy_sell_price,
)


def test_verify_skips_deposit():
    verify_buy_sell_price("AAPL", "DEPOSIT", date(2024, 6, 1), Decimal("999"), "USD")


def test_verify_skips_cash_ticker():
    verify_buy_sell_price("CASH", "BUY", date(2024, 6, 1), Decimal("1"), "USD")


def test_verify_requires_ticker_for_buy():
    with pytest.raises(TransactionPriceVerificationError, match="Ticker is required"):
        verify_buy_sell_price("", "BUY", date(2024, 6, 1), Decimal("100"), "USD")


def test_verify_in_range_usd():
    with patch(
        "app.services.transaction_validation.MarketService.get_quote_currency",
        return_value="USD",
    ), patch(
        "app.services.transaction_validation.MarketService.get_daily_low_high",
        return_value=(Decimal("100"), Decimal("200")),
    ), patch(
        "app.services.transaction_validation.get_historical_fx",
        return_value=Decimal("3.5"),
    ):
        verify_buy_sell_price("AAPL", "BUY", date(2024, 6, 1), Decimal("150"), "USD")


def test_verify_in_range_ila_agorot_quote_ils():
    """15_000 agorot = 150 ILS; OHLC in shekels."""
    with patch(
        "app.services.transaction_validation.MarketService.get_quote_currency",
        return_value="ILS",
    ), patch(
        "app.services.transaction_validation.MarketService.get_daily_low_high",
        return_value=(Decimal("100"), Decimal("200")),
    ), patch(
        "app.services.transaction_validation.get_historical_fx",
        return_value=Decimal("1.0"),
    ):
        verify_buy_sell_price("EXAMPLE.TA", "BUY", date(2024, 6, 1), Decimal("15000"), "ILA")


def test_verify_in_range_ila_agorot_quote_ila_yahoo_units():
    """Yahoo ILA quote: OHLC and user price both in agorot (no ÷100)."""
    with patch(
        "app.services.transaction_validation.MarketService.get_quote_currency",
        return_value="ILA",
    ), patch(
        "app.services.transaction_validation.MarketService.get_daily_low_high",
        return_value=(Decimal("288700"), Decimal("300500")),
    ), patch(
        "app.services.transaction_validation.get_historical_fx",
        return_value=Decimal("1.0"),
    ):
        verify_buy_sell_price("ESLT.TA", "BUY", date(2026, 3, 21), Decimal("288900"), "ILA")


def test_verify_out_of_range():
    with patch(
        "app.services.transaction_validation.MarketService.get_quote_currency",
        return_value="USD",
    ), patch(
        "app.services.transaction_validation.MarketService.get_daily_low_high",
        return_value=(Decimal("100"), Decimal("120")),
    ), patch(
        "app.services.transaction_validation.get_historical_fx",
        return_value=Decimal("3.5"),
    ):
        with pytest.raises(TransactionPriceVerificationError, match="outside"):
            verify_buy_sell_price("AAPL", "SELL", date(2024, 6, 1), Decimal("150"), "USD")


def test_verify_missing_quote_currency():
    with patch(
        "app.services.transaction_validation.MarketService.get_quote_currency",
        return_value=None,
    ):
        with pytest.raises(TransactionPriceVerificationError, match="quote currency"):
            verify_buy_sell_price("AAPL", "BUY", date(2024, 6, 1), Decimal("100"), "USD")


def test_verify_missing_ohlc():
    with patch(
        "app.services.transaction_validation.MarketService.get_quote_currency",
        return_value="USD",
    ), patch(
        "app.services.transaction_validation.MarketService.get_daily_low_high",
        return_value=None,
    ):
        with pytest.raises(TransactionPriceVerificationError, match="No market OHLC"):
            verify_buy_sell_price("AAPL", "BUY", date(2024, 6, 1), Decimal("100"), "USD")


def test_create_transaction_returns_422_on_verification_error(client, test_db):
    from app.services.transaction_validation import TransactionPriceVerificationError

    with patch(
        "app.api.endpoints.transactions.verify_buy_sell_price",
        side_effect=TransactionPriceVerificationError("simulated rejection"),
    ):
        r = client.post(
            "/api/transactions/",
            json={
                "ticker": "AAPL",
                "type": "BUY",
                "shares": 1,
                "price": 150,
                "currency": "USD",
                "date": "2024-06-01",
            },
        )
    assert r.status_code == 422
    assert r.json()["detail"] == "simulated rejection"
