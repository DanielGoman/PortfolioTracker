from datetime import date
from decimal import Decimal

from sqlalchemy.orm import Session

from .. import models


def cumulative_split_ratio(db: Session, ticker: str, txn_date: date, as_of: date) -> Decimal:
    """
    Product of Yahoo split ratios for splits strictly after the trade date and on/before as_of.
    """
    sym = (ticker or "").strip().upper()
    if not sym or sym == "CASH":
        return Decimal("1")

    rows = (
        db.query(models.StockSplit)
        .filter(
            models.StockSplit.ticker == sym,
            models.StockSplit.split_date > txn_date,
            models.StockSplit.split_date <= as_of,
        )
        .all()
    )
    prod = Decimal("1")
    for r in rows:
        prod *= r.ratio
    return prod


def effective_shares(raw_shares: Decimal, factor: Decimal) -> Decimal:
    return raw_shares * factor
