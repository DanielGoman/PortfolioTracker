# Architecture Patterns

**Domain:** Personal Investment Portfolio Tracker
**Researched:** 2026-03-20

## Recommended Architecture

A **Transaction-Ledger** system where the portfolio state is calculated dynamically from an immutable transaction history.

### Component Boundaries

| Component | Responsibility | Communicates With |
|-----------|---------------|-------------------|
| **SQLite DB** | Stores transactions, split cache, and market data cache. | SQLAlchemy ORM |
| **Logic Engine** | Derives holdings, applies splits, and calculates performance metrics. | DB, Market Data Provider |
| **Market Data Provider** | Wraps `yfinance` to fetch and normalize prices/splits/FX rates. | Logic Engine |
| **API layer** | FastAPI endpoints for frontend to fetch dashboard data. | Logic Engine |
| **Frontend** | React SPA using Recharts for data visualization. | API Layer |

### Data Flow

#### 1. Calculating Current Holdings
1. **Fetch** all transactions for a given `ticker`.
2. **Fetch** all splits for that `ticker` from the split cache (updated from `yfinance`).
3. **Loop** through each transaction:
   - Identify all splits occurring *after* the transaction date.
   - For each split (e.g., 2-for-1): `qty = qty * 2`, `unit_cost = unit_cost / 2`.
4. **Aggregate** (Sum) the adjusted quantities for current position.
5. **Cost Basis**: Sum of `total_cost` (unadjusted) / current `adjusted_qty`.

#### 2. Currency Conversion (ILS Base)
- **At Trade Time**: Store the FX rate in the transaction record if known (otherwise, fetch historical FX for that date).
- **Current Value**: 
  - `Holding Qty * Current Market Price (Local) * Current FX Rate (Local -> ILS)`.
- **Performance**: 
  - `Currency Gain = (Value in ILS today) - (Value in ILS at trade time) - (Market Gain in local currency * Today's FX rate)`.

#### 3. Split-Adjustment Logic
Splits should **never** modify original transaction records. They are applied as a transformation layer during calculation.
- **Why?** Maintaining an audit trail of what the user *actually* typed into the app.
- **Implementation**: A `splits` table stores `(ticker, date, ratio)`.
```python
def get_adjusted_shares(txn_date, ticker, raw_shares):
    splits = db.query(Splits).filter(Splits.ticker == ticker, Splits.date > txn_date)
    for s in splits:
        raw_shares *= s.ratio
    return raw_shares
```

## Patterns to Follow

### Pattern 1: Event Sourcing for State
Treat every buy/sell/split as an event. The "Current State" is a projection of these events.
**Benefit**: Allows "Time Travel" to see portfolio state on any date.

### Pattern 2: Market Data Caching
Market data (prices and FX) is expensive and slow to fetch.
**Strategy**: Cache historical data by day (`ticker`, `date`, `price`). Only fetch missing dates.

## Anti-Patterns to Avoid

### Anti-Pattern 1: Mutating History for Splits
Do not update existing transaction quantities when a split occurs.
**Why bad**: Irreversible; ruins cost basis tracking; makes auditing impossible.
**Instead**: Apply split ratios at calculation time.

### Anti-Pattern 2: Frequent yfinance Scraping
Making API calls for every user action.
**Why bad**: Performance lag and risk of being throttled/blocked.
**Instead**: Fetch in batch and store in local SQLite cache.

## Scalability Considerations

| Concern | At 100 transactions | At 10K transactions |
|---------|-------------------|-------------------|
| **Holdings Calculation** | Instantaneous. | Can become slow if calculating on the fly for every request. |
| **Historical Charting** | ~1 second. | Recalculating 365 days of state * 10K events = expensive. |
| **Mitigation** | None needed. | Introduce daily snapshots or a "materialized view" for large histories. |

## Suggested Build Order

1. **Phase 1: Transaction Schema & Backend Logic**
   - CRUD for transactions.
   - Core calculator for current share count (ignoring splits/currency for now).
2. **Phase 2: Market Data & Currency**
   - Integrate `yfinance` for current price and current ILS FX.
   - Dashboard showing "Value in ILS".
3. **Phase 3: Split Logic**
   - Implement corporate action fetching and the split-adjustment layer.
4. **Phase 4: Historical Series**
   - Daily value calculator for the chart.
   - Requires efficient caching of historical prices.
5. **Phase 5: UI Refinement**
   - React components for the dashboard and transaction log.

## Sources
- [Event Sourcing for Finance - Medium](https://medium.com/event-driven-utopia/event-sourcing-for-financial-systems-5c1233069c9b)
- [yfinance API Documentation](https://github.com/ranaroussi/yfinance)
