---
status: passed
phase: 05-corporate-actions-splits
verified: 2026-03-21
---

# Phase 5 verification: Corporate Actions (Splits)

## Goal (ROADMAP)

Automatic stock split handling (HIST-03): cached Yahoo splits, calculation-layer adjustment without mutating transactions; UI disclosure and transaction dual view.

## Must-haves

| Item | Evidence |
|------|------------|
| Split events persisted per ticker/ex-date with Decimal ratio | `StockSplit` model, `stock_splits` table + migration |
| Cache refresh when stale (>7d) or missing | `MarketService.ensure_splits_cached`, `SystemMetadata` `splits_refreshed_*` for empty Yahoo history |
| Portfolio BUY/SELL uses cumulative split factors | `portfolio.read_portfolio`, `test_portfolio_splits.py` |
| History replay matches split-aware holdings | Daily prefix replay in `HistoryService.recalculate_history`, `test_history_splits.py` |
| API warnings + `view=adjusted` | `PortfolioResponse.warnings`, `GET /api/transactions/?view=adjusted`, `test_api_split_warnings.py` |
| Holdings + transaction UI disclosure / toggle | `HoldingsTable`, `Dashboard` warnings banner, `TransactionList` raw vs split-adjusted |

## Automated checks

- `cd backend && python -m pytest app/tests -q` — all green (39 tests).
- `cd frontend && npm test -- --run` — all green.

## Human UAT (optional)

- Toggle transaction list **As recorded** vs **Split-adjusted** with a ticker that has cached splits; confirm shares/price scale inversely while ILS totals stay plausible for cash flows.

## Gaps

None identified for Phase 5 scope.
