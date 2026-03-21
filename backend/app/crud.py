from sqlalchemy.orm import Session
from sqlalchemy import desc, func, case
from . import models, schemas
from decimal import Decimal
from datetime import datetime, date
from typing import List, Tuple, Optional

def get_transactions(db: Session, skip: int = 0, limit: int = 100):
    return db.query(models.Transaction).order_by(desc(models.Transaction.date), desc(models.Transaction.id)).offset(skip).limit(limit).all()

def create_transaction(db: Session, transaction: schemas.TransactionCreate, asset_name: str, fx_rate: Decimal, ils_value: Decimal):
    db_transaction = models.Transaction(
        ticker=transaction.ticker.upper(),
        asset_name=asset_name,
        type=transaction.type,
        shares=transaction.shares,
        price=transaction.price,
        currency=transaction.currency,
        fx_rate=fx_rate,
        ils_value=ils_value,
        commission=transaction.commission,
        tax=transaction.tax,
        date=transaction.date
    )
    db.add(db_transaction)
    db.commit()
    db.refresh(db_transaction)
    return db_transaction

def delete_transaction(db: Session, transaction_id: int):
    db_transaction = db.query(models.Transaction).filter(models.Transaction.id == transaction_id).first()
    if db_transaction:
        db.delete(db_transaction)
        db.commit()
    return db_transaction

def delete_all_transactions(db: Session) -> int:
    n = db.query(models.Transaction).delete()
    db.commit()
    return n

def upsert_stock_splits(
    db: Session,
    ticker: str,
    splits: List[Tuple[date, Decimal]],
    fetched_at: datetime,
) -> None:
    """Insert or update split rows for a ticker and refresh fetched_at on all its rows."""
    ticker_u = ticker.strip().upper()
    for split_date, ratio in splits:
        existing = (
            db.query(models.StockSplit)
            .filter(
                models.StockSplit.ticker == ticker_u,
                models.StockSplit.split_date == split_date,
            )
            .first()
        )
        if existing:
            existing.ratio = ratio
            existing.fetched_at = fetched_at
        else:
            db.add(
                models.StockSplit(
                    ticker=ticker_u,
                    split_date=split_date,
                    ratio=ratio,
                    fetched_at=fetched_at,
                )
            )
    db.query(models.StockSplit).filter(models.StockSplit.ticker == ticker_u).update(
        {models.StockSplit.fetched_at: fetched_at},
        synchronize_session=False,
    )
    db.commit()


def get_splits_cache_refreshed_at(db: Session, ticker: str) -> Optional[datetime]:
    key = f"splits_refreshed_{ticker.strip().upper()}"
    row = db.query(models.SystemMetadata).filter(models.SystemMetadata.key == key).first()
    if not row or not row.value:
        return None
    try:
        return datetime.fromisoformat(row.value)
    except (ValueError, TypeError):
        return None


def set_splits_cache_refreshed_at(db: Session, ticker: str, when: datetime) -> None:
    key = f"splits_refreshed_{ticker.strip().upper()}"
    row = db.query(models.SystemMetadata).filter(models.SystemMetadata.key == key).first()
    iso = when.replace(microsecond=0).isoformat()
    if row:
        row.value = iso
        row.last_updated = when
    else:
        db.add(models.SystemMetadata(key=key, value=iso))
    db.commit()


def get_setting_value(db: Session, key: str) -> Optional[str]:
    row = db.query(models.AppSetting).filter(models.AppSetting.key == key).first()
    return row.value if row else None


def set_setting_value(db: Session, key: str, value: str) -> None:
    row = db.query(models.AppSetting).filter(models.AppSetting.key == key).first()
    if row:
        row.value = value
    else:
        db.add(models.AppSetting(key=key, value=value))
    db.commit()


def list_tickers_for_kind(db: Session, list_kind: str) -> List[str]:
    rows = (
        db.query(models.TickerListEntry)
        .filter(models.TickerListEntry.list_kind == list_kind)
        .order_by(models.TickerListEntry.ticker)
        .all()
    )
    return [r.ticker.strip().upper() for r in rows]


def add_ticker_to_list(db: Session, list_kind: str, ticker: str) -> models.TickerListEntry:
    sym = ticker.strip().upper()
    existing = (
        db.query(models.TickerListEntry)
        .filter(
            models.TickerListEntry.list_kind == list_kind,
            models.TickerListEntry.ticker == sym,
        )
        .first()
    )
    if existing:
        return existing
    row = models.TickerListEntry(ticker=sym, list_kind=list_kind)
    db.add(row)
    db.commit()
    db.refresh(row)
    return row


def remove_ticker_from_list(db: Session, list_kind: str, ticker: str) -> bool:
    sym = ticker.strip().upper()
    q = db.query(models.TickerListEntry).filter(
        models.TickerListEntry.list_kind == list_kind,
        models.TickerListEntry.ticker == sym,
    )
    n = q.delete(synchronize_session=False)
    db.commit()
    return n > 0


def get_cash_balance(db: Session) -> Decimal:
    balance = db.query(
        func.sum(
            case(
                (models.Transaction.type.in_(["DEPOSIT", "SELL", "DIVIDEND", "INTEREST"]), models.Transaction.ils_value),
                else_=-models.Transaction.ils_value
            )
        )
    ).scalar() or Decimal('0')
    return balance
