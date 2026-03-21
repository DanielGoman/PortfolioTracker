from decimal import Decimal

from fastapi import APIRouter, Depends, HTTPException
from sqlalchemy.orm import Session

from ... import crud, models, schemas
from ...currency import quote_native_to_ils_per_share
from ...database import SessionLocal
from ...services.market import MarketService, get_asset_name

router = APIRouter(prefix="/lists", tags=["lists"])


def get_db():
    db = SessionLocal()
    try:
        yield db
    finally:
        db.close()


def _row_for_ticker(db: Session, ticker: str) -> schemas.ListedTickerRow:
    sym = ticker.strip().upper()
    name = get_asset_name(sym)
    currency = MarketService.get_quote_currency(sym) or "USD"
    if currency == "ILS":
        currency = "ILA"

    mp = db.query(models.MarketPrice).filter(models.MarketPrice.ticker == sym).first()
    native = mp.price if mp else Decimal("0")
    native_y = mp.yesterday_close if mp else Decimal("0")

    fx_ticker = f"{currency}ILS=X" if currency not in ("ILS", "ILA") else None
    fxp = (
        db.query(models.MarketPrice).filter(models.MarketPrice.ticker == fx_ticker).first()
        if fx_ticker
        else None
    )
    fx_rate = fxp.price if fxp else Decimal("1.0")
    prev_fx = fxp.yesterday_close if fxp else Decimal("1.0")

    cur_ils = quote_native_to_ils_per_share(currency, native, fx_rate)
    yest_ils = quote_native_to_ils_per_share(currency, native_y, prev_fx)

    return schemas.ListedTickerRow(
        ticker=sym,
        name=name,
        currency=currency,
        current_price=cur_ils,
        day_change=cur_ils - yest_ils,
        yesterday_close=yest_ils,
    )


@router.get("/favorites", response_model=schemas.ListedTickersResponse)
def list_favorites(refresh: bool = False, db: Session = Depends(get_db)):
    tickers = crud.list_tickers_for_kind(db, "favorite")
    if refresh and tickers:
        MarketService.update_prices_cache(db, tickers, force=True)
    return schemas.ListedTickersResponse(items=[_row_for_ticker(db, t) for t in tickers])


@router.post("/favorites/{ticker}")
def add_favorite(ticker: str, db: Session = Depends(get_db)):
    crud.add_ticker_to_list(db, "favorite", ticker)
    return {"status": "ok", "ticker": ticker.strip().upper()}


@router.delete("/favorites/{ticker}")
def remove_favorite(ticker: str, db: Session = Depends(get_db)):
    ok = crud.remove_ticker_from_list(db, "favorite", ticker)
    if not ok:
        raise HTTPException(status_code=404, detail="Ticker not in favorites")
    return {"status": "ok"}


@router.get("/watchlist", response_model=schemas.ListedTickersResponse)
def list_watchlist(refresh: bool = False, db: Session = Depends(get_db)):
    tickers = crud.list_tickers_for_kind(db, "watchlist")
    if refresh and tickers:
        MarketService.update_prices_cache(db, tickers, force=True)
    return schemas.ListedTickersResponse(items=[_row_for_ticker(db, t) for t in tickers])


@router.post("/watchlist/{ticker}")
def add_watchlist(ticker: str, db: Session = Depends(get_db)):
    crud.add_ticker_to_list(db, "watchlist", ticker)
    return {"status": "ok", "ticker": ticker.strip().upper()}


@router.delete("/watchlist/{ticker}")
def remove_watchlist(ticker: str, db: Session = Depends(get_db)):
    ok = crud.remove_ticker_from_list(db, "watchlist", ticker)
    if not ok:
        raise HTTPException(status_code=404, detail="Ticker not on watchlist")
    return {"status": "ok"}
