# Requirements: PortfolioTracker — Milestone v1.1 Improvements

**Defined:** 2026-03-21  
**Milestone:** v1.1 — Improvements  
**Core value (unchanged):** Users can see real-time portfolio value, P&L, and allocation in ILS with a clean, local-first dashboard.

## v1.1 requirements (this milestone)

### Transaction ledger (TRNS)

- [ ] **TRNS-06**: User can record optional **commission** and **tax** on transactions; values persist in the DB and appear in transaction API responses.
- [ ] **TRNS-07**: User can record **deposit** and **withdrawal** cash movements (amount, currency, date, optional commission) without equity fields; portfolio cash and **invested capital** reflect them correctly.

### Market & automation (MKT)

- [ ] **MKT-05**: When the user refreshes prices, the system fetches dividend history per held symbol (via `yfinance`), and inserts **DIVIDEND** transactions for new payments **without duplicating** existing dividend rows (same ticker + date).

### Portfolio metrics (HOLD)

- [ ] **HOLD-06**: Portfolio summary exposes **net invested capital** (deposits minus withdrawals in ILS) for use in UI (e.g. percentage views).

### Settings (SET)

- [ ] **SET-01**: User can read and update **default sell tax rate** (0–1) via a settings API backed by persistent storage.

### Lists (LIST)

- [ ] **LIST-01**: User can maintain a **Favorites** list of tickers (persisted); API returns current quotes and day change in ILS; dedicated view to browse and remove entries.
- [ ] **LIST-02**: User can maintain a **Watchlist** (separate from favorites) with the same API and view pattern.

### API surface (API)

- [ ] **API-01**: Backend exposes **GET /api/search** (query + limit) for symbol/name search used by the transaction UI.

### Dashboard & UI (UI)

- [ ] **UI-06**: Replace a single “add transaction” entry point with **Buy/Sell** and **Deposit/Withdraw** actions; **no manual dividend** entry in the UI (dividends are automatic).
- [ ] **UI-07**: Holdings table supports toggling **unrealized P&L** and **day change** between **ILS** and **% of invested capital**; one control toggles both; state persists for the **browser session**.
- [ ] **UI-08**: Portfolio history chart **x-axis** shows **month and year** (e.g. “Jan 2024”), not raw ISO strings or month-only ambiguity.
- [ ] **UI-09**: Transaction history **does not** show internal transaction IDs; section title is **“Transaction History”** without a live count in the heading.
- [ ] **UI-10**: **Cross-app polish**: spacing, typography hierarchy, card/table styling, primary/secondary/destructive button distinction, consistent neutral + accent palette.
- [ ] **UI-11**: Buy/Sell flow: Yahoo **quote currency** shown read-only (show **ILA**, not **ILS** when mapping); symbol search by symbol/name; **shares** steppers ±1 only on shares; **empty defaults** for numeric fields; **styled date picker** (e.g. `react-datepicker`); optional commission; on **Sell**, optional tax with default from settings (overridable).

## Future requirements (deferred)

- **IMP-F01**: Broker CSV / statement import.
- **IMP-F02**: Backup/export of SQLite DB from UI.
- **IMP-F03**: Multi-currency display toggle for holdings (native + ILS).

## Out of scope (v1.1)

| Item | Reason |
|------|--------|
| Auth / multi-user | Personal local tool (unchanged). |
| Full tax reporting | Only optional per-trade tax field + default rate helper. |
| Real-time streaming quotes | Yahoo/`yfinance` refresh model retained. |

## Traceability

| Requirement | Phase | Status |
|-------------|-------|--------|
| TRNS-06, TRNS-07, MKT-05, HOLD-06, SET-01, LIST-01, LIST-02, API-01 | Phase 6 | Pending |
| UI-06, UI-07, UI-08, UI-09, UI-11 | Phase 7 | Pending |
| UI-10 + regression verification | Phase 8 | Pending |

---
*Last updated: 2026-03-21 — milestone initialized via `/gsd-new-milestone improvements`*
