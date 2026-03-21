---
phase: 05-corporate-actions-splits
plan: 02
requirements-completed: [HIST-03]
completed: 2026-03-21
---

# Plan 05-02 Summary

**Outcome:** Pure `split_adjustment` helpers; live portfolio and history reconstruction apply the same cumulative split product without changing stored transactions. History uses a per-day ledger replay through `current_date` so post-split days see adjusted share counts.

## Key files

- `backend/app/services/split_adjustment.py`
- `backend/app/api/endpoints/portfolio.py` — `ensure_splits_cached`, effective BUY/SELL shares
- `backend/app/services/history.py` — prefix replay + `cumulative_split_ratio`
- `backend/app/tests/test_portfolio_splits.py`, `test_history_splits.py`

## Verification

`pytest app/tests/test_portfolio_splits.py app/tests/test_history_splits.py`
