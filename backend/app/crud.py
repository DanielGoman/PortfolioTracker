from sqlalchemy.orm import Session
from sqlalchemy import desc, func, case
from . import models, schemas
from decimal import Decimal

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
