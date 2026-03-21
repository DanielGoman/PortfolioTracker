from fastapi import APIRouter, Depends, HTTPException
from sqlalchemy.orm import Session

from ... import models, schemas
from ...database import SessionLocal
from ...services.market import MarketService

router = APIRouter(prefix="/stock", tags=["stock"])


def get_db():
    db = SessionLocal()
    try:
        yield db
    finally:
        db.close()


@router.get("/{ticker}", response_model=schemas.StockDetailResponse)
def read_stock_detail(ticker: str, db: Session = Depends(get_db)):
    sym = (ticker or "").strip().upper()
    if not sym or sym == "CASH":
        raise HTTPException(status_code=400, detail="Invalid ticker")
    raw = MarketService.fetch_stock_detail(sym)
    fav = (
        db.query(models.TickerListEntry)
        .filter(
            models.TickerListEntry.ticker == sym,
            models.TickerListEntry.list_kind == "favorite",
        )
        .first()
    )
    wl = (
        db.query(models.TickerListEntry)
        .filter(
            models.TickerListEntry.ticker == sym,
            models.TickerListEntry.list_kind == "watchlist",
        )
        .first()
    )
    raw["is_favorite"] = fav is not None
    raw["on_watchlist"] = wl is not None
    return schemas.StockDetailResponse.model_validate(raw)
