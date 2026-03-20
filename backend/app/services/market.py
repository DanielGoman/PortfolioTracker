import yfinance as yf
from datetime import datetime, timedelta
from decimal import Decimal
import pandas as pd

def get_asset_name(ticker: str) -> str:
    """Fetch the long name of a ticker from yfinance."""
    try:
        t = yf.Ticker(ticker)
        # info can be slow, but it's the most reliable for name
        name = t.info.get("longName") or t.info.get("shortName") or ticker
        return name
    except Exception:
        return ticker

def get_historical_fx(currency: str, trade_date: datetime.date) -> Decimal:
    """Fetch the historical FX rate for a currency to ILS for a specific date."""
    if currency == "ILS":
        return Decimal("1.0")
    
    ticker_symbol = f"{currency}ILS=X"
    try:
        # Fetch data for the specific day
        # We fetch a small range to ensure we get a closing price
        start_date = trade_date
        end_date = trade_date + timedelta(days=3) # Weekends/holidays fallback
        
        data = yf.download(ticker_symbol, start=start_date.strftime("%Y-%m-%d"), 
                           end=end_date.strftime("%Y-%m-%d"), progress=False)
        
        if not data.empty:
            # Use the first available Close price
            rate = data["Close"].iloc[0]
            # Handle potential Series/Scalar from yfinance/Pandas versions
            if isinstance(rate, pd.Series):
                rate = rate.iloc[0]
            return Decimal(str(float(rate)))
    except Exception as e:
        print(f"Error fetching FX for {ticker_symbol}: {e}")
    
    # Fallback to a reasonable default or raise error?
    # For now, let's return 1.0 or raise an exception to be handled by caller
    return Decimal("1.0")
