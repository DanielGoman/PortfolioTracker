# Requirements: PortfolioTracker

**Defined:** 2026-03-20
**Core Value:** Users can see their real-time portfolio value, P&L, and asset allocation in a clean, minimal dashboard that converts multi-currency holdings into a single ILS base currency.

## v1 Requirements

Initial release focusing on core tracking, current holdings, and basic charting.

### Transaction Layer (TRNS)

- [x] **TRNS-01**: User can add a buy/sell transaction (ticker, asset name, shares, price, date, currency).
- [x] **TRNS-02**: User can view a list of all transactions, newest first.
- [x] **TRNS-03**: User can delete a transaction by ID.
- [x] **TRNS-04**: Backend ensures data integrity using SQLite and SQLAlchemy.
- [x] **TRNS-05**: Use `Decimal` types for all financial values (price, shares) to avoid precision errors.

### Market Data & FX (MKT)

- [x] **MKT-01**: Fetch live prices for current holdings automatically from Yahoo Finance via `yfinance`.
- [x] **MKT-02**: Fetch live FX rates to convert non-ILS holdings into ILS for total value calculation.
- [x] **MKT-03**: Cache fetched prices locally in SQLite with a "last updated" timestamp.
- [x] **MKT-04**: Fall back to the last successfully fetched price if the live fetch fails.

### Portfolio State (HOLD)

- [x] **HOLD-01**: Calculate current holdings (positions) dynamically from transaction history.
- [x] **HOLD-02**: Calculate average cost basis for each position.
- [x] **HOLD-03**: Calculate current value and unrealized P&L (absolute and percentage) for each position.
- [x] **HOLD-04**: Calculate total portfolio value and total P&L in ILS.
- [x] **HOLD-05**: Calculate asset allocation weights based on current market value.

### Dashboard & UI (UI)

- [ ] **UI-01**: Clean, minimal dashboard with summary cards (Total Value, Total P&L).
- [ ] **UI-02**: Allocation donut chart using `recharts`.
- [ ] **UI-03**: Holdings table showing ticker, shares, avg price, current price, value, and P&L.
- [ ] **UI-04**: Transaction management view with an "Add Transaction" form and list/delete actions.
- [ ] **UI-05**: Connect frontend (Vite) to backend (FastAPI) using `VITE_API_URL` from `.env`.

### Portfolio History & Splits (HIST)

- [ ] **HIST-01**: Calculate historical daily portfolio value from transaction history for charting.
- [ ] **HIST-02**: Display a line chart of total portfolio value over time using `recharts`.
- [ ] **HIST-03**: Automatically handle stock splits by adjusting share counts and cost basis in calculations.

## v2 Requirements (Deferred)

- **AUTH-01**: User authentication and private accounts.
- **SYNC-01**: Automated broker synchronization (Plaid/CSV imports).
- **TAX-01**: Capital gains tax reporting (FIFO/LIFO).
- **PERF-02**: Advanced performance metrics (Time-Weighted Return, Sharpe Ratio).

## Out of Scope

| Feature | Reason |
|---------|--------|
| Docker Support | Keep local setup simple for personal use. |
| CI/CD Pipeline | Overkill for a single-user personal tool. |
| Real-time Trading | App is for tracking/visualization only. |

## Traceability

| Requirement | Phase | Status |
|-------------|-------|--------|
| TRNS-01 | Phase 1 | Complete |
| TRNS-02 | Phase 1 | Complete |
| TRNS-03 | Phase 1 | Complete |
| TRNS-04 | Phase 1 | Complete |
| TRNS-05 | Phase 1 | Complete |
| HOLD-01 | Phase 1 | Complete |
| MKT-01 | Phase 2 | Complete |
| MKT-02 | Phase 2 | Complete |
| MKT-03 | Phase 2 | Complete |
| MKT-04 | Phase 2 | Complete |
| HOLD-02 | Phase 2 | Complete |
| HOLD-03 | Phase 2 | Complete |
| HOLD-04 | Phase 2 | Complete |
| HOLD-05 | Phase 2 | Complete |
| UI-01 | Phase 3 | Pending |
| UI-02 | Phase 3 | Pending |
| UI-03 | Phase 3 | Pending |
| UI-04 | Phase 3 | Pending |
| UI-05 | Phase 3 | Pending |
| HIST-01 | Phase 4 | Pending |
| HIST-02 | Phase 4 | Pending |
| HIST-03 | Phase 5 | Pending |

---
*Requirements defined: 2026-03-20*
