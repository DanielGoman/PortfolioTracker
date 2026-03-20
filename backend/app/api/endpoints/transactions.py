from fastapi import APIRouter, Depends, HTTPException, status
from sqlalchemy.orm import Session
from typing import List
from ... import crud, schemas, models
from ...database import SessionLocal
from ...services import market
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
def read_transactions(skip: int = 0, limit: int = 100, db: Session = Depends(get_db)):
    transactions = crud.get_transactions(db, skip=skip, limit=limit)
    return transactions

@router.post("/", response_model=schemas.Transaction)
def create_transaction(transaction: schemas.TransactionCreate, db: Session = Depends(get_db)):
    # 1. Asset Name (Fetch if missing)
    asset_name = transaction.asset_name
    if not asset_name:
        asset_name = market.get_asset_name(transaction.ticker)
    
    # 2. FX Rate (Fetch if non-ILS)
    fx_rate = transaction.fx_rate
    if not fx_rate:
        if transaction.currency == "ILS":
            fx_rate = Decimal("1.0")
        else:
            fx_rate = market.get_historical_fx(transaction.currency, transaction.date)
    
    # 3. Calculate ILS value
    # Value at time of trade = price * shares * fx_rate
    ils_value = transaction.price * transaction.shares * fx_rate
    
    return crud.create_transaction(db, transaction, asset_name, fx_rate, ils_value)

@router.delete("/{transaction_id}")
def delete_transaction(transaction_id: int, db: Session = Depends(get_db)):
    db_transaction = crud.delete_transaction(db, transaction_id)
    if not db_transaction:
        raise HTTPException(status_code=404, detail="Transaction not found")
    return {"status": "success", "id": transaction_id}
