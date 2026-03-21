---
phase: 05-corporate-actions-splits
plan: 01
requirements-completed: [HIST-03]
completed: 2026-03-21
---

# Plan 05-01 Summary

**Outcome:** Persistent `stock_splits` cache with yfinance ingestion, 7-day staleness, and metadata refresh when Yahoo returns no split rows.

## Key files

- `backend/app/models.py` — `StockSplit`
- `backend/app/database.py` — SQLite `CREATE TABLE stock_splits`
- `backend/app/crud.py` — `upsert_stock_splits`, split-cache metadata helpers
- `backend/app/services/market.py` — `fetch_splits_for_ticker`, `ensure_splits_cached`
- `backend/app/tests/test_split_cache.py`

## Verification

`pytest app/tests/test_split_cache.py`
