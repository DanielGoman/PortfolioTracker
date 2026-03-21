from fastapi import APIRouter, Depends, HTTPException, status
from sqlalchemy.orm import Session
from typing import List
from ... import crud, schemas, models
from ...database import SessionLocal
from ...services import market
from ...services.history import HistoryService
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
    try:
        # 1. Asset Name (Fetch if missing)
        asset_name = transaction.asset_name
        if not asset_name:
            if transaction.ticker.upper() == "CASH":
                asset_name = "Cash"
            else:
                asset_name = market.get_asset_name(transaction.ticker)
        
        # 2. FX Rate (Fetch if non-ILS)
        fx_rate = transaction.fx_rate
        if not fx_rate:
            if transaction.currency == "ILS":
                fx_rate = Decimal("1.0")
            else:
                fx_rate = market.get_historical_fx(transaction.currency, transaction.date)
        
        # 3. Calculate ILS value
        # For non-asset transactions (DEPOSIT, WITHDRAW, DIVIDEND, INTEREST), 
        # shares might be 0 or 1, and price is the total amount.
        # For BUY/SELL, it's price * shares.
        calc_shares = transaction.shares
        if transaction.type in ["DEPOSIT", "WITHDRAW", "DIVIDEND", "INTEREST"] and calc_shares == 0:
            calc_shares = Decimal("1.0")
            
        ils_value = transaction.price * calc_shares * fx_rate
        
        db_transaction = crud.create_transaction(db, transaction, asset_name, fx_rate, ils_value)
        
        # 4. Update Portfolio History
        HistoryService.recalculate_history(db)
        
        return db_transaction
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
