from pydantic import BaseModel, Field
from decimal import Decimal
from datetime import date, datetime
from typing import Optional, List

class TransactionBase(BaseModel):
    ticker: str
    asset_name: Optional[str] = None
    type: str  # BUY, SELL, DEPOSIT, WITHDRAW, DIVIDEND, INTEREST
    shares: Decimal
    price: Decimal
    currency: str = "USD"
    fx_rate: Optional[Decimal] = None
    date: date

class TransactionCreate(TransactionBase):
    pass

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
