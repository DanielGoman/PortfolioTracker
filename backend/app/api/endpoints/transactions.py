from datetime import date

from fastapi import APIRouter, Depends, HTTPException, status
from sqlalchemy.orm import Session
from typing import List
from ... import crud, schemas, models
from ...database import SessionLocal
from ...services import market
from ...services.history import HistoryService
from ...services.market import MarketService
from ...services.split_adjustment import cumulative_split_ratio
from ...services.transaction_validation import (
    verify_buy_sell_price,
    TransactionPriceVerificationError,
)
from decimal import Decimal

router = APIRouter(prefix="/transactions", tags=["transactions"])

# Dependency
def get_db():
    db = SessionLocal()
    try:
        yield db
    finally:
        db.close()

@router.get("/", response_model=List[schemas.Transaction])
def read_transactions(
    skip: int = 0,
    limit: int = 100,
    view: str = "raw",
    db: Session = Depends(get_db),
):
    v = (view or "raw").strip().lower()
    if v not in ("raw", "adjusted"):
        v = "raw"
    rows = crud.get_transactions(db, skip=skip, limit=limit)
    if v == "raw":
        return rows

    today = date.today()
    equity = sorted(
        {t.ticker.upper() for t in rows if t.ticker and t.ticker.upper() != "CASH"}
    )
    MarketService.ensure_splits_cached(db, equity)

    out: List[schemas.Transaction] = []
    for t in rows:
        if t.type not in ("BUY", "SELL") or (t.ticker or "").upper() == "CASH":
            out.append(schemas.Transaction.model_validate(t))
            continue
        f = cumulative_split_ratio(db, t.ticker, t.date, today)
        base = schemas.Transaction.model_validate(t)
        if f == Decimal("1"):
            out.append(base)
            continue
        adj_s = t.shares * f
        adj_p = (t.price / f) if f != 0 else t.price
        out.append(base.model_copy(update={"shares": adj_s, "price": adj_p}))
    return out

@router.post("/", response_model=schemas.Transaction)
def create_transaction(transaction: schemas.TransactionCreate, db: Session = Depends(get_db)):
    try:
        verify_buy_sell_price(
            transaction.ticker,
            transaction.type,
            transaction.date,
            transaction.price,
            transaction.currency,
        )

        # 1. Asset Name (Fetch if missing)
        asset_name = transaction.asset_name
        if not asset_name:
            if transaction.ticker.upper() == "CASH":
                asset_name = "Cash"
            else:
                asset_name = market.get_asset_name(transaction.ticker)

        # 2. FX Rate (ILA agorot: fx 1.0; USD: historical to ILS)
        fx_rate = transaction.fx_rate
        if not fx_rate:
            if transaction.currency == "ILA":
                fx_rate = Decimal("1.0")
            else:
                fx_rate = market.get_historical_fx(transaction.currency, transaction.date)

        # 3. ILS value (shekels): ILA price is agorot → divide by 100
        calc_shares = transaction.shares
        if transaction.type in ["DEPOSIT", "WITHDRAW"]:
            # Amount is always the total in `price`; ignore shares so UI mistakes don't multiply cash.
            calc_shares = Decimal("1.0")
        elif transaction.type in ["DIVIDEND", "INTEREST"] and calc_shares == 0:
            calc_shares = Decimal("1.0")

        if transaction.currency == "ILA":
            ils_value = (transaction.price / Decimal(100)) * calc_shares * fx_rate
        else:
            ils_value = transaction.price * calc_shares * fx_rate

        db_transaction = crud.create_transaction(db, transaction, asset_name, fx_rate, ils_value)
        
        # 4. Update Portfolio History
        HistoryService.recalculate_history(db)
        
        return db_transaction
    except TransactionPriceVerificationError as e:
        raise HTTPException(status_code=422, detail=e.message)
    except Exception as e:
        import traceback
        print(f"ERROR creating transaction: {e}")
        print(traceback.format_exc())
        raise HTTPException(status_code=500, detail=str(e))

@router.delete("/all")
def delete_all_transactions(db: Session = Depends(get_db)):
    """Remove every transaction and clear portfolio history."""
    deleted = crud.delete_all_transactions(db)
    HistoryService.recalculate_history(db)
    return {"status": "success", "deleted": deleted}

@router.delete("/{transaction_id}")
def delete_transaction(transaction_id: int, db: Session = Depends(get_db)):
    db_transaction = crud.delete_transaction(db, transaction_id)
    if not db_transaction:
        raise HTTPException(status_code=404, detail="Transaction not found")
    
    # Update Portfolio History
    HistoryService.recalculate_history(db)
    
    return {"status": "success", "id": transaction_id}
