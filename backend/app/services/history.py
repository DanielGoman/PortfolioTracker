from datetime import date, timedelta
from decimal import Decimal
from typing import Dict, List
from sqlalchemy.orm import Session
from .. import models, crud
from ..currency import quote_native_to_ils_per_share
from .market import MarketService
from .split_adjustment import cumulative_split_ratio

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
        MarketService.ensure_splits_cached(db, sorted(tickers))
        price_history = MarketService.get_historical_prices_batch(list(tickers), min_date, max_date)
        fx_history = MarketService.get_historical_fx_batch(list(currencies), min_date, max_date)

        # 4. Iterate through each day and reconstruct history
        history_points: List[models.PortfolioHistory] = []

        last_prices: Dict[str, Decimal] = {t: Decimal("0") for t in tickers}
        last_fx: Dict[str, Decimal] = {c: Decimal("1.0") for c in currencies}
        last_fx["ILS"] = Decimal("1.0")
        last_fx["ILA"] = Decimal("1.0")

        current_date = min_date
        while current_date <= max_date:
            # Replay ledger through current_date so split factors use knowledge as of this day.
            positions_data: Dict[str, Dict] = {}
            cash_balance_ils = Decimal("0")
            realized_pnl_ils = Decimal("0")

            for t in transactions:
                if t.date > current_date:
                    break
                ticker = t.ticker
                if ticker not in positions_data:
                    positions_data[ticker] = {
                        "shares": Decimal("0"),
                        "avg_cost_ils": Decimal("0"),
                        "currency": t.currency,
                    }
                else:
                    if ticker != "CASH":
                        positions_data[ticker]["currency"] = t.currency

                if t.type == "BUY":
                    eff_shares = t.shares
                    if ticker != "CASH":
                        f = cumulative_split_ratio(db, ticker, t.date, current_date)
                        eff_shares = t.shares * f
                    new_shares = positions_data[ticker]["shares"] + eff_shares
                    if new_shares > 0:
                        old_total_cost = positions_data[ticker]["shares"] * positions_data[ticker]["avg_cost_ils"]
                        new_total_cost = t.ils_value
                        positions_data[ticker]["avg_cost_ils"] = (old_total_cost + new_total_cost) / new_shares
                    positions_data[ticker]["shares"] = new_shares
                    cash_balance_ils -= t.ils_value
                elif t.type == "SELL":
                    eff_shares = t.shares
                    if ticker != "CASH":
                        f = cumulative_split_ratio(db, ticker, t.date, current_date)
                        eff_shares = t.shares * f
                    sell_value_ils = t.ils_value
                    buy_value_ils = eff_shares * positions_data[ticker]["avg_cost_ils"]
                    realized_pnl_ils += sell_value_ils - buy_value_ils
                    positions_data[ticker]["shares"] -= eff_shares
                    if positions_data[ticker]["shares"] <= 0:
                        positions_data[ticker]["shares"] = Decimal("0")
                        positions_data[ticker]["avg_cost_ils"] = Decimal("0")
                    cash_balance_ils += t.ils_value
                elif t.type == "DEPOSIT":
                    cash_balance_ils += t.ils_value
                elif t.type == "WITHDRAW":
                    cash_balance_ils -= t.ils_value
                elif t.type == "DIVIDEND":
                    realized_pnl_ils += t.ils_value
                    cash_balance_ils += t.ils_value
                elif t.type == "INTEREST":
                    cash_balance_ils += t.ils_value

            if current_date in price_history:
                for ticker, price in price_history[current_date].items():
                    last_prices[ticker] = price

            if current_date in fx_history:
                for curr, rate in fx_history[current_date].items():
                    last_fx[curr] = rate

            total_value_ils = cash_balance_ils
            unrealized_pnl_ils = Decimal("0")
            for ticker, pdata in positions_data.items():
                if ticker == "CASH":
                    continue
                shares = pdata["shares"]
                if shares <= 0:
                    continue
                price = last_prices.get(ticker, Decimal("0"))
                currency = pdata["currency"]
                fx_rate = last_fx.get(currency.upper(), Decimal("1.0"))
                per_share_ils = quote_native_to_ils_per_share(currency, price, fx_rate)
                market_value_ils = shares * per_share_ils
                cost_basis_ils = shares * pdata["avg_cost_ils"]
                unrealized_pnl_ils += market_value_ils - cost_basis_ils
                total_value_ils += market_value_ils

            total_pnl_ils = realized_pnl_ils + unrealized_pnl_ils

            history_points.append(
                models.PortfolioHistory(
                    date=current_date,
                    total_value_ils=total_value_ils,
                    total_pnl_ils=total_pnl_ils,
                )
            )

            current_date += timedelta(days=1)

        db.query(models.PortfolioHistory).delete()
        db.add_all(history_points)
        db.commit()

        return len(history_points)
