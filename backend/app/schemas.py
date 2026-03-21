from pydantic import BaseModel, field_validator, model_validator
from decimal import Decimal
from datetime import date, datetime
from typing import Any, Optional, List

from .currency import normalize_currency, validate_fiat_currency


class TransactionBase(BaseModel):
    ticker: str
    asset_name: Optional[str] = None
    type: str  # BUY, SELL, DEPOSIT, WITHDRAW, DIVIDEND, INTEREST
    shares: Decimal
    price: Decimal
    currency: str = "USD"
    fx_rate: Optional[Decimal] = None
    date: date

    @field_validator("currency", mode="before")
    @classmethod
    def currency_normalize_aliases(cls, v):
        if v is None:
            return "USD"
        return normalize_currency(str(v))


class TransactionCreate(TransactionBase):
    @model_validator(mode="before")
    @classmethod
    def legacy_ils_major_to_ila_agorot(cls, data: Any) -> Any:
        """ILS on POST means shekel major unit; store as ILA agorot (price × 100)."""
        if not isinstance(data, dict):
            return data
        cur_in = data.get("currency")
        if cur_in is None:
            return data
        cur = normalize_currency(str(cur_in))
        if cur == "ILS":
            data = dict(data)
            data["currency"] = "ILA"
            p = data.get("price")
            if p is not None:
                data["price"] = Decimal(str(p)) * Decimal(100)
        return data

    @field_validator("currency")
    @classmethod
    def currency_usd_ila_or_legacy_ils(cls, v: str) -> str:
        return validate_fiat_currency(v)

class Transaction(TransactionBase):
    id: int
    asset_name: str
    fx_rate: Decimal
    ils_value: Decimal
    created_at: datetime

    class Config:
        from_attributes = True

class CashBalance(BaseModel):
    balance_ils: Decimal

class Position(BaseModel):
    ticker: str
    shares: Decimal
    average_cost: Decimal
    current_price: Decimal
    market_value: Decimal
    unrealized_pnl: Decimal
    day_change: Decimal
    # True when shares are split-adjusted (all non-cash equity rows from this API).
    split_adjusted: bool = False

class PortfolioSummary(BaseModel):
    total_value_ils: Decimal
    unrealized_pnl_ils: Decimal
    realized_pnl_ils: Decimal
    total_pnl_ils: Decimal
    day_change_ils: Decimal
    day_change_pct: Decimal
    cash_balance_ils: Decimal

class PortfolioResponse(BaseModel):
    summary: PortfolioSummary
    positions: List[Position]
    warnings: List[str] = []

class PortfolioHistoryPoint(BaseModel):
    date: date
    total_value_ils: Decimal
    total_pnl_ils: Decimal

    class Config:
        from_attributes = True

class PortfolioHistoryResponse(BaseModel):
    points: List[PortfolioHistoryPoint]
    # First BUY date; % chart uses NAV on/after this day as baseline (avoids cash-only pre-invested days).
    pct_baseline_date: Optional[date] = None


class SymbolSearchResult(BaseModel):
    symbol: str
    name: str
    exchange: str = ""
