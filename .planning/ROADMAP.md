# Roadmap: PortfolioTracker

**Goal:** Build a personal investment portfolio tracker with a transaction-led architecture and ILS reporting.

## Phase Breakdown

### Phase 1: Core Transaction Layer
**Goal:** Establish the source of truth with an immutable transaction ledger.

- **Requirements:** TRNS-01, TRNS-02, TRNS-03, TRNS-04, TRNS-05, HOLD-01
- **Plans:** 2 plans
- **Success Criteria:**
  1. Backend can store and retrieve transactions with `Decimal` precision.
  2. CRUD endpoints for transactions are functional and verified.
  3. Current holdings can be calculated correctly from a sample transaction history.

Plans:
- [ ] 01-01-PLAN.md — Setup project structure, dependencies, and Transaction model.
- [ ] 01-02-PLAN.md — Implement Transaction CRUD, Portfolio calculation, and yfinance integration.

### Phase 2: Holdings & Market Integration
**Goal:** Integrate live market data and multi-currency conversion.

- **Requirements:** MKT-01, MKT-02, MKT-03, MKT-04, HOLD-02, HOLD-03, HOLD-04, HOLD-05
- **Success Criteria:**
  1. `yfinance` successfully fetches live prices for stocks/ETFs.
  2. Live FX rates are used to convert non-ILS holdings to ILS.
  3. Portfolio summary metrics (Total Value, P&L) are calculated and accurate.

Plans:
- [x] 02-01-PLAN.md — Cash Transactions and Balance.
- [x] 02-02-PLAN.md — Market Prices and Caching.
- [x] 02-03-PLAN.md — Portfolio Summary and P&L.

### Phase 3: Dashboard & UI
**Goal:** Build the minimal web frontend to visualize the portfolio.

- **Requirements:** UI-01, UI-02, UI-03, UI-04, UI-05
- **Plans:** 1 plan
- **Success Criteria:**
  1. Dashboard displays total value, P&L, and allocation donut chart.
  2. Holdings table shows all current positions with live price data.
  3. User can add/delete transactions through the UI.

Plans:
- [ ] 03-01-PLAN.md — Scaffold Vite/TS project, Layout, Dashboard, and Transaction management.

### Phase 4: Portfolio History
**Goal:** Implement time-series calculations and historical charts.

- **Requirements:** HIST-01, HIST-02
- **Success Criteria:**
  1. System can calculate historical daily portfolio value from the transaction log.
  2. Line chart displays portfolio value growth over time correctly.

### Phase 5: Corporate Actions (Splits)
**Goal:** Finalize accuracy with automatic stock split adjustments.

- **Requirements:** HIST-03
- **Success Criteria:**
  1. System automatically detects and applies stock splits to historical transactions.
  2. Share counts and cost basis remain accurate after a simulated split event.

---

## Milestone: v1.0 Release
- **All Phase 1-5 success criteria met.**
- **Project verified for daily use.**

*Last updated: 2026-03-20*
