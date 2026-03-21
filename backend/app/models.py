from decimal import Decimal
from sqlalchemy import Column, Integer, String, Numeric, Date, DateTime, UniqueConstraint, func
from sqlalchemy.orm import validates
from .database import Base

class Transaction(Base):
    __tablename__ = "transactions"

    id = Column(Integer, primary_key=True, index=True)
    ticker = Column(String, nullable=False, index=True)
    asset_name = Column(String, nullable=False)
    type = Column(String, nullable=False)  # BUY, SELL, DEPOSIT, WITHDRAW, DIVIDEND, INTEREST
    shares = Column(Numeric(18, 8, asdecimal=True), nullable=False)
    price = Column(Numeric(18, 4, asdecimal=True), nullable=False)
    currency = Column(String, nullable=False)
    fx_rate = Column(Numeric(18, 6, asdecimal=True), nullable=False)
    ils_value = Column(Numeric(18, 4, asdecimal=True), nullable=False)
    commission = Column(Numeric(18, 4, asdecimal=True), nullable=True)
    tax = Column(Numeric(18, 4, asdecimal=True), nullable=True)
    date = Column(Date, nullable=False)
    created_at = Column(DateTime, server_default=func.now())

    @validates("ticker")
    def validate_ticker(self, key, ticker):
        if ticker:
            return ticker.upper()
        return ticker

    @validates("type")
    def validate_type(self, key, transaction_type):
        allowed_types = {"BUY", "SELL", "DEPOSIT", "WITHDRAW", "DIVIDEND", "INTEREST"}
        if transaction_type.upper() not in allowed_types:
            raise ValueError(f"Invalid transaction type: {transaction_type}. Allowed: {allowed_types}")
        return transaction_type.upper()

class MarketPrice(Base):
    __tablename__ = "market_prices"

    id = Column(Integer, primary_key=True, index=True)
    ticker = Column(String, nullable=False, unique=True, index=True)
    price = Column(Numeric(18, 4, asdecimal=True), nullable=False)
    yesterday_close = Column(Numeric(18, 4, asdecimal=True), nullable=False)
    """Yahoo quote currency for price/yesterday_close (USD, ILA agorot for .TA, etc.)."""
    quote_currency = Column(String(8), nullable=True)
    last_updated = Column(DateTime, server_default=func.now(), onupdate=func.now())

class SystemMetadata(Base):
    __tablename__ = "system_metadata"

    key = Column(String, primary_key=True, index=True)
    value = Column(String, nullable=False)
    last_updated = Column(DateTime, server_default=func.now(), onupdate=func.now())

class PortfolioHistory(Base):
    __tablename__ = "portfolio_history"

    date = Column(Date, primary_key=True, index=True)
    total_value_ils = Column(Numeric(18, 4, asdecimal=True), nullable=False)
    # Realized + unrealized P&L (same accounting as portfolio summary), mark-to-market each day.
    total_pnl_ils = Column(Numeric(18, 4, asdecimal=True), nullable=False, default=Decimal("0"))


class AppSetting(Base):
    """Key-value app settings (e.g. default_sell_tax_rate)."""

    __tablename__ = "app_settings"

    key = Column(String, primary_key=True, index=True)
    value = Column(String, nullable=False)
    updated_at = Column(DateTime, server_default=func.now(), onupdate=func.now())


class TickerListEntry(Base):
    """User-curated ticker lists: favorites and watchlist."""

    __tablename__ = "ticker_list_entries"
    __table_args__ = (UniqueConstraint("ticker", "list_kind", name="uq_ticker_list_kind"),)

    id = Column(Integer, primary_key=True, index=True)
    ticker = Column(String, nullable=False, index=True)
    list_kind = Column(String, nullable=False, index=True)  # favorite | watchlist


class StockSplit(Base):
    """Yahoo-reported stock split factors (multiplicative, e.g. 2.0 = 2:1 forward)."""

    __tablename__ = "stock_splits"
    __table_args__ = (
        UniqueConstraint("ticker", "split_date", name="uq_stock_splits_ticker_date"),
    )

    id = Column(Integer, primary_key=True, index=True)
    ticker = Column(String, nullable=False, index=True)
    split_date = Column(Date, nullable=False)
    ratio = Column(Numeric(18, 8, asdecimal=True), nullable=False)
    fetched_at = Column(DateTime, nullable=False)
