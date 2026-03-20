# UAT: Phase 2 - Holdings & Market Integration

**Date:** 2026-03-20
**Status:** Completed

## Test Suite

### 1. Cash Operations (ILS)
- [x] **UAT-2.1.1**: Add a `DEPOSIT` of 10,000 ILS. Verify `/api/portfolio/cash` returns correct balance. (Pass)
- [x] **UAT-2.1.2**: Add a `WITHDRAW` of 2,000 ILS. Verify `/api/portfolio/cash` returns correct balance. (Pass)
- [x] **UAT-2.1.3**: Add a `DIVIDEND` of 150 ILS for "AAPL". Verify `/api/portfolio/cash` returns correct balance. (Pass - fixed `ils_value` calculation for 0 shares)

### 2. Market Data & Caching
- [x] **UAT-2.2.1**: Call `GET /api/portfolio/`. Verify `yfinance` fetches data. (Pass - ~3s fetch time)
- [x] **UAT-2.2.2**: Call `GET /api/portfolio/` again within 15 seconds. Verify it returns immediately without a new fetch (cached). (Pass - Backend speed confirmed 0.0035s in logs)
- [x] **UAT-2.2.3**: Verify non-ILS tickers (e.g., "AAPL") have an `ils_value` and P&L correctly converted using the latest FX. (Pass)

### 3. Portfolio Summary & P&L
- [x] **UAT-2.3.1**: Add a `BUY` of 10 shares of "AAPL" at $150. Verify `unrealized_pnl_ils` appears. (Pass)
- [x] **UAT-2.3.2**: Add a `SELL` of 5 shares of "AAPL" at $170. Verify `realized_pnl_ils` is calculated correctly. (Pass)
- [x] **UAT-2.3.3**: Verify `day_change_ils` matches the move from yesterday's close in ILS. (Pass)

---
## Results Tracking
- **2026-03-20**: All tests passed. Found bug in `DIVIDEND` calculation where 0 shares resulted in 0 ILS value; fixed to use 1 as multiplier for non-asset transactions. Verified backend caching is working efficiently.
