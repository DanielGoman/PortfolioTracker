# Phase 7: Frontend — flows, holdings, chart, history - Context

**Gathered:** 2026-03-21  
**Status:** Ready for execution (REQ-derived; discuss-phase optional)

<domain>
## Phase Boundary

Wire v1.1 **APIs** to UX: **Buy/Sell** and **Deposit/Withdraw** entry points (no manual dividend UI), **holdings** P&amp;L/day-change toggle with **session** persistence, portfolio **history chart** x-axis **month + year** (en-US), **transaction history** presentation rules, **Favorites/Watchlist** dedicated pages.

**Out of scope:** **UI-10** cross-app polish (Phase 8).

</domain>

<decisions>
## Implementation Decisions

### UI-06 / UI-11 (modals)
- **D-01:** Sidebar exposes only **Buy/Sell** and **Deposit/Withdraw**; dividends/interest are not user-entered.
- **D-02:** Symbol search uses **`GET /api/search`** via `searchSymbols` in the client.
- **D-03:** Quote currency display uses **`displayQuoteCurrency`** (show **ILA**, not **ILS**, when Yahoo reports ILS).
- **D-04:** **Steppers ±1** apply to **shares only**; price is a plain numeric input.
- **D-05:** **Sell tax** defaults from **`fetchSettings`** (`default_sell_tax_rate`); user may override.
- **D-06:** Trade date uses **`react-datepicker`** via **`DatePickerField`**.

### UI-07 (holdings)
- **D-07:** Single logical toggle: **`pt_holdings_metric_mode`** in **`sessionStorage`** (`ils` | `pct`); **both** Unrealized P&amp;L and Day Change cells call the same toggler; **%** is vs **`invested_capital_ils`** (net deposits − withdrawals).

### UI-08 (chart)
- **D-08:** X-axis labels use **`en-US`** `{ month: 'short', year: 'numeric' }` (e.g. `Jan 2024`).
- **D-09:** Custom tick selection (month boundaries) must use the **same locale** as the tick formatter to avoid misalignment.

### UI-09 (transactions)
- **D-10:** Table has **no** internal transaction **ID** column; section title is **Transaction History** without a live count in the heading.

### LIST-01 / LIST-02 (views)
- **D-11:** Dedicated routes **`/favorites`** and **`/watchlist`** with list/remove and quote rows from API.

### Claude's Discretion
- Exact Vitest mocking patterns for Recharts/`ResizeObserver`.
- Optional shallow tests for `BuySellModal` quote pill.

</decisions>

<canonical_refs>
## Canonical References

- [.planning/REQUIREMENTS.md](../../REQUIREMENTS.md) — UI-06 through UI-11, LIST-01/02
- [.planning/ROADMAP.md](../../ROADMAP.md) — Phase 7 goal and success criteria
- `frontend/src/components/shared/BuySellModal.tsx`
- `frontend/src/components/shared/DepositWithdrawModal.tsx`
- `frontend/src/components/dashboard/HoldingsTable.tsx`
- `frontend/src/components/dashboard/PortfolioChart.tsx`
- `frontend/src/components/transactions/TransactionList.tsx`
- `frontend/src/components/lists/FavoritesPage.tsx`, `WatchlistPage.tsx`

</canonical_refs>

---

*Phase: 07-frontend-flows-holdings-chart-history*
