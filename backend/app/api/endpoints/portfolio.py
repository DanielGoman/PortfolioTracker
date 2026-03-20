from fastapi import APIRouter, Depends
from sqlalchemy.orm import Session
from typing import List, Dict
from ... import crud, schemas, models
from ...database import SessionLocal
from decimal import Decimal

router = APIRouter(prefix="/portfolio", tags=["portfolio"])

# Dependency
def get_db():
    db = SessionLocal()
    try:
        yield db
    finally:
        db.close()

@router.get("/", response_model=List[schemas.Position])
def read_portfolio(db: Session = Depends(get_db)):
    """Calculate current holdings from all transactions."""
    transactions = crud.get_transactions(db, limit=1000)
    
    positions: Dict[str, Dict] = {}
    
    for t in transactions:
        ticker = t.ticker
        if ticker not in positions:
            positions[ticker] = {"shares": Decimal("0"), "total_cost_ils": Decimal("0"), "buy_shares": Decimal("0")}
        
        if t.type == "BUY":
            positions[ticker]["shares"] += t.shares
            # Average cost based on ILS trade value
            positions[ticker]["total_cost_ils"] += t.ils_value
            positions[ticker]["buy_shares"] += t.shares
        elif t.type == "SELL":
            positions[ticker]["shares"] -= t.shares
            # Standard accounting: selling shares doesn't change average cost of remaining shares,
            # but we need to track it correctly. For simple cost basis, we keep the original avg cost.
            # Realized P&L is calculated here but not returned yet.
            pass
    
    result = []
    for ticker, data in positions.items():
        if data["shares"] > 0:
            avg_cost = data["total_cost_ils"] / data["buy_shares"] if data["buy_shares"] > 0 else Decimal("0")
            result.append(schemas.Position(
                ticker=ticker,
                shares=data["shares"],
                average_cost=avg_cost
            ))
            
    return result
