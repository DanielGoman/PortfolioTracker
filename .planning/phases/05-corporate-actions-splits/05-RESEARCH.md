# Phase 5 — Technical Research: Corporate Actions (Splits)

**Status:** Complete  
**Question answered:** What do we need to know to plan split handling well?

## Summary

- **Source:** yfinance `Ticker.splits` (pandas `Series`, index = ex-date, value = **ratio**: e.g. `2.0` for 2:1 forward, `0.5` for 1:2 reverse). Same series covers non-integer-effective splits if Yahoo encodes them as a single ratio.
- **Do not mutate** `transactions` rows. Apply a **cumulative factor** per trade date: for any as-of date `T`,  
  `adjusted_shares(raw, txn_date, T) = raw * ∏ ratio` over all cached splits where `txn_date < split_date <= T` (use strict inequality on txn_date so same-day split handling matches Yahoo; confirm with tests).
- **ILS / ILA:** Split adjustment touches **share quantities** and derived **per-share** averages; **`ils_value`** on each row stays the stored cash leg. Portfolio math uses existing `ils_value` for cash flows and **adjusted share counts** for equity lots.
- **Cache:** SQLite table keyed by `(ticker, split_date)` with ratio + `fetched_at`; refresh when portfolio or history runs if **missing data** or **`fetched_at` older than 7 days** (per CONTEXT).
- **History replay:** For each simulated day `d`, use cumulative factor up to `d` (not “today”), identical logic to live holdings.

## yfinance Notes

- Empty `Series` if no splits — valid; do not treat as error.
- Network/parse failures: skip write, log, surface **soft warning** (non-blocking per CONTEXT).
- Batch: loop tickers or use `download` with actions — `Ticker(t).splits` per ticker is acceptable for personal scale; batch in one DB transaction.

## Pitfalls (from `.planning/research/PITFALLS.md`)

- User-entered prices vs split-adjusted Yahoo history — price verification already separate; splits only adjust **quantities** in **holdings/history**, not raw transaction prices unless UI is in “normalized” view (computed-only).

## Validation Architecture

### Dimension coverage (Nyquist-oriented)

| Dimension | How this phase validates |
|-----------|---------------------------|
| **1. Requirement trace** | Every plan lists `HIST-03`; tests named for split cache + adjustment + UI contract. |
| **2. Unit** | `Decimal` math for cumulative ratio; edge: no splits, single split, reverse split, multiply splits. |
| **3. Integration** | Portfolio + history output before/after simulated split fixture. |
| **4. API** | Optional warning field present/absent; query param for transaction view. |
| **5. UI** | Toggle + holdings label — component tests or RTL smoke. |
| **6. Data** | Migration creates `stock_splits`; unique `(ticker, split_date)`. |
| **7. Regression** | Full `pytest` + `vitest` after each wave. |
| **8. Manual** | One UAT: add AAPL-like fixture split, reload portfolio, shares double, avg cost halves. |

### Test commands

- Backend: `cd backend && python -m pytest app/tests/ -q`
- Frontend: `cd frontend && npm test -- --run`

### Blocking risks

- Yahoo changing `splits` schema — isolate parsing in one function and test with saved fixture DataFrame/Series.

---

*Research for Phase 5 — Corporate Actions (Splits)*
