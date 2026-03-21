from fastapi import APIRouter, Depends
from sqlalchemy.orm import Session
from typing import Dict, List, Tuple
from ... import crud, schemas, models
from ...currency import quote_native_to_ils_per_share
from ...database import SessionLocal
from ...services.history import HistoryService
from ...services.market import MarketService
from ...services.split_adjustment import cumulative_split_ratio
from ...services.dividends import sync_dividends_for_tickers
from decimal import Decimal
from datetime import date, timedelta

router = APIRouter(prefix="/portfolio", tags=["portfolio"])

# Dependency
def get_db():
    db = SessionLocal()
    try:
        yield db
    finally:
        db.close()


def _raw_positive_equity_tickers(transactions) -> List[str]:
    """Tickers with positive raw share count (for yfinance dividend matching)."""
    m: Dict[str, Decimal] = {}
    for t in transactions:
        sym = (t.ticker or "").strip().upper()
        if not sym or sym == "CASH":
            continue
        if t.type == "BUY":
            m[sym] = m.get(sym, Decimal("0")) + t.shares
        elif t.type == "SELL":
            m[sym] = m.get(sym, Decimal("0")) - t.shares
    return sorted(k for k, v in m.items() if v > 0)


def _replay_ledger(
    db: Session, transactions, today: date
) -> Tuple[Dict[str, Dict], Decimal, Decimal, Decimal, Decimal]:
    """Positions, realized P&L, net deposit−withdraw capital, gross deposits, gross withdrawals."""
    positions_data: Dict[str, Dict] = {}
    realized_pnl_ils = Decimal("0")
    invested_capital_ils = Decimal("0")
    total_deposits_ils = Decimal("0")
    total_withdrawals_ils = Decimal("0")

    for t in transactions:
        ticker = t.ticker
        if ticker not in positions_data:
            positions_data[ticker] = {
                "shares": Decimal("0"),
                "avg_cost_ils": Decimal("0"),
                "currency": t.currency,
            }
        else:
            if t.ticker != "CASH":
                positions_data[ticker]["currency"] = t.currency

        if t.type == "BUY":
            eff_shares = t.shares
            if ticker != "CASH":
                f = cumulative_split_ratio(db, ticker, t.date, today)
                eff_shares = t.shares * f
            new_shares = positions_data[ticker]["shares"] + eff_shares
            if new_shares > 0:
                old_total_cost = positions_data[ticker]["shares"] * positions_data[ticker]["avg_cost_ils"]
                new_total_cost = t.ils_value
                positions_data[ticker]["avg_cost_ils"] = (old_total_cost + new_total_cost) / new_shares
            positions_data[ticker]["shares"] = new_shares

        elif t.type == "SELL":
            eff_shares = t.shares
            if ticker != "CASH":
                f = cumulative_split_ratio(db, ticker, t.date, today)
                eff_shares = t.shares * f
            sell_value_ils = t.ils_value
            buy_value_ils = eff_shares * positions_data[ticker]["avg_cost_ils"]
            realized_pnl_ils += sell_value_ils - buy_value_ils
            positions_data[ticker]["shares"] -= eff_shares

            if positions_data[ticker]["shares"] <= 0:
                positions_data[ticker]["shares"] = Decimal("0")
                positions_data[ticker]["avg_cost_ils"] = Decimal("0")

        elif t.type == "DIVIDEND":
            realized_pnl_ils += t.ils_value

        if t.type == "DEPOSIT":
            invested_capital_ils += t.ils_value
            total_deposits_ils += t.ils_value
        elif t.type == "WITHDRAW":
            invested_capital_ils -= t.ils_value
            total_withdrawals_ils += t.ils_value

    return positions_data, realized_pnl_ils, invested_capital_ils, total_deposits_ils, total_withdrawals_ils


