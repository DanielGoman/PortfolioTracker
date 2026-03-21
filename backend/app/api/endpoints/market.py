from typing import List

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
