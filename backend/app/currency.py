"""Fiat currency normalization (USD + ILA agorot; ILS/NIS/ILR as legacy shekel major on input)."""

from decimal import Decimal
from typing import FrozenSet

# Create accepts USD, ILA (agorot), or ILS (legacy major — converted to ILA in TransactionCreate).
ALLOWED_FIAT: FrozenSet[str] = frozenset({"USD", "ILA", "ILS"})

# Legacy codes meaning shekel major unit (not agorot)
_ILS_MAJOR_ALIASES = frozenset({"ILR", "NIS"})


def normalize_currency(code: str) -> str:
    """Uppercase, trim; map NIS/ILR to ILS (major shekels). ILA is left as ILA."""
    u = (code or "").strip().upper()
    if u in _ILS_MAJOR_ALIASES:
        return "ILS"
    return u


def validate_fiat_currency(code: str) -> str:
    """Normalize and ensure only USD, ILA, or ILS (legacy)."""
    n = normalize_currency(code)
    if n not in ALLOWED_FIAT:
        raise ValueError("Currency must be USD, ILA, or ILS (legacy major shekels)")
    return n


def quote_native_to_ils_per_share(
    currency: str, native_price: Decimal, fx_to_ils: Decimal
) -> Decimal:
    """
    Per-share quote from Yahoo/cache → ILS (shekels) per share for portfolio math.

    - ILA: native is agorot (100 = ₪1), matches .TA listings and stored txn prices.
    - ILS: native is major shekels per share.
    - Other (e.g. USD): native * fx_to_ils (e.g. USD/ILS rate).
    """
    cu = (currency or "").strip().upper()
    if cu == "ILA":
        return (native_price / Decimal(100)) * fx_to_ils
    # ILS, USD, etc.: native major units × FX to ILS
    return native_price * fx_to_ils
