"""Auto-insert dividend transactions from yfinance when refreshing prices."""

from __future__ import annotations

import logging
from datetime import date
from decimal import Decimal
from typing import List

import pandas as pd
import yfinance as yf
from sqlalchemy.orm import Session

from .. import models
from ..currency import normalize_currency
from .market import MarketService, get_asset_name, get_historical_fx

logger = logging.getLogger(__name__)


def _shares_held_raw_before(db: Session, ticker: str, ex_date: date) -> Decimal:
    """BUY minus SELL shares for ticker strictly before ex_date (raw ledger)."""
    sym = (ticker or "").strip().upper()
    rows = (
        db.query(models.Transaction)
        .filter(
            models.Transaction.ticker == sym,
            models.Transaction.date < ex_date,
            models.Transaction.type.in_(["BUY", "SELL"]),
        )
        .order_by(models.Transaction.date, models.Transaction.id)
        .all()
    )
    s = Decimal("0")
    for t in rows:
        if t.type == "BUY":
            s += t.shares
        else:
            s -= t.shares
    return s if s > 0 else Decimal("0")


def _dividend_exists(db: Session, ticker: str, div_date: date) -> bool:
    sym = ticker.strip().upper()
    q = (
        db.query(models.Transaction)
        .filter(
            models.Transaction.ticker == sym,
            models.Transaction.type == "DIVIDEND",
            models.Transaction.date == div_date,
        )
        .first()
    )
    return q is not None


def _fetch_dividend_series(ticker: str):
    try:
        t = yf.Ticker(ticker.strip().upper())
        divs = t.dividends
        if divs is None or (hasattr(divs, "empty") and divs.empty):
            return None
        return divs
    except Exception as e:
        logger.warning("yfinance dividends fetch failed for %s: %s", ticker, e)
        return None


def sync_dividends_for_tickers(db: Session, tickers: List[str]) -> int:
    """
    For each equity ticker, insert DIVIDEND rows for Yahoo-reported cash dividends
    on dates where the user held shares and no dividend row exists yet.
    """
    to_add: List[models.Transaction] = []
    seen = set()
    for raw in tickers:
        sym = (raw or "").strip().upper()
        if not sym or sym == "CASH" or sym in seen:
            continue
        seen.add(sym)

        series = _fetch_dividend_series(sym)
        if series is None:
            continue

        asset_name = get_asset_name(sym)

        for idx, val in series.items():
            d = idx.date() if hasattr(idx, "date") else idx
            if not isinstance(d, date):
                continue
            if d > date.today():
                continue
            try:
                div_per_share = Decimal(str(float(val)))
            except (TypeError, ValueError):
                continue
            if div_per_share <= 0 or pd.isna(float(val)):
                continue

            if _dividend_exists(db, sym, d):
                continue

            shares = _shares_held_raw_before(db, sym, d)
            if shares <= 0:
                continue

            total_native = div_per_share * shares
            quote_raw = (MarketService.get_quote_currency(sym) or "USD").strip().upper()
            quote_ccy = normalize_currency(quote_raw)

            if quote_ccy in ("ILS", "NIS", "ILR"):
                ils_value = total_native
            elif quote_ccy == "ILA":
                ils_value = total_native / Decimal(100)
            else:
                fc = quote_raw if quote_raw else "USD"
                ils_value = total_native * get_historical_fx(fc, d)

            currency = "ILA"
            fx_rate = Decimal("1.0")
            price_store = ils_value * Decimal(100)

            to_add.append(
                models.Transaction(
                    ticker=sym,
                    asset_name=asset_name,
                    type="DIVIDEND",
                    shares=Decimal("1"),
                    price=price_store,
                    currency=currency,
                    fx_rate=fx_rate,
                    ils_value=ils_value,
                    commission=None,
                    tax=None,
                    date=d,
                )
            )

    for row in to_add:
        db.add(row)
    if to_add:
        db.commit()
    return len(to_add)
