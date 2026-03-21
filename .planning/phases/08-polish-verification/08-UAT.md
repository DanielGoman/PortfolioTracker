---
status: testing
phase: 08-polish-verification
source: 08-01-SUMMARY.md
started: "2026-03-21T19:00:00.000Z"
updated: "2026-03-21T21:00:00.000Z"
---

## Automated (pre-requisite)

Already green: `cd frontend && npm test -- --run && npm run build` (2026-03-21).
Backend `pytest` 57 passed same session.

**Note:** Test steps use short lines so they fit typical chat panes without
horizontal scroll.

## Current Test

number: 4
name: Allocation and holdings table
expected: |
  On the dashboard, open allocation (if it’s a separate control)
  and check the holdings table.
  Columns and values should look correct. Layout should not be
  broken (no overlapping text, no collapsed rows from spacing).
awaiting: user response

## Tests

### 1. Portfolio load and Refresh Prices
expected: Dashboard loads; Refresh Prices runs without error or blank UI.
result: pass

### 2. Holdings metric toggle (session)
expected: |
  Toggle ILS vs % for unrealized P&L and day change together; persists
  for the session (`pt_holdings_metric_mode`).
result: pass

### 3. History chart — range and raw/adjusted
expected: |
  Change history range; chart updates. Toggle raw vs split-adjusted;
  chart still works.
result: pass

### 4. Allocation and holdings table
expected: |
  Allocation view + holdings table: expected columns, readable values,
  no broken layout from spacing changes.
result: [pending]

### 5. Transaction History presentation
expected: |
  Title is "Transaction History" (no live count in heading per Phase 7).
  No internal transaction ID column.
result: [pending]

### 6. Buy/Sell and Deposit/Withdraw modals
expected: |
  Open both from sidebar. Forms load. Cancel = outline; Save = primary.
  Header X closes. Happy path or cancel OK.
result: [pending]

### 7. Favorites and Watchlist pages
expected: Both routes load; toolbar/title readable; list UI OK.
result: [pending]

### 8. Keyboard focus rings (UI-10)
expected: |
  Tab to Buy/Sell, Deposit/Withdraw, Refresh Prices, then modal Save and
  close. Each shows a visible mint focus ring.
result: [pending]

### 9. Dark theme readability
expected: |
  Cards, tables, body text, summary values: readable contrast on dark
  backgrounds; no gray-on-gray illegibility.
result: [pending]

## Summary

total: 9
passed: 3
issues: 0
pending: 6
skipped: 0

## Gaps

<!-- Appended when a test is reported as an issue -->
