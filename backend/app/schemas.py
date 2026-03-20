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

class PortfolioSummary(BaseModel):
    positions: List[Position]
