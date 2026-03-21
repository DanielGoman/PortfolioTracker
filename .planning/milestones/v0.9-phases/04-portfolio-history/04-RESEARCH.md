# Phase 4: Portfolio History - Research

**Researched:** 2024-03-21
**Domain:** Historical Data Persistence & Time-Series Visualization
**Confidence:** HIGH

## Summary
Phase 4 focuses on transitioning from "current-state" only to historical performance tracking. The core challenge is the efficient "Backfill" of portfolio values from the first transaction to the present, and maintaining this moving forward with daily snapshots.

## Standard Stack
- **Backend:** `yfinance` (data source), `pandas` (time-series manipulation).
- **Frontend:** `recharts` (visualization), `date-fns` (date manipulation).
- **Database:** SQLite via SQLAlchemy.

## 1. Efficient Historical Price Fetching
`yfinance` supports batch downloading which is significantly faster than individual calls.
- **Pattern:** `yf.download(tickers, start=start_date, end=end_date)['Close']`.
- **Gap Handling:** Yahoo Finance returns data only for trading days.
- **Solution:** Reindex the resulting DataFrame to a full `pd.date_range(start, end, freq='D')` and use `.ffill()` (forward fill) to carry the last known price through weekends and holidays.

## 2. Historical FX Rates
- **Tickers:** Use `USDILS=X`, `EURILS=X`, `GBPILS=X`.
- **Reliability:** Daily (EOD) data is generally reliable back to the early 2000s.
- **Strategy:** Treat FX pairs exactly like stock tickers in the batch download and gap-filling logic.

## 3. Backfill Algorithm (Ledger Reconstruction)
To calculate historical value efficiently without N*M database queries:
1. **Fetch All Data:**
   - Get all transactions ordered by date.
   - Determine `start_date` (min transaction date) and `end_date` (today).
   - Batch download all historical prices and FX rates for all tickers ever held.
2. **Iterative Reconstruction:**
   - Initialize `holdings = {}` (ticker -> shares) and `cash_balance = 0`.
   - Iterate through every calendar day from `start_date` to `today`:
     - Apply transactions occurring on that day to `holdings` and `cash_balance`.
     - Calculate `daily_value = cash_balance + sum(holdings[t] * price[t][day] * fx[t][day])`.
     - Store `(day, daily_value)` in the history table.
3. **Optimization:** Use a single SQLAlchemy `bulk_insert_mappings` to persist the results.

## 4. Database Schema
```python
class PortfolioHistory(Base):
    __tablename__ = "portfolio_history"
    date = Column(Date, primary_key=True, index=True)
    total_value_ils = Column(Numeric(18, 4), nullable=False)
    # Optional: store a JSON snapshot of positions for debugging
    snapshot_data = Column(JSON, nullable=True) 
```

## 5. Frontend: Recharts AreaChart & Logic
- **Gradient:** Defined in `<defs>` using `<linearGradient>`. Reference via `fill="url(#colorId)"`.
- **Aggregation:** Use `date-fns` to group daily points into weeks for long-range views (1Y, ALL).
- **Toggle (ILS vs %):** 
  - Store the `baseValue` (first point in selected range).
  - Calculate `% = ((currentValue / baseValue) - 1) * 100`.
  - Use a state variable to toggle the `dataKey` passed to the `<Area />` component.

## Common Pitfalls
- **Timezone Mismatch:** `yfinance` dates are usually UTC; ensure consistent alignment with local transaction dates.
- **Missing Initial Price:** If a stock was bought on its IPO day, `ffill()` might fail if the range starts earlier. Use `bfill()` as a fallback for the very start of the series.
- **Weekend FX:** FX markets close at different times than stock markets; `ffill` is essential to align them on a 7-day calendar.
