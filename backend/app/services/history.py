from datetime import date, timedelta
from decimal import Decimal
from typing import Dict, List
from sqlalchemy.orm import Session
from .. import models, crud
from .market import MarketService

class HistoryService:
    @staticmethod
    def recalculate_history(db: Session):
        """
        Reconstructs the daily portfolio value history from the transaction ledger.
        This is a full backfill that clears and repopulates the portfolio_history table.
        """
        # 1. Get all transactions in chronological order
        transactions = db.query(models.Transaction).order_by(models.Transaction.date, models.Transaction.id).all()
        if not transactions:
            # Clear history if no transactions
            db.query(models.PortfolioHistory).delete()
            db.commit()
            return

        min_date = transactions[0].date
        max_date = date.today()

        # 2. Collect all tickers and currencies
        tickers = set()
        currencies = set()
        ticker_currencies = {}
        
        for t in transactions:
            if t.ticker and t.ticker.upper() != "CASH":
                tickers.add(t.ticker.upper())
                currencies.add(t.currency.upper())
                ticker_currencies[t.ticker.upper()] = t.currency.upper()

        # 3. Batch fetch historical prices and FX rates
        # Price map: date -> ticker -> price
        price_history = MarketService.get_historical_prices_batch(list(tickers), min_date, max_date)
        # FX map: date -> currency -> rate (to ILS)
        fx_history = MarketService.get_historical_fx_batch(list(currencies), min_date, max_date)

        # 4. Iterate through each day and reconstruct history
        holdings: Dict[str, Decimal] = {} # ticker -> shares
        cash_balance_ils = Decimal("0")
        history_points: List[models.PortfolioHistory] = []
        
        # Track last known prices/FX for weekends/holidays
        last_prices: Dict[str, Decimal] = {t: Decimal("0") for t in tickers}
        last_fx: Dict[str, Decimal] = {c: Decimal("1.0") for c in currencies}
        last_fx["ILS"] = Decimal("1.0")

        # Group transactions by date for efficiency
        tx_by_date: Dict[date, List[models.Transaction]] = {}
        for t in transactions:
            if t.date not in tx_by_date:
                tx_by_date[t.date] = []
            tx_by_date[t.date].append(t)

        current_date = min_date
        while current_date <= max_date:
            # Update holdings and cash based on transactions on this day
            if current_date in tx_by_date:
                for t in tx_by_date[current_date]:
                    if t.type == "BUY":
                        holdings[t.ticker] = holdings.get(t.ticker, Decimal("0")) + t.shares
                        cash_balance_ils -= t.ils_value
                    elif t.type == "SELL":
                        holdings[t.ticker] = holdings.get(t.ticker, Decimal("0")) - t.shares
                        cash_balance_ils += t.ils_value
                    elif t.type == "DEPOSIT":
                        cash_balance_ils += t.ils_value
                    elif t.type == "WITHDRAW":
                        cash_balance_ils -= t.ils_value
                    elif t.type == "DIVIDEND":
                        cash_balance_ils += t.ils_value
                    elif t.type == "INTEREST":
                        cash_balance_ils += t.ils_value

            # Update last known prices from today's market data
            if current_date in price_history:
                for ticker, price in price_history[current_date].items():
                    last_prices[ticker] = price
            
            if current_date in fx_history:
                for curr, rate in fx_history[current_date].items():
                    last_fx[curr] = rate

            # Calculate EOD total value
            total_value_ils = cash_balance_ils
            for ticker, shares in holdings.items():
                if shares > 0:
                    price = last_prices.get(ticker, Decimal("0"))
                    currency = ticker_currencies.get(ticker, "ILS")
                    fx_rate = last_fx.get(currency, Decimal("1.0"))
                    total_value_ils += shares * price * fx_rate
            
            history_points.append(models.PortfolioHistory(
                date=current_date,
                total_value_ils=total_value_ils
            ))
            
            current_date += timedelta(days=1)

        # 5. Save to database
        db.query(models.PortfolioHistory).delete()
        db.add_all(history_points)
        db.commit()

        return len(history_points)
