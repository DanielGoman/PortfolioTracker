# Phase 6 — RESEARCH

**Status:** Complete (brownfield / skip deep research)  
**Date:** 2026-03-21

## RESEARCH COMPLETE

### Summary

Phase 6 capabilities are **already implemented** in the repo (`backend/app`): `commission`/`tax` on `Transaction`, `txn_ils.compute_ils_value`, `dividends.sync_dividends_for_tickers` on portfolio refresh, `invested_capital_ils` (+ deposit/withdraw totals) in `portfolio.py`, `settings` + `lists` routers, `search` router at `/api/search`, SQLite migrations in `database.py`.

**Planner conclusion:** Execution should be **gap closure** — verify REQ IDs against code, add **missing automated tests** (especially `/api/search`, dividend idempotency, lists/settings API), run `pytest`, and fix any regressions. No greenfield architecture.

### Dependencies

- yfinance / Yahoo: used by dividends and search; tests should **mock** network I/O.
- CONTEXT locks: ex-div date dedupe, `ils_value` authority, list `refresh` semantics (see `06-CONTEXT.md`).

### Validation architecture

Nyquist **VALIDATION.md** not generated — research was minimal and phase is verification-heavy; acceptance lives in **plan task `acceptance_criteria`** and existing pytest suite.