@router.get("/", response_model=schemas.PortfolioResponse)
def read_portfolio(refresh: bool = False, db: Session = Depends(get_db)):
    """Calculate comprehensive portfolio summary including P&L and Day Change."""
    transactions = db.query(models.Transaction).order_by(models.Transaction.date, models.Transaction.id).all()

    equity_tickers = sorted(
        {t.ticker.upper() for t in transactions if t.ticker and t.ticker.upper() != "CASH"}
    )
    split_warnings = MarketService.ensure_splits_cached(db, equity_tickers)

    today = date.today()

    fav_rows = db.query(models.TickerListEntry).filter(models.TickerListEntry.list_kind == "favorite").all()
    watch_rows = db.query(models.TickerListEntry).filter(models.TickerListEntry.list_kind == "watchlist").all()
    fav_set = {r.ticker.strip().upper() for r in fav_rows}
    watch_set = {r.ticker.strip().upper() for r in watch_rows}

    positions_data, realized_pnl_ils, invested_capital_ils, total_deposits_ils, total_withdrawals_ils = (
        _replay_ledger(db, transactions, today)
    )

    active_tickers = [ticker for ticker, data in positions_data.items() if data["shares"] > 0]
    currencies = set(data["currency"] for ticker, data in positions_data.items() if data["shares"] > 0)
    _no_fx_ticker = frozenset({"ILS", "ILA"})
    fx_tickers = [f"{c}ILS=X" for c in currencies if c not in _no_fx_ticker]

    if refresh:
        MarketService.update_prices_cache(db, active_tickers + fx_tickers)
        sync_dividends_for_tickers(db, _raw_positive_equity_tickers(transactions))
        HistoryService.recalculate_history(db)
        transactions = db.query(models.Transaction).order_by(models.Transaction.date, models.Transaction.id).all()
        equity_tickers = sorted(
            {t.ticker.upper() for t in transactions if t.ticker and t.ticker.upper() != "CASH"}
        )
        split_warnings = MarketService.ensure_splits_cached(db, equity_tickers)
        positions_data, realized_pnl_ils, invested_capital_ils, total_deposits_ils, total_withdrawals_ils = (
            _replay_ledger(db, transactions, today)
        )
        active_tickers = [ticker for ticker, data in positions_data.items() if data["shares"] > 0]
        currencies = set(data["currency"] for ticker, data in positions_data.items() if data["shares"] > 0)
        fx_tickers = [f"{c}ILS=X" for c in currencies if c not in _no_fx_ticker]
    
    # Fetch all current prices from DB (Cache)
    all_market_tickers = active_tickers + fx_tickers
    prices_list = db.query(models.MarketPrice).filter(models.MarketPrice.ticker.in_(all_market_tickers)).all()
    prices_map = {p.ticker: p for p in prices_list}
    
    result_positions = []
    total_value_ils = Decimal("0")
    total_unrealized_pnl_ils = Decimal("0")
    total_day_change_ils = Decimal("0")
    
    for ticker, data in positions_data.items():
        if data["shares"] <= 0:
            continue
            
        shares = data["shares"]
        avg_cost_ils = data["avg_cost_ils"]
        currency = data["currency"]
        
        # Get current price and fx rate
        price_data = prices_map.get(ticker)
        fx_ticker = f"{currency}ILS=X"
        fx_data = prices_map.get(fx_ticker) if currency not in ("ILS", "ILA") else None
        
        native = price_data.price if price_data else Decimal("0")
        native_y = price_data.yesterday_close if price_data else Decimal("0")
        fx_rate = fx_data.price if fx_data else Decimal("1.0")
        prev_fx_rate = fx_data.yesterday_close if fx_data else Decimal("1.0")

        # ILA: Yahoo/cache quotes .TA in agorot; avg_cost_ils and ils_value are in shekels.
        price_per_share_ils = quote_native_to_ils_per_share(currency, native, fx_rate)
        yest_per_share_ils = quote_native_to_ils_per_share(currency, native_y, prev_fx_rate)

        market_value_ils = shares * price_per_share_ils
        cost_basis_ils = shares * avg_cost_ils
        unrealized_pnl_ils = market_value_ils - cost_basis_ils

        # Day change calculation: (Current Value - Yesterday Close Value)
        current_val_ils = shares * price_per_share_ils
        yesterday_val_ils = shares * yest_per_share_ils
        day_change_ils = current_val_ils - yesterday_val_ils
        
        total_value_ils += market_value_ils
        total_unrealized_pnl_ils += unrealized_pnl_ils
        total_day_change_ils += day_change_ils
        
        t_u = ticker.strip().upper()
        result_positions.append(
            schemas.Position(
                ticker=ticker,
                shares=shares,
                average_cost=avg_cost_ils,
                current_price=price_per_share_ils,
                market_value=market_value_ils,
                unrealized_pnl=unrealized_pnl_ils,
                day_change=day_change_ils,
                split_adjusted=(ticker != "CASH"),
                is_favorite=t_u in fav_set,
                on_watchlist=t_u in watch_set,
            )
        )
    
    cash_balance_ils = crud.get_cash_balance(db)
    total_value_ils += cash_balance_ils
    total_pnl_ils = total_unrealized_pnl_ils + realized_pnl_ils

    # Avoid division by zero for day_change_pct
    yesterday_total_value = total_value_ils - total_day_change_ils
    day_change_pct = (total_day_change_ils / yesterday_total_value * 100) if yesterday_total_value != 0 else Decimal("0")
    
    summary = schemas.PortfolioSummary(
        total_value_ils=total_value_ils,
        unrealized_pnl_ils=total_unrealized_pnl_ils,
        realized_pnl_ils=realized_pnl_ils,
        total_pnl_ils=total_pnl_ils,
        day_change_ils=total_day_change_ils,
        day_change_pct=day_change_pct,
        cash_balance_ils=cash_balance_ils,
        invested_capital_ils=invested_capital_ils,
        total_deposits_ils=total_deposits_ils,
        total_withdrawals_ils=total_withdrawals_ils,
    )
    
    return schemas.PortfolioResponse(
        summary=summary,
        positions=result_positions,
        warnings=split_warnings,
    )

