---
status: complete
phase: 07-frontend-flows-holdings-chart-history
source: 07-01-PLAN.md, .planning/ROADMAP.md Phase 7 success criteria
started: 2026-03-21T00:00:00Z
updated: 2026-03-21T20:05:00Z
---

## Current Test

[testing complete]

## Tests

### 1. Holdings P&L / day-change toggle + sessionStorage (UI-07)
expected: Toggling via P&amp;L or Day Change cell switches ILS vs % of invested capital; `sessionStorage` key `pt_holdings_metric_mode` is `pct` or `ils`; both columns stay in sync.
result: pass
evidence: `frontend/src/components/dashboard/HoldingsTable.test.tsx` — Vitest simulates clicks on titled cells; asserts `pt_holdings_metric_mode` and `%` text.

### 2. Portfolio chart x-axis date format (UI-08)
expected: Axis/tooltip date strings use en-US month short + year (e.g. Jan 2024); tick month boundaries align with displayed labels.
result: pass
evidence: `formatChartXAxisDate` exported from `PortfolioChart.tsx`; `PortfolioChart.test.tsx` asserts `2024-01-15` contains `Jan` and `2024`. `getCustomTicks` uses same formatter as axis (no en-GB drift).

### 3. Transaction history presentation (UI-09)
expected: Section heading is **Transaction History**; table has **no** column whose header is an internal transaction ID.
result: pass
evidence: `frontend/src/components/transactions/TransactionList.test.tsx` — heading role + columnheader scan excludes `/\bid\b/i`.

### 4. Buy/Sell modal — search, quote currency, SELL tax default, submit
expected: |
  Buy/Sell from sidebar: search, quote pill, Sell tax Percent/Fixed modes, 25% placeholders when no saved rate, prefill when rate set, mode conversion, submit or cancel without crash; portfolio refreshes on save.
result: pass

### 5. Deposit/Withdraw modal — submit flows
expected: |
  ILS label (not ILA) for shekel currency; deposit + withdraw succeed; delete-confirm dialog centered when checked from transaction list.
result: pass

### 6. Holdings toggle survives same-tab refresh (session only)
expected: |
  Same-tab reload keeps % mode; new tab shows ₪ amounts again (sessionStorage).
result: pass

### 7. Chart labels in live UI
expected: On dashboard, history chart x-axis labels read as **Mon YYYY** (en-US) across at least two range buttons (e.g. 1M and 1Y).
result: pass

### 8. Favorites and Watchlist pages
expected: Navigate to `/favorites` and `/watchlist`; lists load; remove an item succeeds (or note if list empty — add from stock detail or API first).
result: pass

### 9. Entry points — no manual dividend/interest composer (UI-06)
expected: |
  Sidebar entry only Buy/Sell + Deposit/Withdraw; filter may show DIVIDEND/INTEREST;
  Buy/Deposit segment green, Sell/Withdraw red when selected.
result: pass

## Summary

total: 9
passed: 9
issues: 0
pending: 0
skipped: 0
blocked: 0

## Gaps

<!-- Append YAML entries here when a manual test returns **issue** -->
