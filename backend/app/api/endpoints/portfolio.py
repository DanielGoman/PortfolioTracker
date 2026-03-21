from fastapi import APIRouter, Depends, Request
from sqlalchemy.orm import Session
from typing import List, Dict
from pathlib import Path
from ... import crud, schemas, models
from ...database import SessionLocal
from ...services.market import MarketService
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

@router.get("/", response_model=schemas.PortfolioResponse)
def read_portfolio(request: Request, refresh: bool = False, db: Session = Depends(get_db)):
    """Calculate comprehensive portfolio summary including P&L and Day Change."""
    # region agent log
    try:
        import json as _aj
        import time as _at
        _log = Path(__file__).resolve().parents[4] / "debug-6e21b2.log"
        with open(_log, "a", encoding="utf-8") as _f:
            _f.write(
                _aj.dumps(
                    {
                        "sessionId": "6e21b2",
                        "runId": "pre-fix",
                        "hypothesisId": "H1-H5",
                        "location": "portfolio.py:read_portfolio",
                        "message": "request received",
                        "data": {
                            "origin": request.headers.get("origin"),
                            "refresh": refresh,
                        },
                        "timestamp": int(_at.time() * 1000),
                    }
                )
                + "\n"
            )
    except Exception:
        pass
    # endregion
    # Process transactions in chronological order for correct average cost calculation
    transactions = db.query(models.Transaction).order_by(models.Transaction.date, models.Transaction.id).all()
    
    positions_data: Dict[str, Dict] = {}
    realized_pnl_ils = Decimal("0")
    
    for t in transactions:
        ticker = t.ticker
        if ticker not in positions_data:
            positions_data[ticker] = {
                "shares": Decimal("0"),
                "avg_cost_ils": Decimal("0"),
                "currency": t.currency
            }
        else:
            # Always use the most recent currency for the asset
            if t.ticker != "CASH":
                positions_data[ticker]["currency"] = t.currency
        
        if t.type == "BUY":
            new_shares = positions_data[ticker]["shares"] + t.shares
            if new_shares > 0:
                # average cost = (old total cost + new total cost) / new total shares
                old_total_cost = positions_data[ticker]["shares"] * positions_data[ticker]["avg_cost_ils"]
                new_total_cost = t.shares * (t.price * t.fx_rate)
                positions_data[ticker]["avg_cost_ils"] = (old_total_cost + new_total_cost) / new_shares
            positions_data[ticker]["shares"] = new_shares
            
        elif t.type == "SELL":
            # Realized P&L = shares * (sell price * fx - buy price * fx)
            # Use current average cost for buy price
            sell_value_ils = t.shares * (t.price * t.fx_rate)
            buy_value_ils = t.shares * positions_data[ticker]["avg_cost_ils"]
            realized_pnl_ils += (sell_value_ils - buy_value_ils)
            positions_data[ticker]["shares"] -= t.shares
            
            if positions_data[ticker]["shares"] <= 0:
                positions_data[ticker]["shares"] = Decimal("0")
                positions_data[ticker]["avg_cost_ils"] = Decimal("0")
        
        elif t.type == "DIVIDEND":
            realized_pnl_ils += t.ils_value
            
    # Identify tickers and currencies for market data update
    active_tickers = [ticker for ticker, data in positions_data.items() if data["shares"] > 0]
    currencies = set(data["currency"] for ticker, data in positions_data.items() if data["shares"] > 0)
    fx_tickers = [f"{c}ILS=X" for c in currencies if c != "ILS"]
    
    # Trigger market data update ONLY if refresh is requested
    if refresh:
        MarketService.update_prices_cache(db, active_tickers + fx_tickers)
    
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
        fx_data = prices_map.get(fx_ticker) if currency != "ILS" else None
        
        current_price = price_data.price if price_data else Decimal("0")
        yesterday_close = price_data.yesterday_close if price_data else Decimal("0")
        fx_rate = fx_data.price if fx_data else Decimal("1.0")
        prev_fx_rate = fx_data.yesterday_close if fx_data else Decimal("1.0")
        
        market_value_ils = shares * current_price * fx_rate
        cost_basis_ils = shares * avg_cost_ils
        unrealized_pnl_ils = market_value_ils - cost_basis_ils
        
        # Day change calculation: (Current Value - Yesterday Close Value)
        current_val_ils = shares * current_price * fx_rate
        yesterday_val_ils = shares * yesterday_close * prev_fx_rate
        day_change_ils = current_val_ils - yesterday_val_ils
        
        total_value_ils += market_value_ils
        total_unrealized_pnl_ils += unrealized_pnl_ils
        total_day_change_ils += day_change_ils
        
        result_positions.append(schemas.Position(
            ticker=ticker,
            shares=shares,
            average_cost=avg_cost_ils,
            current_price=current_price * fx_rate, # Current price in ILS
            market_value=market_value_ils,
            unrealized_pnl=unrealized_pnl_ils,
            day_change=day_change_ils
        ))
    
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
        cash_balance_ils=cash_balance_ils
    )
    
    return schemas.PortfolioResponse(
        summary=summary,
        positions=result_positions
    )

@router.get("/cash", response_model=schemas.CashBalance)
def read_cash_balance(db: Session = Depends(get_db)):
    """Retrieve current cash balance from the ledger."""
    balance = crud.get_cash_balance(db)
    return {"balance_ils": balance}

@router.get("/history", response_model=schemas.PortfolioHistoryResponse)
def read_portfolio_history(range: str = "1M", db: Session = Depends(get_db)):
    """Retrieve historical portfolio value data points."""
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