@router.get("/cash", response_model=schemas.CashBalance)
def read_cash_balance(db: Session = Depends(get_db)):
    """Retrieve current cash balance from the ledger."""
    balance = crud.get_cash_balance(db)
    return {"balance_ils": balance}

@router.get("/history", response_model=schemas.PortfolioHistoryResponse)
def read_portfolio_history(
    range: str = "1M",
    rebuild: bool = False,
    db: Session = Depends(get_db),
):
    """Retrieve historical portfolio value data points."""
    if rebuild:
        HistoryService.recalculate_history(db)

    query = db.query(models.PortfolioHistory).order_by(models.PortfolioHistory.date)
    
    today = date.today()
    if range == "1M":
        start_date = today - timedelta(days=30)
        query = query.filter(models.PortfolioHistory.date >= start_date)
    elif range == "3M":
        start_date = today - timedelta(days=90)
        query = query.filter(models.PortfolioHistory.date >= start_date)
    elif range == "YTD":
        start_date = date(today.year, 1, 1)
        query = query.filter(models.PortfolioHistory.date >= start_date)
    elif range == "1Y":
        start_date = today - timedelta(days=365)
        query = query.filter(models.PortfolioHistory.date >= start_date)
    # "ALL" or unknown ranges will return all available data
    
    points = query.all()

    first_buy = (
        db.query(models.Transaction)
        .filter(models.Transaction.type == "BUY")
        .order_by(models.Transaction.date, models.Transaction.id)
        .first()
    )
    pct_baseline_date = first_buy.date if first_buy else None

    return {"points": points, "pct_baseline_date": pct_baseline_date}
