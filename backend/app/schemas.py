from pydantic import BaseModel, field_validator, model_validator
from decimal import Decimal
from datetime import date, datetime
from typing import Any, Optional, List

from .currency import normalize_currency, validate_fiat_currency


class TransactionBase(BaseModel):
    ticker: Optional[str] = None
    asset_name: Optional[str] = None
    type: str  # BUY, SELL, DEPOSIT, WITHDRAW, DIVIDEND, INTEREST
    shares: Decimal
    price: Decimal
    currency: str = "USD"
    fx_rate: Optional[Decimal] = None
    commission: Optional[Decimal] = None
    tax: Optional[Decimal] = None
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

    @model_validator(mode="after")
    def normalize_cashflow_ticker(self) -> "TransactionCreate":
        t = (self.type or "").upper()
        if t in ("DEPOSIT", "WITHDRAW"):
            tick = (self.ticker or "").strip().upper() or "CASH"
            object.__setattr__(self, "ticker", tick)
        return self

    @model_validator(mode="after")
    def validate_equity_fields(self) -> "TransactionCreate":
        t = (self.type or "").upper()
        if t in ("BUY", "SELL"):
            if not (self.ticker or "").strip():
                raise ValueError("Ticker is required for BUY and SELL")
            if self.shares is None or self.shares <= 0:
                raise ValueError("Shares must be positive for BUY and SELL")
        if t in ("DEPOSIT", "WITHDRAW", "DIVIDEND", "INTEREST"):
            object.__setattr__(self, "shares", Decimal("1.0"))
        return self

    @field_validator("currency")
    @classmethod
    def currency_usd_ila_or_legacy_ils(cls, v: str) -> str:
        return validate_fiat_currency(v)

class Transaction(TransactionBase):
    id: int
    ticker: str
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
    is_favorite: bool = False
    on_watchlist: bool = False

class PortfolioSummary(BaseModel):
    total_value_ils: Decimal
    unrealized_pnl_ils: Decimal
    realized_pnl_ils: Decimal
    total_pnl_ils: Decimal
    day_change_ils: Decimal
    day_change_pct: Decimal
    cash_balance_ils: Decimal
    # Net external funding: sum(DEPOSIT ils) − sum(WITHDRAW ils).
    invested_capital_ils: Decimal
    # Gross cash flows (ILS), for UI breakdowns.
    total_deposits_ils: Decimal = Decimal("0")
    total_withdrawals_ils: Decimal = Decimal("0")


class StockDetailResponse(BaseModel):
    ticker: str
    name: str = ""
    exchange: str = ""
    industry: str = ""
    sector: str = ""
    country: str = ""
    quote_currency: str = ""
    current_price: Optional[Decimal] = None
    previous_close: Optional[Decimal] = None
    day_change: Optional[Decimal] = None
    day_change_pct: Optional[Decimal] = None
    market_cap: Optional[Decimal] = None
    week_52_high: Optional[Decimal] = None
    week_52_low: Optional[Decimal] = None
    description: str = ""
    is_favorite: bool = False
    on_watchlist: bool = False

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


class SettingsResponse(BaseModel):
    default_sell_tax_rate: Decimal = Decimal("0")


class SettingsUpdate(BaseModel):
    default_sell_tax_rate: Optional[Decimal] = None


class ListedTickerRow(BaseModel):
    ticker: str
    name: str
    currency: str
    current_price: Decimal
    day_change: Decimal
    yesterday_close: Decimal


class ListedTickersResponse(BaseModel):
    items: List[ListedTickerRow]
