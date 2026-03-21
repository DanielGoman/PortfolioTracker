"""Transaction-level validation (e.g. price vs daily OHLC)."""

from datetime import date
from decimal import Decimal

from ..currency import normalize_currency
from .market import MarketService, get_historical_fx

_ILA = "ILA"


class TransactionPriceVerificationError(Exception):
    """Raised when a BUY/SELL price is outside the allowed daily range or data is missing."""

    def __init__(self, message: str):
        self.message = message
        super().__init__(message)


def verify_buy_sell_price(
    ticker: str,
    tx_type: str,
    trade_date: date,
    price: Decimal,
    currency: str,
) -> None:
    """
    Ensure BUY/SELL per-share price lies within Yahoo's session Low–High for trade_date.
    No-op for CASH, non-equity types, or types other than BUY/SELL.
    """
    t = tx_type.upper() if tx_type else ""
    if t not in ("BUY", "SELL"):
        return
    sym = ticker.strip().upper()
    if sym == "CASH":
        return
    if not sym:
        raise TransactionPriceVerificationError(
            "Ticker is required for BUY and SELL transactions."
        )

    quote_ccy = MarketService.get_quote_currency(sym)
    if not quote_ccy:
        raise TransactionPriceVerificationError(
            f"Could not determine quote currency for {sym}; cannot verify price."
        )

    bounds = MarketService.get_daily_low_high(sym, trade_date)
    if not bounds:
        raise TransactionPriceVerificationError(
            f"No market OHLC available for {sym} on {trade_date.isoformat()}."
        )

    low, high = bounds
    cur_raw = (currency or "USD").strip().upper()
    fx_quote = get_historical_fx(quote_ccy, trade_date)
    if fx_quote <= 0:
        raise TransactionPriceVerificationError(
            f"Invalid FX for quote currency {quote_ccy} on {trade_date.isoformat()}."
        )

    quote_ccy_u = (quote_ccy or "").strip().upper()
    # Yahoo .TA with currency ILA: OHLC is in agorot; user price is agorot — do not ÷100.
    if cur_raw == _ILA and quote_ccy_u == _ILA:
        price_in_quote = price
        cur_label = _ILA
    elif cur_raw == _ILA:
        fx_tx = Decimal("1.0")
        price_ils = (price / Decimal(100)) * fx_tx
        cur_label = _ILA
        price_in_quote = price_ils / fx_quote
    else:
        cur = normalize_currency(currency or "USD")
        fx_tx = get_historical_fx(cur, trade_date)
        price_ils = price * fx_tx
        cur_label = cur
        price_in_quote = price_ils / fx_quote

    if price_in_quote < low or price_in_quote > high:
        raise TransactionPriceVerificationError(
            f"Price {price_in_quote.quantize(Decimal('0.0001'))} {quote_ccy} is outside "
            f"the allowed range [{low} – {high}] {quote_ccy} for {sym} on {trade_date.isoformat()} "
            f"(from {price} {cur_label})."
        )
