---
phase: 05-corporate-actions-splits
plan: 03
requirements-completed: [HIST-03]
completed: 2026-03-21
---

# Plan 05-03 Summary

**Outcome:** Portfolio API exposes `warnings`; transactions support `view=raw|adjusted`; dashboard and holdings disclose split-adjusted figures; transaction list toggles display mode (client state only).

## Key files

- `backend/app/schemas.py` — `warnings`, `Position.split_adjusted`
- `backend/app/api/endpoints/transactions.py` — adjusted serialization
- `backend/app/tests/test_api_split_warnings.py`
- `frontend/src/api/client.ts`, `HoldingsTable.tsx`, `Dashboard.tsx`, `TransactionList.tsx`, `TransactionList.test.tsx`, `main.css`

## Verification

`pytest app/tests/test_api_split_warnings.py` and `npm test -- --run` in `frontend/`
