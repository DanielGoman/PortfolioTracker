from typing import List, Optional

from fastapi import APIRouter, Query

from ... import schemas
from ...services.market import MarketService

router = APIRouter(prefix="/market", tags=["market"])


@router.get("/search", response_model=List[schemas.SymbolSearchResult])
def search_symbols(
    q: str = Query("", max_length=80, description="Ticker or company name fragment"),
    limit: int = Query(15, ge=1, le=25),
) -> List[schemas.SymbolSearchResult]:
    rows = MarketService.search_symbols(q, limit)
    return [schemas.SymbolSearchResult(**r) for r in rows]


@router.get("/quote-currency")
def quote_currency(ticker: str = Query(..., min_length=1, max_length=32)) -> dict:
    """Yahoo quote currency for the symbol (e.g. USD, ILS). ILA kept as reported by Yahoo when applicable."""
    sym = ticker.strip().upper()
    c: Optional[str] = MarketService.get_quote_currency(sym)
    return {"ticker": sym, "currency": (c or "").strip().upper()}
