from sqlalchemy import Column, Integer, String, Numeric, Date, DateTime, func
from sqlalchemy.orm import validates
from .database import Base

class Transaction(Base):
    __tablename__ = "transactions"

    id = Column(Integer, primary_key=True, index=True)
    ticker = Column(String, nullable=False, index=True)
    asset_name = Column(String, nullable=False)
    type = Column(String, nullable=False)  # BUY or SELL
    shares = Column(Numeric(18, 8, asdecimal=True), nullable=False)
    price = Column(Numeric(18, 4, asdecimal=True), nullable=False)
    currency = Column(String, nullable=False)
    fx_rate = Column(Numeric(18, 6, asdecimal=True), nullable=False)
    ils_value = Column(Numeric(18, 4, asdecimal=True), nullable=False)
    date = Column(Date, nullable=False)
    created_at = Column(DateTime, server_default=func.now())

    @validates("ticker")
    def validate_ticker(self, key, ticker):
        if ticker:
            return ticker.upper()
        return ticker
