---
status: complete
phase: 05-corporate-actions-splits
source:
  - 05-01-SUMMARY.md
  - 05-02-SUMMARY.md
  - 05-03-SUMMARY.md
started: "2026-03-21T15:30:00Z"
updated: "2026-03-21T16:20:00Z"
---

## Current Test

[testing complete]

## Tests

### 1. Cold Start Smoke Test
expected: Fresh backend start succeeds; `/health` OK; no startup crash from DB/migrations.
result: pass

### 2. Dashboard — split-adjusted holdings disclosure
expected: Open the dashboard with at least one equity position. You see the holdings note that share counts are split-adjusted where splits apply. The Shares column header includes a split-adj hint. Each equity row shows a small Split-adj badge (or equivalent) next to the ticker. Summary cards and chart still load without errors.
result: pass

### 3. Transaction list — As recorded vs Split-adjusted
expected: On the transactions page, two display options are visible (e.g. As recorded and Split-adjusted). Default is As recorded. After choosing Split-adjusted, the list reloads; for BUY/SELL rows in a ticker that has had a stock split since purchase, displayed shares and per-share price change inversely (economic story unchanged) compared to As recorded. Cash flows (DEPOSIT, etc.) look the same in both modes.
result: pass

### 4. Portfolio split warnings (when applicable)
expected: If the API returns split-cache warnings (e.g. Yahoo temporarily failing for a symbol), the dashboard shows a non-blocking warning banner with plain-language text — no stack trace, app remains usable.
result: skipped
reason: Did not trigger or observe split-cache API warnings in this session (conditional test).

## Summary

total: 4
passed: 3
issues: 0
pending: 0
skipped: 1
blocked: 0

## Gaps

<!-- Populated when a test is logged as an issue -->
