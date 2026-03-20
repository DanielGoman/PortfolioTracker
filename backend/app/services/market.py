import yfinance as yf
from datetime import datetime, timedelta
from decimal import Decimal
from typing import List, Dict, Optional
import pandas as pd
from sqlalchemy.orm import Session
from .. import models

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

class MarketService:
    @staticmethod
    def fetch_live_prices(tickers: List[str]) -> Dict[str, Dict[str, Decimal]]:
        """Fetch regularMarketPrice and previousClose for a list of tickers."""
        results = {}
        if not tickers:
            return results
        
        try:
            # Using yf.Tickers to fetch multiple at once
            # Clean and normalize tickers
            tickers = [t.strip().upper() for t in tickers if t.strip()]
            if not tickers:
                return results
                
            t_group = yf.Tickers(" ".join(tickers))
            for ticker_symbol in tickers:
                # yfinance returns ticker objects in uppercase usually
                t = t_group.tickers.get(ticker_symbol)
                if not t:
                    continue
                    
                try:
                    # try fast_info first
                    price = None
                    prev_close = None
                    
                    try:
                        price = t.fast_info.get('last_price')
                        prev_close = t.fast_info.get('previous_close')
                    except Exception:
                        pass
                    
                    # Fallback to info if fast_info fails or missing data
                    if price is None or prev_close is None:
                        try:
                            info = t.info
                            price = price or info.get("regularMarketPrice")
                            prev_close = prev_close or info.get("previousClose")
                        except Exception:
                            pass
                    
                    if price is not None and prev_close is not None:
                        results[ticker_symbol] = {
                            "price": Decimal(str(float(price))),
                            "yesterday_close": Decimal(str(float(prev_close)))
                        }
                except Exception as e:
                    print(f"Error fetching data for {ticker_symbol}: {e}")
        except Exception as e:
            print(f"Error fetching tickers group: {e}")
            
        return results

    @staticmethod
    def fetch_fx_rate(currency: str, base: str = "ILS") -> Optional[Dict[str, Decimal]]:
        """Fetch the latest FX rate for a currency pair."""
        if currency == base:
            return {"price": Decimal("1.0"), "yesterday_close": Decimal("1.0")}
        
        ticker_symbol = f"{currency}{base}=X"
        res = MarketService.fetch_live_prices([ticker_symbol])
        return res.get(ticker_symbol)

    @staticmethod
    def update_prices_cache(db: Session, tickers: List[str], force: bool = False) -> bool:
        """Update the market_prices table for the given tickers if rate limit allows."""
        now = datetime.utcnow()
        if not force:
            last_refresh = db.query(models.SystemMetadata).filter(models.SystemMetadata.key == "last_market_refresh").first()
            if last_refresh:
                try:
                    last_time = datetime.fromisoformat(last_refresh.value)
                    if (now - last_time) < timedelta(seconds=15):
                        return False # Rate limited
                except (ValueError, TypeError):
                    pass # Invalid timestamp, ignore and proceed
        
        if not tickers:
            # Still update the refresh time even if no tickers, or just return?
            # Let's just return True if no work to do
            return True

        # Fetch live data
        live_data = MarketService.fetch_live_prices(tickers)
        
        for ticker, data in live_data.items():
            db_price = db.query(models.MarketPrice).filter(models.MarketPrice.ticker == ticker).first()
            if db_price:
                db_price.price = data["price"]
                db_price.yesterday_close = data["yesterday_close"]
                db_price.last_updated = now
            else:
                db_price = models.MarketPrice(
                    ticker=ticker,
                    price=data["price"],
                    yesterday_close=data["yesterday_close"],
                    last_updated=now
                )
                db.add(db_price)
        
        # Update metadata
        last_refresh = db.query(models.SystemMetadata).filter(models.SystemMetadata.key == "last_market_refresh").first()
        if not last_refresh:
            last_refresh = models.SystemMetadata(key="last_market_refresh", value=now.isoformat())
            db.add(last_refresh)
        else:
            last_refresh.value = now.isoformat()
            last_refresh.last_updated = now
            
        db.commit()
        return True
